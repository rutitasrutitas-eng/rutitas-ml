"""Evaluation module for Rutitas ML."""

from rutitas_ml.evaluation.evaluator import (
    EXPECTED_FEATURES,
    EvaluationResult,
    check_leakage,
    compare_with_heuristic,
    evaluate_by_segment,
    evaluate_model,
)

__all__ = [
    "EvaluationResult",
    "evaluate_model",
    "evaluate_by_segment",
    "check_leakage",
    "compare_with_heuristic",
    "EXPECTED_FEATURES",
]
