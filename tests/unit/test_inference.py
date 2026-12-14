"""Unit tests for inference module."""

import json
import tempfile
from pathlib import Path

import numpy as np
import pytest

from rutitas_ml.data import GeneratorConfig, generate_dataset, split_by_scenario
from rutitas_ml.inference import (
    EXPECTED_FEATURES,
    MODEL_VERSION,
    LogisticRegressionPredictor,
    PredictionResult,
    validate_input_features,
)
from rutitas_ml.training import TrainingConfig, train_model


class TestPredictionResult:
    """Tests for PredictionResult dataclass."""

    def test_to_dict(self):
        result = PredictionResult(
            score=75.5,
            probability=0.755,
            features={"originCloseness": 0.8, "destinationCloseness": 0.7},
        )
        d = result.to_dict()
        assert d["score"] == 75.5
        assert d["probability"] == 0.755
        assert d["features"]["originCloseness"] == 0.8


class TestLogisticRegressionPredictor:
    """Tests for LogisticRegressionPredictor."""

    @pytest.fixture
    def trained_model(self):
        """Train a model for testing."""
        config = GeneratorConfig(n_samples=500, data_seed=42)
        result = generate_dataset(config)
        train_df, test_df = split_by_scenario(result.dataframe, train_ratio=0.8)

        result = train_model(train_df, test_df, TrainingConfig(n_samples=500, epochs=100))

        # Save model to temp file
        with tempfile.NamedTemporaryFile(suffix=".json", delete=False) as f:
            temp_path = Path(f.name)
        result.save_model(temp_path)
        return temp_path

    def test_from_json(self, trained_model):
        predictor = LogisticRegressionPredictor.from_json(trained_model)
        assert predictor.intercept is not None
        assert len(predictor.weights) == 5

    def test_from_json_wrong_version(self):
        """Should reject a model with a different version (Backend behavior)."""
        # Create a model with different version
        with tempfile.NamedTemporaryFile(mode="w", suffix=".json", delete=False) as f:
            json.dump({
                "algorithmVersion": "wrong-version",
                "features": [
                    "originCloseness",
                    "destinationCloseness",
                    "timeCloseness",
                    "directionSimilarity",
                    "seatCushion",
                ],
                "intercept": -3.0,
                "weights": [1.0, 1.0, 1.0, 1.0, 1.0],
            }, f)
            temp_path = Path(f.name)

        with pytest.raises(ValueError, match="version mismatch"):
            LogisticRegressionPredictor.from_json(temp_path)

    def test_from_json_wrong_features(self):
        """Should fail if features don't match."""
        with tempfile.NamedTemporaryFile(mode="w", suffix=".json", delete=False) as f:
            json.dump({
                "algorithmVersion": "synthetic-logreg-v1",
                "features": ["feature1", "feature2", "feature3", "feature4", "feature5"],
                "intercept": -3.0,
                "weights": [1.0, 1.0, 1.0, 1.0, 1.0],
            }, f)
            temp_path = Path(f.name)

        with pytest.raises(ValueError, match="Feature mismatch"):
            LogisticRegressionPredictor.from_json(temp_path)

    def test_predict_proba_dict(self, trained_model):
        predictor = LogisticRegressionPredictor.from_json(trained_model)

        features = {
            "originCloseness": 0.8,
            "destinationCloseness": 0.7,
            "timeCloseness": 0.6,
            "directionSimilarity": 0.5,
            "seatCushion": 0.9,
        }

        prob = predictor.predict_proba(features)
        assert 0.0 <= prob <= 1.0

    def test_predict_proba_array(self, trained_model):
        predictor = LogisticRegressionPredictor.from_json(trained_model)

        x = np.array([0.8, 0.7, 0.6, 0.5, 0.9])
        prob = predictor.predict_proba(x)
        assert 0.0 <= prob <= 1.0

    def test_predict_proba_invalid_bounds(self, trained_model):
        predictor = LogisticRegressionPredictor.from_json(trained_model)

        # Feature out of bounds
        x = np.array([1.5, 0.7, 0.6, 0.5, 0.9])
        with pytest.raises(ValueError, match=r"\[0, 1\]"):
            predictor.predict_proba(x)

    def test_predict_proba_nan(self, trained_model):
        predictor = LogisticRegressionPredictor.from_json(trained_model)

        x = np.array([np.nan, 0.7, 0.6, 0.5, 0.9])
        with pytest.raises(ValueError, match="finite"):
            predictor.predict_proba(x)

    def test_predict_score(self, trained_model):
        predictor = LogisticRegressionPredictor.from_json(trained_model)

        features = {
            "originCloseness": 0.8,
            "destinationCloseness": 0.7,
            "timeCloseness": 0.6,
            "directionSimilarity": 0.5,
            "seatCushion": 0.9,
        }

        score = predictor.predict_score(features)
        assert 0 <= score <= 100
        assert isinstance(score, float)

    def test_predict_full(self, trained_model):
        predictor = LogisticRegressionPredictor.from_json(trained_model)

        features = {
            "originCloseness": 0.8,
            "destinationCloseness": 0.7,
            "timeCloseness": 0.6,
            "directionSimilarity": 0.5,
            "seatCushion": 0.9,
        }

        result = predictor.predict(features)

        assert isinstance(result, PredictionResult)
        assert 0 <= result.score <= 100
        assert 0.0 <= result.probability <= 1.0
        assert len(result.features) == 5

    def test_batch_predict(self, trained_model):
        predictor = LogisticRegressionPredictor.from_json(trained_model)

        features_list = [
            {"originCloseness": 0.8, "destinationCloseness": 0.7,
             "timeCloseness": 0.6, "directionSimilarity": 0.5, "seatCushion": 0.9},
            {"originCloseness": 0.2, "destinationCloseness": 0.3,
             "timeCloseness": 0.4, "directionSimilarity": 0.5, "seatCushion": 0.6},
        ]

        results = predictor.batch_predict(features_list)
        assert len(results) == 2
        assert all(isinstance(r, PredictionResult) for r in results)

    def test_get_metadata(self, trained_model):
        predictor = LogisticRegressionPredictor.from_json(trained_model)
        meta = predictor.get_metadata()

        assert meta["algorithmVersion"] == "synthetic-logreg-v1"
        assert meta["features"] == EXPECTED_FEATURES
        assert "intercept" in meta
        assert "weights" in meta

    def test_from_json_scaled_coefficients_folded(self):
        """A scaled_features artifact must fold preprocessing into raw space."""
        mean = [0.4, 0.5, 0.6, 0.3, 0.7]
        scale = [0.2, 0.25, 0.5, 1.0, 0.4]
        scaled_intercept = 0.35
        scaled_weights = [1.5, -0.8, 0.6, 0.0, 1.2]

        from rutitas_ml.common.scaling import fold_standard_scaler

        raw_intercept, raw_weights = fold_standard_scaler(
            scaled_intercept, scaled_weights, mean, scale
        )

        base = {
            "algorithmVersion": MODEL_VERSION,
            "features": EXPECTED_FEATURES,
        }
        scaled_payload = {
            **base,
            "coefficientsSpace": "scaled_features",
            "preprocessing": {"type": "StandardScaler", "mean": mean, "scale": scale},
            "intercept": scaled_intercept,
            "weights": scaled_weights,
        }
        raw_payload = {
            **base,
            "coefficientsSpace": "raw_features",
            "intercept": raw_intercept,
            "weights": raw_weights.tolist(),
        }

        with tempfile.TemporaryDirectory() as tmpdir:
            scaled_path = Path(tmpdir) / "scaled.json"
            raw_path = Path(tmpdir) / "raw.json"
            scaled_path.write_text(json.dumps(scaled_payload))
            raw_path.write_text(json.dumps(raw_payload))

            scaled_predictor = LogisticRegressionPredictor.from_json(scaled_path)
            raw_predictor = LogisticRegressionPredictor.from_json(raw_path)

        x = np.array([0.1, 0.2, 0.3, 0.4, 0.5])
        assert scaled_predictor.predict_proba(x) == pytest.approx(
            raw_predictor.predict_proba(x), abs=1e-12
        )

    def test_from_json_rejects_unknown_coefficients_space(self, trained_model):
        data = json.loads(Path(trained_model).read_text())
        data["coefficientsSpace"] = "unknown_space"

        with tempfile.NamedTemporaryFile(mode="w", suffix=".json", delete=False) as f:
            json.dump(data, f)
            temp_path = Path(f.name)

        with pytest.raises(ValueError, match="Unsupported coefficientsSpace"):
            LogisticRegressionPredictor.from_json(temp_path)

    def test_get_metadata_reports_raw_space(self, trained_model):
        predictor = LogisticRegressionPredictor.from_json(trained_model)
        meta = predictor.get_metadata()
        assert meta["coefficientsSpace"] == "raw_features"

    def test_to_json(self, trained_model):
        predictor = LogisticRegressionPredictor.from_json(trained_model)
        json_str = predictor.to_json()

        data = json.loads(json_str)
        assert data["algorithmVersion"] == "synthetic-logreg-v1"
        assert data["features"] == EXPECTED_FEATURES


