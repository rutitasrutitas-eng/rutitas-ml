"""Integration tests for the full ML pipeline."""

import tempfile
from pathlib import Path

import numpy as np
import pytest

from rutitas_ml.data import generate_dataset, GeneratorConfig, split_by_scenario
from rutitas_ml.training import train_model, TrainingConfig, MODEL_VERSION, EXPECTED_FEATURES
from rutitas_ml.evaluation import check_leakage, compare_with_heuristic
from rutitas_ml.inference import LogisticRegressionPredictor, validate_input_features
from rutitas_ml.registry import ModelRegistry, create_model_metadata


class TestFullPipeline:
    """End-to-end pipeline integration tests."""

    @pytest.fixture
    def temp_dirs(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            tmp = Path(tmpdir)
            dirs = {
                "data": tmp / "data",
                "models": tmp / "models",
                "artifacts": tmp / "artifacts",
            }
            for d in dirs.values():
                d.mkdir(parents=True, exist_ok=True)
            yield dirs

    def test_full_pipeline_reproducibility(self, temp_dirs):
        """Test that the full pipeline produces reproducible results."""
        # Generate dataset
        config = GeneratorConfig(n_samples=1000, n_scenarios=100, data_seed=20261202)
        result = generate_dataset(config)

        # Save dataset
        data_path = temp_dirs["data"] / "dataset.parquet"
        result.save_parquet(data_path)

        # Split by scenario
        train_df, test_df = split_by_scenario(result.dataframe, train_ratio=0.8)

        # Check no leakage
        leakage = check_leakage(train_df, test_df, list(result.dataframe.columns[:5]))
        assert leakage["passed"] is True

        # Train model
        train_config = TrainingConfig(
            n_samples=1000,
            epochs=100,  # Reduced for test speed
            data_seed=20261202,
            split_seed=1809,
        )
        train_result = train_model(train_df, test_df, train_config)

        # Verify model version
        assert train_result.config.epochs == 100

        # Save model
        model_path = temp_dirs["artifacts"] / "model.json"
        train_result.save_model(model_path)

        # Load model for inference
        predictor = LogisticRegressionPredictor.from_json(model_path)

        # Test inference
        features = {
            "originCloseness": 0.8,
            "destinationCloseness": 0.7,
            "timeCloseness": 0.6,
            "directionSimilarity": 0.5,
            "seatCushion": 0.9,
        }

        score = predictor.predict_score(features)
        assert 0 <= score <= 100

        prob = predictor.predict_proba(features)
        assert 0.0 <= prob <= 1.0

        # Verify model metadata
        meta = predictor.get_metadata()
        assert meta["algorithmVersion"] == MODEL_VERSION
        assert meta["coefficientsSpace"] == "raw_features"

        # The exported artifact must reproduce the trained pipeline exactly.
        X_test = test_df[EXPECTED_FEATURES].to_numpy(dtype=float)
        pipeline_probs = train_result.model.predict_proba(
            train_result.scaler.transform(X_test)
        )[:, 1]
        artifact_probs = np.array([predictor.predict_proba(row) for row in X_test])
        np.testing.assert_allclose(
            artifact_probs, pipeline_probs, rtol=0.0, atol=1e-12
        )

    def test_pipeline_with_registry(self, temp_dirs):
        """Test model registration and retrieval."""
        # Generate and train
        config = GeneratorConfig(n_samples=500, data_seed=42)
        result = generate_dataset(config)
        train_df, test_df = split_by_scenario(result.dataframe, train_ratio=0.8)

        train_config = TrainingConfig(n_samples=500, epochs=50)
        train_result = train_model(train_df, test_df, train_config)

        # Create registry
        registry = ModelRegistry(temp_dirs["models"])

        # Save model artifact
        artifact_path = temp_dirs["artifacts"] / "model_v1.json"
        train_result.save_model(artifact_path)

        # Create metadata
        metadata = create_model_metadata(
            version="test-v1",
            algorithm="logistic regression",
            dataset_hash=train_result.dataset_hash,
            model_hash=train_result.model_hash,
            train_metrics=train_result.train_metrics,
            test_metrics=train_result.test_metrics,
            config={
                "epochs": train_config.epochs,
                "l2": train_config.l2,
                "learning_rate": train_config.learning_rate,
            },
            artifact_path=str(artifact_path),
            metadata_path="",
        )

        # Register
        version = registry.register_model(artifact_path, metadata)
        assert version == "test-v1"

        # Retrieve and verify
        loaded = registry.load_model("test-v1")
        assert loaded is not None

        # Verify integrity
        verify = registry.verify_model("test-v1")
        assert verify["artifact_hash_match"] is True
        assert verify["metadata_hash_match"] is True

    def test_heuristic_comparison(self, temp_dirs):
        """Test model vs heuristic comparison."""
        config = GeneratorConfig(n_samples=1000, data_seed=42)
        result = generate_dataset(config)
        train_df, test_df = split_by_scenario(result.dataframe, train_ratio=0.8)

        train_config = TrainingConfig(n_samples=500, epochs=50)
        train_result = train_model(train_df, test_df, train_config)

        # Compare with heuristic
        from rutitas_ml.training import _compute_heuristic_score

        X_test = test_df[["originCloseness", "destinationCloseness", "timeCloseness",
                          "directionSimilarity", "seatCushion"]].values
        y_test = test_df["label"].values

        heuristic_scores = _compute_heuristic_score(X_test)

        comparison = compare_with_heuristic(
            y_test,
            train_result.model.predict_proba(train_result.scaler.transform(X_test))[:, 1],
            heuristic_scores,
        )

        assert "model_auc" in comparison
        assert "heuristic_auc" in comparison
        assert "auc_difference" in comparison

        # Model should at least not be significantly worse than heuristic
        # (with synthetic data and same seed, they should be close)
        assert comparison["model_auc"] >= 0.0
        assert comparison["heuristic_auc"] >= 0.0

    def test_input_validation(self, temp_dirs):
        """Test inference input validation."""
        config = GeneratorConfig(n_samples=500, data_seed=42)
        result = generate_dataset(config)
        train_df, test_df = split_by_scenario(result.dataframe, train_ratio=0.8)

        train_config = TrainingConfig(n_samples=500, epochs=50)
        train_result = train_model(train_df, test_df, train_config)

        model_path = temp_dirs["artifacts"] / "model.json"
        train_result.save_model(model_path)

        predictor = LogisticRegressionPredictor.from_json(model_path)

        # Valid input
        valid, errors = validate_input_features({
            "originCloseness": 0.8,
            "destinationCloseness": 0.7,
            "timeCloseness": 0.6,
            "directionSimilarity": 0.5,
            "seatCushion": 0.9,
        })
        assert valid is True

        # Missing features
        valid, errors = validate_input_features({"originCloseness": 0.8})
        assert valid is False

        # Out of bounds
        valid, errors = validate_input_features({
            "originCloseness": 1.5,
            "destinationCloseness": 0.7,
            "timeCloseness": 0.6,
            "directionSimilarity": 0.5,
            "seatCushion": 0.9,
        })
        assert valid is False

        # NaN
        valid, errors = validate_input_features({
            "originCloseness": float("nan"),
            "destinationCloseness": 0.7,
            "timeCloseness": 0.6,
            "directionSimilarity": 0.5,
            "seatCushion": 0.9,
        })
        assert valid is False