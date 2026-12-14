"""
Feature engineering for Rutitas route recommendation.

Defines feature contracts, validation, and transformations.
All features must be in [0, 1] range as required by the Backend model.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any

import numpy as np
import pandas as pd

from rutitas_ml.common.logging import get_logger

logger = get_logger(__name__)

# Feature contract matching Backend's TrainedRouteModel.ExpectedFeatures
FEATURE_CONTRACT = {
    "originCloseness": {"type": "float", "min": 0.0, "max": 1.0, "unit": "normalized"},
    "destinationCloseness": {"type": "float", "min": 0.0, "max": 1.0, "unit": "normalized"},
    "timeCloseness": {"type": "float", "min": 0.0, "max": 1.0, "unit": "normalized"},
    "directionSimilarity": {"type": "float", "min": 0.0, "max": 1.0, "unit": "cosine"},
    "seatCushion": {"type": "float", "min": 0.0, "max": 1.0, "unit": "normalized"},
}

FEATURE_NAMES = list(FEATURE_CONTRACT.keys())


@dataclass(frozen=True)
class FeatureSpec:
    """Specification for a single feature."""

    name: str
    dtype: type
    min_value: float
    max_value: float
    unit: str
    description: str = ""

    def validate(self, value: float) -> bool:
        """Check if a single value is within bounds."""
        return self.min_value <= value <= self.max_value

    def validate_array(self, arr: np.ndarray) -> tuple[bool, list[str]]:
        """Validate entire array, return (is_valid, error_messages)."""
        errors = []
        if not np.all(np.isfinite(arr)):
            errors.append(f"{self.name}: contains non-finite values")
        if np.any(arr < self.min_value) or np.any(arr > self.max_value):
            errors.append(
                f"{self.name}: values outside [{self.min_value}, {self.max_value}]"
            )
        return len(errors) == 0, errors


# Build feature specs from contract
FEATURE_SPECS = {
    name: FeatureSpec(
        name=name,
        dtype=float,
        min_value=spec["min"],  # type: ignore[arg-type]
        max_value=spec["max"],  # type: ignore[arg-type]
        unit=spec["unit"],  # type: ignore[arg-type]
    )
    for name, spec in FEATURE_CONTRACT.items()
}


class FeatureValidator:
    """Validates feature matrices against the feature contract."""

    def __init__(self, feature_names: list[str] | None = None):
        self.feature_names = feature_names or list(FEATURE_CONTRACT.keys())
        self.specs = {name: FEATURE_SPECS[name] for name in self.feature_names}

    def validate_matrix(self, X: np.ndarray) -> tuple[bool, list[str]]:
        """
        Validate feature matrix.

        Args:
            X: Feature matrix of shape (n_samples, n_features)

        Returns:
            (is_valid, error_messages)
        """
        errors = []

        if X.ndim != 2:
            errors.append(f"Expected 2D array, got {X.ndim}D")
            return False, errors

        n_features = len(self.feature_names)
        if X.shape[1] != n_features:
            errors.append(
                f"Expected {n_features} features, got {X.shape[1]}"
            )
            return False, errors

        if not np.all(np.isfinite(X)):
            errors.append("Feature matrix contains non-finite values (NaN/Inf)")

        # Per-feature validation
        for i, name in enumerate(self.feature_names):
            spec = self.specs[name]
            col = X[:, i]
            valid, errs = spec.validate_array(col)
            if not valid:
                errors.extend(errs)

        return len(errors) == 0, errors

    def validate_dataframe(self, df: pd.DataFrame) -> tuple[bool, list[str]]:
        """Validate a DataFrame with expected feature columns."""
        errors = []

        missing = set(self.feature_names) - set(df.columns)
        if missing:
            errors.append(f"Missing columns: {missing}")

        extra = set(df.columns) - set(self.feature_names) - {"scenarioId", "label"}
        if extra:
            errors.append(f"Unexpected columns: {extra}")

        if not errors:
            X = df[self.feature_names].values
            valid, errs = self.validate_matrix(X)
            if not valid:
                errors.extend(errs)

        return len(errors) == 0, errors


def get_feature_contract() -> dict[str, dict[str, Any]]:
    """Get the feature contract as a serializable dictionary."""
    return {name: dict(spec) for name, spec in FEATURE_CONTRACT.items()}


def validate_features(X: np.ndarray) -> tuple[bool, list[str]]:
    """Convenience function to validate feature matrix."""
    validator = FeatureValidator()
    return validator.validate_matrix(X)
