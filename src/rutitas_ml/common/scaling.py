"""Scaling helpers shared by training and inference.

The training pipeline fits a ``StandardScaler`` before logistic regression, but
the exported artifact must be usable directly on raw ``[0, 1]`` features. For
``z = (x - mean) / scale`` and ``logit = b + w·z``, the equivalent raw-space
model is::

    w_raw = w / scale
    b_raw = b - sum(w * mean / scale)

Folding the scaler here keeps a single implementation for the trainer, the
exported JSON, and the predictor.
"""

from __future__ import annotations

from collections.abc import Sequence

import numpy as np


def fold_standard_scaler(
    intercept: float,
    coefficients: Sequence[float] | np.ndarray,
    mean: Sequence[float] | np.ndarray,
    scale: Sequence[float] | np.ndarray,
) -> tuple[float, np.ndarray]:
    """Fold ``StandardScaler`` parameters into raw-feature coefficients.

    Args:
        intercept: Intercept learned in scaled space.
        coefficients: Weights learned in scaled space.
        mean: ``StandardScaler.mean_`` values.
        scale: ``StandardScaler.scale_`` values.

    Returns:
        ``(raw_intercept, raw_coefficients)`` in raw feature space.

    Raises:
        ValueError: If shapes differ, values are non-finite, or any scale is
            not strictly positive.
    """
    coefficients_array = np.asarray(coefficients, dtype=float)
    mean_array = np.asarray(mean, dtype=float)
    scale_array = np.asarray(scale, dtype=float)
    intercept_value = float(intercept)

    if not np.isfinite(intercept_value):
        raise ValueError("Intercept must be finite")
    if coefficients_array.shape != mean_array.shape or coefficients_array.shape != scale_array.shape:
        raise ValueError(
            "Coefficient, scaler mean and scaler scale dimensions must match"
        )
    if not np.all(np.isfinite(coefficients_array)):
        raise ValueError("Coefficients must be finite")
    if not np.all(np.isfinite(mean_array)) or not np.all(np.isfinite(scale_array)):
        raise ValueError("Scaler parameters must be finite")
    if np.any(scale_array <= 0):
        raise ValueError("Scaler scale values must be strictly positive")

    raw_coefficients = coefficients_array / scale_array
    raw_intercept = intercept_value - float(
        np.dot(coefficients_array, mean_array / scale_array)
    )
    return raw_intercept, raw_coefficients


__all__ = ["fold_standard_scaler"]
