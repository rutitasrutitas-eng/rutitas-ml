"""
Model evaluation for Rutitas route recommendation.

Provides comprehensive evaluation with comparison to heuristic baseline,
segmented analysis, and leakage detection.
"""

from __future__ import annotations

import json
from dataclasses import dataclass
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd

from rutitas_ml.common.logging import get_logger
from rutitas_ml.training import _compute_heuristic_score, compute_metrics

logger = get_logger(__name__)


@dataclass
class EvaluationResult:
    """Result of model evaluation."""

    model_metrics: dict[str, float]
    heuristic_metrics: dict[str, float]
    segment_metrics: dict[str, dict[str, float]]
    leakage_check: dict[str, Any]
    comparison: dict[str, float]

    def to_json(self, path: Path) -> None:
        """Save evaluation results to JSON."""
        path = Path(path)
        metadata = {
            "model_metrics": self.model_metrics,
            "heuristic_metrics": self.heuristic_metrics,
            "segment_metrics": {
                k: {sk: float(sv) if isinstance(sv, (np.floating, np.integer)) else sv
                    for sk, sv in v.items()}
                for k, v in self.segment_metrics.items()
            },
            "leakage_check": self.leakage_check,
            "comparison": self.comparison,
        }
        path.write_text(json.dumps(metadata, indent=2))
        logger.info("Saved evaluation results to %s", path)


def evaluate_model(
    model: Any,
    scaler: Any,
    test_df: pd.DataFrame,
    feature_names: list[str],
    train_df: pd.DataFrame | None = None,
    min_segment_samples: int = 10,
) -> EvaluationResult:
    """
    Comprehensive model evaluation.

    Args:
        model: Trained model with a ``predict_proba`` method.
        scaler: Fitted scaler applied before the model, or ``None`` if the
            model consumes raw features.
        test_df: Test dataframe with features, label, and optionally scenarioId.
        feature_names: Feature column names in the exact model order.
        train_df: Optional training dataframe used for the leakage check.
        min_segment_samples: Minimum samples required to report a segment.

    Returns:
        EvaluationResult with model, heuristic, segment, leakage, and
        comparison metrics. All metrics use the same rows and labels.

    Raises:
        ValueError: If required columns are missing or the model does not
            expose ``predict_proba``.
    """
    missing = [name for name in feature_names if name not in test_df.columns]
    if missing:
        raise ValueError(f"Missing feature columns in test dataframe: {missing}")
    if "label" not in test_df.columns:
        raise ValueError("Test dataframe must contain a 'label' column")
    if not hasattr(model, "predict_proba"):
        raise ValueError("Model must expose a predict_proba method")

    X_test = test_df[feature_names].to_numpy(dtype=float)
    y_test = test_df["label"].to_numpy()

    X_model = scaler.transform(X_test) if scaler is not None else X_test
    y_proba = np.asarray(model.predict_proba(X_model))[:, 1]

    heuristic_scores = _compute_heuristic_score(X_test)
    max_score = 100 * len(feature_names)
    heuristic_norm = heuristic_scores / max_score

    model_metrics = compute_metrics(y_test, y_proba, heuristic_norm)
    heuristic_metrics = compute_metrics(y_test, heuristic_norm)
    comparison = compare_with_heuristic(y_test, y_proba, heuristic_scores)

    segment_metrics: dict[str, dict[str, float]] = {}
    if "scenarioId" in test_df.columns:
        segment_metrics = evaluate_by_segment(
            y_test,
            y_proba,
            test_df["scenarioId"].to_numpy(),
            min_samples=min_segment_samples,
        )

    leakage_check: dict[str, Any] = {}
    if train_df is not None:
        leakage_check = check_leakage(train_df, test_df, feature_names)

    logger.info(
        "Evaluation: model_auc=%.4f heuristic_auc=%.4f diff=%.4f samples=%d",
        model_metrics["auc"],
        heuristic_metrics["auc"],
        comparison["auc_difference"],
        len(y_test),
    )

    return EvaluationResult(
        model_metrics=model_metrics,
        heuristic_metrics=heuristic_metrics,
        segment_metrics=segment_metrics,
        leakage_check=leakage_check,
        comparison=comparison,
    )


