"""Unit tests for training pipeline."""

import numpy as np
import pandas as pd
import pytest

from rutitas_ml.training import (
    TrainingConfig,
    TrainingResult,
    train_model,
    MODEL_VERSION,
    EXPECTED_FEATURES,
    compute_metrics,
)
from rutitas_ml.data import generate_dataset, GeneratorConfig, split_by_scenario


class TestTrainingConfig:
    """Tests for TrainingConfig."""

    def test_default_config(self):
        config = TrainingConfig()
        assert config.data_seed == 20261202
        assert config.split_seed == 1809
        assert config.train_ratio == 0.8
        assert config.epochs == 900
        assert config.learning_rate == 0.8
        assert config.l2 == 0.002
        assert config.C == 1.0 / 0.002  # C = 1/lambda

    def test_custom_l2_updates_c(self):
        config = TrainingConfig(l2=0.01)
        assert config.C == 1.0 / 0.01

    def test_custom_config(self):
        config = TrainingConfig(n_samples=1000, epochs=500, l2=0.01)
        assert config.n_samples == 1000
        assert config.epochs == 500
        assert config.l2 == 0.01


class TestComputeMetrics:
    """Tests for metric computation."""

    def test_perfect_predictions(self):
        y_true = np.array([0, 0, 1, 1])
        y_pred = np.array([0.1, 0.2, 0.8, 0.9])

        metrics = compute_metrics(y_true, y_pred)

        assert metrics["samples"] == 4
        assert metrics["auc"] == 1.0
        assert metrics["accuracyAtHalf"] == 1.0
        assert metrics["brierScore"] < 0.1
        assert metrics["logLoss"] < 0.5

    def test_random_predictions(self):
        np.random.seed(42)
        y_true = np.random.randint(0, 2, 100)
        y_pred = np.random.rand(100)

        metrics = compute_metrics(y_true, y_pred)

        assert metrics["samples"] == 100
        assert 0.0 <= metrics["auc"] <= 1.0
        assert 0.0 <= metrics["accuracyAtHalf"] <= 1.0
        assert metrics["brierScore"] >= 0.0
        assert metrics["logLoss"] >= 0.0

    def test_heuristic_auc(self):
        y_true = np.array([0, 0, 1, 1])
        y_pred = np.array([0.1, 0.2, 0.8, 0.9])
        heuristic = np.array([0.1, 0.3, 0.7, 0.9])

        metrics = compute_metrics(y_true, y_pred, heuristic)

        assert "heuristicAuc" in metrics
        assert 0.0 <= metrics["heuristicAuc"] <= 1.0


class TestTrainModel:
    """Integration tests for training pipeline."""

    @pytest.fixture
    def train_test_data(self):
        """Generate train/test data for testing."""
        config = GeneratorConfig(n_samples=500, n_scenarios=50, data_seed=42)
        result = generate_dataset(config)
        train_df, test_df = split_by_scenario(result.dataframe, train_ratio=0.8, split_seed=1809)
        return train_df, test_df

    def test_train_model_returns_result(self, train_test_data):
        train_df, test_df = train_test_data
        config = TrainingConfig(n_samples=500, epochs=100)  # Fewer epochs for speed

        result = train_model(train_df, test_df, config)

        assert isinstance(result, TrainingResult)
        assert result.model is not None
        assert result.scaler is not None
        assert result.dataset_hash is not None
        assert result.model_hash is not None
        assert len(result.coefficients) == 5
        assert isinstance(result.intercept, float)

    def test_training_produces_metrics(self, train_test_data):
        train_df, test_df = train_test_data
        config = TrainingConfig(n_samples=500, epochs=100)

        result = train_model(train_df, test_df, config)

        # Check train metrics
        assert "auc" in result.train_metrics
        assert "accuracyAtHalf" in result.train_metrics
        assert "brierScore" in result.train_metrics
        assert "logLoss" in result.train_metrics
        assert "positiveRate" in result.train_metrics
        assert "samples" in result.train_metrics

        # Check test metrics
        assert "auc" in result.test_metrics
        assert "heuristicAuc" in result.test_metrics

    def test_model_version(self):
        assert MODEL_VERSION == "synthetic-logreg-v1"

    def test_expected_features(self):
        expected = [
            "originCloseness",
            "destinationCloseness",
            "timeCloseness",
            "directionSimilarity",
            "seatCushion",
        ]
        assert EXPECTED_FEATURES == expected

    def test_reproducibility(self, train_test_data):
        """Same config and data should produce identical results."""
        train_df, test_df = train_test_data
        config = TrainingConfig(n_samples=500, epochs=100, random_state=42)

        result1 = train_model(train_df, test_df, config)
        result2 = train_model(train_df, test_df, config)

        assert result1.dataset_hash == result2.dataset_hash
        assert result1.model_hash == result2.model_hash
        np.testing.assert_array_almost_equal(result1.coefficients, result2.coefficients)
        assert result1.intercept == result2.intercept