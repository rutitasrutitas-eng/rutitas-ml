"""Unit tests for evaluation module."""

import numpy as np
import pandas as pd
import pytest

from rutitas_ml.evaluation import (
    evaluate_by_segment,
    evaluate_model,
    check_leakage,
    compare_with_heuristic,
    EXPECTED_FEATURES,
)
from rutitas_ml.training import compute_metrics, _compute_heuristic_score


class _DummyModel:
    """Minimal model exposing predict_proba for evaluation tests."""

    def __init__(self, probabilities: np.ndarray):
        self._probabilities = np.asarray(probabilities, dtype=float)

    def predict_proba(self, X: np.ndarray) -> np.ndarray:
        assert len(X) == len(self._probabilities)
        return np.column_stack([1.0 - self._probabilities, self._probabilities])


def _evaluation_dataframe() -> pd.DataFrame:
    rng = np.random.default_rng(7)
    n = 60
    df = pd.DataFrame(
        rng.uniform(0.0, 1.0, size=(n, len(EXPECTED_FEATURES))),
        columns=EXPECTED_FEATURES,
    )
    df["scenarioId"] = np.repeat(np.arange(6), 10)
    df["label"] = (df[EXPECTED_FEATURES].mean(axis=1) > 0.5).astype(int)
    return df


class TestEvaluateModel:
    """Tests for the end-to-end evaluation helper."""

    def test_returns_real_metrics_and_comparison(self):
        test_df = _evaluation_dataframe()
        y = test_df["label"].to_numpy()
        probabilities = np.where(y == 1, 0.9, 0.1)
        model = _DummyModel(probabilities)

        result = evaluate_model(
            model,
            scaler=None,
            test_df=test_df,
            feature_names=EXPECTED_FEATURES,
            train_df=None,
            min_segment_samples=10,
        )

        assert result.model_metrics["samples"] == len(test_df)
        assert result.model_metrics["auc"] == pytest.approx(1.0)
        assert result.model_metrics["accuracyAtHalf"] == pytest.approx(1.0)
        assert result.model_metrics["brierScore"] < 0.05
        assert "auc" in result.heuristic_metrics
        assert result.comparison["model_auc"] == pytest.approx(1.0)
        assert "auc_difference" in result.comparison
        assert result.leakage_check == {}
        assert len(result.segment_metrics) == 6

    def test_rejects_missing_feature_columns(self):
        test_df = _evaluation_dataframe().drop(columns=["timeCloseness"])
        model = _DummyModel(np.full(len(test_df), 0.5))

        with pytest.raises(ValueError, match="Missing feature columns"):
            evaluate_model(model, None, test_df, EXPECTED_FEATURES)

    def test_rejects_model_without_predict_proba(self):
        test_df = _evaluation_dataframe()

        class _NoProba:
            pass

        with pytest.raises(ValueError, match="predict_proba"):
            evaluate_model(_NoProba(), None, test_df, EXPECTED_FEATURES)


class TestEvaluateBySegment:
    """Tests for segment-based evaluation."""

    def test_segment_metrics(self):
        np.random.seed(42)
        n = 1000
        y_true = np.random.randint(0, 2, n)
        y_pred = np.random.rand(n)
        segments = np.random.randint(0, 10, n)  # 10 segments

        segment_metrics = evaluate_by_segment(y_true, y_pred, segments)

        assert len(segment_metrics) <= 10
        for seg, metrics in segment_metrics.items():
            assert "samples" in metrics
            assert "auc" in metrics
            assert "positiveRate" in metrics
            assert metrics["samples"] >= 10  # Minimum samples filter

    def test_min_samples_is_configurable(self):
        y_true = np.array([0, 1, 0, 1, 0, 1])
        y_pred = np.array([0.1, 0.9, 0.2, 0.8, 0.3, 0.7])
        segments = np.array([0, 0, 0, 1, 1, 1])

        assert evaluate_by_segment(y_true, y_pred, segments, min_samples=4) == {}

        metrics = evaluate_by_segment(y_true, y_pred, segments, min_samples=3)
        assert set(metrics) == {"0", "1"}
        assert metrics["0"]["samples"] == 3

    def test_segment_with_one_class(self):
        """Segment with only one class should be skipped."""
        y_true = np.array([0, 0, 0, 1, 1, 1])
        y_pred = np.array([0.1, 0.2, 0.3, 0.7, 0.8, 0.9])
        segments = np.array([0, 0, 0, 1, 1, 1])

        # Segment 0 has only class 0, segment 1 has only class 1
        segment_metrics = evaluate_by_segment(y_true, y_pred, np.array([0, 0, 0, 0, 0, 0]))
        assert len(segment_metrics) == 0  # All same class, skipped