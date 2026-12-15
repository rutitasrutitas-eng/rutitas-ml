"""
Inference module for Rutitas route recommendation.

Provides model loading, prediction, and validation compatible with
Backend's TrainedRouteModel interface.
"""

from __future__ import annotations

import json
from dataclasses import dataclass
from pathlib import Path
from typing import Any

import numpy as np

from rutitas_ml.common.logging import get_logger
from rutitas_ml.common.scaling import fold_standard_scaler

logger = get_logger(__name__)

# Model version must match Backend
MODEL_VERSION = "synthetic-logreg-v1"
EXPECTED_FEATURES = [
    "originCloseness",
    "destinationCloseness",
    "timeCloseness",
    "directionSimilarity",
    "seatCushion",
]


@dataclass(frozen=True)
class PredictionResult:
    """Result of a single prediction."""

    score: float
    probability: float
    features: dict[str, float]

    def to_dict(self) -> dict[str, Any]:
        return {
            "score": round(self.score, 3),
            "probability": self.probability,
            "features": {k: round(v, 6) for k, v in self.features.items()},
        }


class LogisticRegressionPredictor:
    """
    Logistic regression predictor compatible with Backend's TrainedRouteModel.

    Loads model from JSON format compatible with Backend's TrainedRouteModel
    and provides prediction interface.
    """

    def __init__(
        self,
        intercept: float,
        weights: list[float],
        feature_names: list[str] | None = None,
    ):
        """
        Initialize predictor with model coefficients.

        Args:
            intercept: Model intercept (bias term).
            weights: Feature weights in order of EXPECTED_FEATURES.
            feature_names: Optional feature names. Defaults to EXPECTED_FEATURES.
        """
        if len(weights) != len(EXPECTED_FEATURES):
            raise ValueError(
                f"Expected {len(EXPECTED_FEATURES)} weights, got {len(weights)}"
            )

        self.intercept = float(intercept)
        self.weights = np.array(weights, dtype=float)
        self.feature_names = feature_names or EXPECTED_FEATURES

        # Validate weights
        if not np.all(np.isfinite(self.weights)):
            raise ValueError("All weights must be finite")
        if not np.isfinite(self.intercept):
            raise ValueError("Intercept must be finite")

        logger.info("Initialized predictor with %d features", len(self.weights))

    @classmethod
    def from_json(cls, path: str | Path) -> LogisticRegressionPredictor:
        """
        Load predictor from Backend-compatible JSON file.

        The exported artifact must declare its coefficient space:

        * ``raw_features``: coefficients apply directly to ``[0, 1]`` inputs.
        * ``scaled_features``: the artifact also carries the ``StandardScaler``
          parameters and they are folded into raw-space coefficients on load.

        Artifacts without ``coefficientsSpace`` are treated as legacy
        ``raw_features`` artifacts and produce a warning; regenerate them to
        record the space explicitly.

        Args:
            path: Path to JSON model file.

        Returns:
            Initialized predictor.

        Raises:
            ValueError: If the version, feature order, coefficient space, or
                preprocessing payload is invalid.
        """
        path = Path(path)
        content = path.read_text(encoding="utf-8")
        data = json.loads(content)

        # Match Backend behavior: reject unexpected model versions.
        version = data.get("algorithmVersion")
        if version != MODEL_VERSION:
            raise ValueError(
                f"Model version mismatch: expected '{MODEL_VERSION}', got '{version}'"
            )

        # Validate features
        features = data.get("features", [])
        if features != EXPECTED_FEATURES:
            raise ValueError(f"Feature mismatch: expected {EXPECTED_FEATURES}, got {features}")

        intercept = float(data["intercept"])
        weights = np.asarray([float(w) for w in data["weights"]], dtype=float)

        coefficients_space = data.get("coefficientsSpace")
        if coefficients_space is None:
            logger.warning(
                "Model JSON does not declare coefficientsSpace; assuming 'raw_features'. "
                "Regenerate the artifact to record the space explicitly."
            )
        elif coefficients_space == "scaled_features":
            preprocessing = data.get("preprocessing") or {}
            if preprocessing.get("type") != "StandardScaler":
                raise ValueError(
                    "scaled_features artifact requires preprocessing.type='StandardScaler'"
                )
            try:
                mean = preprocessing["mean"]
                scale = preprocessing["scale"]
            except KeyError as exc:
                raise ValueError(
                    f"scaled_features artifact is missing preprocessing.{exc.args[0]}"
                ) from exc
            intercept, weights = fold_standard_scaler(intercept, weights, mean, scale)
        elif coefficients_space != "raw_features":
            raise ValueError(
                f"Unsupported coefficientsSpace: {coefficients_space!r}"
            )

        return cls(intercept=intercept, weights=weights.tolist())

    @classmethod
    def from_training_artifact(cls, path: str | Path) -> LogisticRegressionPredictor:
        """
        Load predictor from a joblib training artifact containing ``(model, scaler)``.

        The scaler is folded into raw-feature coefficients so predictions match
        the trained pipeline when applied to unscaled inputs.

        Args:
            path: Path to joblib file containing (model, scaler).

        Returns:
            Initialized predictor.
        """
        import joblib

        path = Path(path)
        model, scaler = joblib.load(path)

        intercept, weights = fold_standard_scaler(
            float(model.intercept_[0]),
            model.coef_[0],
            scaler.mean_,
            scaler.scale_,
        )

        return cls(intercept=intercept, weights=weights.tolist())

    def predict_proba(self, features: dict[str, float] | np.ndarray) -> float:
        """
        Predict probability of acceptance.

        Args:
            features: Either a dict with feature names or array in EXPECTED_FEATURES order.

        Returns:
            Probability in [0, 1].
        """
        if isinstance(features, dict):
            # Validate all required features present
            missing = set(EXPECTED_FEATURES) - set(features.keys())
            if missing:
                raise ValueError(f"Missing features: {missing}")
            x = np.array([features[name] for name in EXPECTED_FEATURES], dtype=float)
        else:
            x = np.asarray(features, dtype=float)
            if x.shape != (len(EXPECTED_FEATURES),):
                raise ValueError(f"Expected array of shape ({len(EXPECTED_FEATURES)},), got {x.shape}")

        # Validate features are finite first (NaN check)
        if not np.all(np.isfinite(x)):
            raise ValueError("Features must be finite")
        # Validate feature bounds
        if not np.all((x >= 0.0) & (x <= 1.0)):
            raise ValueError("All features must be in [0, 1] range")

        # Compute linear predictor
        linear = self.intercept + np.dot(self.weights, x)

        # Apply sigmoid with numerical stability
        if linear >= 0:
            return 1.0 / (1.0 + np.exp(-linear))  # type: ignore[no-any-return]
        else:
            return float(np.exp(linear) / (1.0 + np.exp(linear)))

    def predict_score(self, features: dict[str, float] | np.ndarray) -> float:
        """
        Predict score scaled to 0-100 (matching Backend's scoring).

        Args:
            features: Either a dict with feature names or array in EXPECTED_FEATURES order.

        Returns:
            Score in [0, 100] range.
        """
        prob = self.predict_proba(features)
        return round(prob * 100, 3)

    def predict(self, features: dict[str, float] | np.ndarray) -> PredictionResult:
        """
        Full prediction with probability, score, and feature echo.

        Args:
            features: Input features.

        Returns:
            PredictionResult with score, probability, and features.
        """
        if isinstance(features, dict):
            x = np.array([features[name] for name in EXPECTED_FEATURES], dtype=float)
        else:
            x = np.asarray(features, dtype=float)
            if x.shape != (len(EXPECTED_FEATURES),):
                raise ValueError(
                    f"Expected array of shape ({len(EXPECTED_FEATURES)},), got {x.shape}"
                )

        feat_dict = {name: float(x[i]) for i, name in enumerate(EXPECTED_FEATURES)}
        prob = self.predict_proba(x)
        score = round(prob * 100, 3)

        return PredictionResult(
            score=score,
            probability=prob,
            features=feat_dict,
        )

    def batch_predict(self, features_list: list[dict[str, float]]) -> list[PredictionResult]:
        """Predict for multiple feature sets."""
        return [self.predict(f) for f in features_list]

    def get_metadata(self) -> dict[str, Any]:
        """Get model metadata.

        Coefficients are always reported in raw feature space.
        """
        return {
            "algorithmVersion": MODEL_VERSION,
            "technique": "binary logistic regression with L2 regularization",
            "target": "simulated passenger acceptance conditional on an eligible route match",
            "features": EXPECTED_FEATURES,
            "coefficientsSpace": "raw_features",
            "intercept": self.intercept,
            "weights": self.weights.tolist(),
        }

    def to_json(self) -> str:
        """Serialize model to JSON string (Backend-compatible)."""
        return json.dumps(self.get_metadata(), indent=2)

    def save_json(self, path: str | Path) -> None:
        """Save model to JSON file."""
        path = Path(path)
        path.write_text(self.to_json())
        logger.info("Saved model to %s", path)


def validate_input_features(features: dict[str, float]) -> tuple[bool, list[str]]:
    """
    Validate input features for prediction.

    Returns:
        (is_valid, error_messages)
    """
    errors = []

    # Check required features
    missing = set(EXPECTED_FEATURES) - set(features.keys())
    if missing:
        errors.append(f"Missing features: {missing}")

    # Check extra features
    extra = set(features.keys()) - set(EXPECTED_FEATURES)
    if extra:
        # Extra features are allowed but ignored
        pass

    # Check value ranges
    for name in EXPECTED_FEATURES:
        if name in features:
            value = features[name]
            if not isinstance(value, (int, float)):
                errors.append(f"Feature '{name}' must be numeric, got {type(value).__name__}")
            elif not np.isfinite(value):
                errors.append(f"Feature '{name}' must be finite")
            elif not (0.0 <= value <= 1.0):
                errors.append(f"Feature '{name}' must be in [0, 1], got {value}")

    return len(errors) == 0, errors
