"""Evaluation module for Rutitas ML."""

from rutitas_ml.evaluation.evaluator import (
    EvaluationResult,
    evaluate_model,
    evaluate_by_segment,
    check_leakage,
    compare_with_heuristic,
    EXPECTED_FEATURES,
)

__all__ = [
    "EvaluationResult",
    "evaluate_model",
    "evaluate_by_segment",
    "check_leakage",
    "compare_with_heuristic",
    "EXPECTED_FEATURES",
]