class TestValidateInputFeatures:
    """Tests for input validation."""

    def test_valid_features(self):
        features = {
            "originCloseness": 0.8,
            "destinationCloseness": 0.7,
            "timeCloseness": 0.6,
            "directionSimilarity": 0.5,
            "seatCushion": 0.9,
        }
        valid, errors = validate_input_features(features)
        assert valid is True
        assert len(errors) == 0

    def test_missing_features(self):
        features = {"originCloseness": 0.8}
        valid, errors = validate_input_features(features)
        assert valid is False
        assert any("Missing features" in e for e in errors)

    def test_out_of_bounds(self):
        features = {
            "originCloseness": 1.5,
            "destinationCloseness": 0.7,
            "timeCloseness": 0.6,
            "directionSimilarity": 0.5,
            "seatCushion": 0.9,
        }
        valid, errors = validate_input_features(features)
        assert valid is False
        assert any(r"[0, 1]" in e for e in errors)

    def test_nan_value(self):
        features = {
            "originCloseness": float("nan"),
            "destinationCloseness": 0.7,
            "timeCloseness": 0.6,
            "directionSimilarity": 0.5,
            "seatCushion": 0.9,
        }
        valid, errors = validate_input_features(features)
        assert valid is False
        assert any("finite" in e for e in errors)

    def test_non_numeric(self):
        features = {
            "originCloseness": "high",
            "destinationCloseness": 0.7,
            "timeCloseness": 0.6,
            "directionSimilarity": 0.5,
            "seatCushion": 0.9,
        }
        valid, errors = validate_input_features(features)
        assert valid is False
        assert any("numeric" in e for e in errors)

    def test_extra_features_allowed(self):
        """Extra features should be allowed (ignored)."""
        features = {
            "originCloseness": 0.8,
            "destinationCloseness": 0.7,
            "timeCloseness": 0.6,
            "directionSimilarity": 0.5,
            "seatCushion": 0.9,
            "extraFeature": 0.5,
        }
        valid, errors = validate_input_features(features)
        assert valid is True