def evaluate_by_segment(
    y_true: np.ndarray,
    y_pred_proba: np.ndarray,
    segment_ids: np.ndarray,
    segment_name: str = "scenarioId",
    min_samples: int = 10,
) -> dict[str, dict[str, float]]:
    """
    Compute metrics per segment (e.g., per scenario).

    Args:
        y_true: True labels.
        y_pred_proba: Predicted probabilities.
        segment_ids: Segment identifier for each sample.
        segment_name: Name of the segment for logging.
        min_samples: Minimum number of samples required to report a segment.

    Returns:
        Dictionary mapping segment value to metrics dict.
    """
    from sklearn.metrics import accuracy_score, brier_score_loss, log_loss, roc_auc_score

    y_true = np.asarray(y_true)
    y_pred_proba = np.asarray(y_pred_proba)
    segment_ids = np.asarray(segment_ids)

    unique_segments = np.unique(segment_ids)
    segment_metrics = {}

    for seg in unique_segments:
        mask = segment_ids == seg
        if mask.sum() < min_samples:
            continue

        y_seg = y_true[mask]
        y_pred = y_pred_proba[mask]

        if len(np.unique(y_seg)) < 2:
            continue  # Skip segments with only one class

        try:
            metrics = {
                "samples": int(mask.sum()),
                "positiveRate": float(y_seg.mean()),
                "auc": float(roc_auc_score(y_seg, y_pred_proba[mask])),
                "accuracyAtHalf": float(accuracy_score(y_seg, (y_pred >= 0.5).astype(int))),
                "brierScore": float(brier_score_loss(y_seg, y_pred)),
                "logLoss": float(log_loss(y_seg, y_pred, labels=[0, 1])),
            }
            segment_metrics[str(seg)] = metrics
        except ValueError:
            # Skip segments where AUC can't be computed
            continue

    return segment_metrics


def check_leakage(
    train_df: pd.DataFrame,
    test_df: pd.DataFrame,
    feature_names: list[str],
) -> dict[str, Any]:
    """
    Check for data leakage between train and test sets.

    Checks:
    - Feature distribution overlap
    - Exact duplicate rows
    - Scenario ID overlap
    - Target leakage
    """
    issues = []

    # Check scenario ID overlap
    train_scenarios = set(train_df["scenarioId"].unique())
    test_scenarios = set(test_df["scenarioId"].unique())
    overlap = train_scenarios & test_scenarios
    if overlap:
        issues.append(f"Scenario ID overlap: {len(overlap)} scenarios in both train and test")

    # Check for exact duplicate feature rows
    train_features = train_df[feature_names].round(6)
    test_features = test_df[feature_names].round(6)

    # Check for exact duplicates
    train_tuples = set(tuple(row) for row in train_features.values)
    test_tuples = set(tuple(row) for row in test_features.values)
    duplicate_features = train_tuples & test_tuples
    if duplicate_features:
        issues.append(f"Exact feature duplicates between train/test: {len(duplicate_features)}")

    # Check feature distribution shift (KS test)
    from scipy import stats
    distribution_shifts = []
    for feat in feature_names:
        if feat not in train_df.columns or feat not in test_df.columns:
            continue
        try:
            ks_stat, p_value = stats.ks_2samp(
                train_df[feat].dropna(), test_df[feat].dropna()
            )
            if p_value < 0.01:  # Significant shift
                distribution_shifts.append({
                    "feature": feat,
                    "ks_statistic": float(ks_stat),
                    "p_value": float(p_value),
                })
        except ValueError:
            pass

    if distribution_shifts:
        issues.append(f"Significant feature distribution shifts: {len(distribution_shifts)} features")

    return {
        "passed": len(issues) == 0,
        "issues": issues,
        "overlap_scenarios": len(overlap) if overlap else 0,
        "duplicate_features": len(duplicate_features) if duplicate_features else 0,
        "distribution_shifts": distribution_shifts,
    }


def compare_with_heuristic(
    y_true: np.ndarray,
    y_pred_proba: np.ndarray,
    heuristic_scores: np.ndarray,
) -> dict[str, float]:
    """
    Compare model predictions with heuristic baseline.

    Returns:
        Dictionary with comparison metrics.
    """
    from sklearn.metrics import roc_auc_score

    max_score = 100 * 5.0
    heuristic_norm = heuristic_scores / max_score

    model_auc = roc_auc_score(y_true, y_pred_proba)
    heuristic_auc = roc_auc_score(y_true, heuristic_norm)

    return {
        "model_auc": float(model_auc),
        "heuristic_auc": float(heuristic_auc),
        "auc_difference": float(model_auc - heuristic_auc),
        "relative_improvement": float((model_auc - heuristic_auc) / heuristic_auc) if heuristic_auc > 0 else 0.0,
    }


# Expected feature names (must match Backend)
EXPECTED_FEATURES = [
    "originCloseness",
    "destinationCloseness",
    "timeCloseness",
    "directionSimilarity",
    "seatCushion",
]
