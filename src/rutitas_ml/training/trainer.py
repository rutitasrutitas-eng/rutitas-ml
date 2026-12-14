"""
Training pipeline for logistic regression model.

Implements reproducible training with fixed seeds, configurable hyperparameters,
and model serialization compatible with Backend's TrainedRouteModel.
"""

from __future__ import annotations

import json
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler

from rutitas_ml.common.hashes import sha256_json, sha256_text
from rutitas_ml.common.logging import get_logger
from rutitas_ml.common.scaling import fold_standard_scaler
from rutitas_ml.data import FEATURE_NAMES
from rutitas_ml.features import validate_features

logger = get_logger(__name__)

# Model version must match Backend's TrainedRouteModel.Version
MODEL_VERSION = "synthetic-logreg-v1"

# Expected feature order must match Backend
EXPECTED_FEATURES = [
    "originCloseness",
    "destinationCloseness",
    "timeCloseness",
    "directionSimilarity",
    "seatCushion",
]


@dataclass(frozen=True)
class TrainingConfig:
    """Configuration for model training."""

    # Data
    data_seed: int = 20261202
    split_seed: int = 1809
    train_ratio: float = 0.8

    # Legacy CLI fields retained for compatibility. The sklearn lbfgs solver
    # trains to convergence and does not use epochs or learning_rate.
    epochs: int = 900
    learning_rate: float = 0.8
    l2: float = 0.002
    # sklearn LogisticRegression uses C = 1/lambda, so C = 1/l2
    C: float = field(init=False)
    max_iter: int = 1000
    tol: float = 1e-4
    solver: str = "lbfgs"
    random_state: int = 42

    # Data generation
    n_samples: int = 3000
    n_scenarios: int = 100

    def __post_init__(self) -> None:
        object.__setattr__(self, "C", 1.0 / self.l2 if self.l2 > 0 else 1e6)


@dataclass
class TrainingResult:
    """Result of model training."""

    model: LogisticRegression
    scaler: StandardScaler
    config: TrainingConfig
    train_metrics: dict[str, float]
    test_metrics: dict[str, float]
    dataset_hash: str
    model_hash: str
    coefficients: np.ndarray
    intercept: float
    scaled_coefficients: np.ndarray
    scaled_intercept: float

    def to_json(self, path: str | Path, artifact_hashes: dict[str, str] | None = None) -> None:
        """Save training metadata to JSON.

        Args:
            path: Destination path.
            artifact_hashes: Optional file-level SHA-256 values computed after
                writing the artifacts (for example ``modelFileSha256`` and
                ``datasetFileSha256``). They are recorded separately from the
                content hash and the model fingerprint.
        """
        path = Path(path)
        metadata = {
            "model_version": MODEL_VERSION,
            "config": {
                "data_seed": self.config.data_seed,
                "split_seed": self.config.split_seed,
                "train_ratio": self.config.train_ratio,
                "solver": self.config.solver,
                "max_iter": self.config.max_iter,
                "tol": self.config.tol,
                "l2": self.config.l2,
                "C": self.config.C,
                "random_state": self.config.random_state,
                "n_samples": self.config.n_samples,
                "n_scenarios": self.config.n_scenarios,
            },
            "legacy_unused_config": {
                "epochs": self.config.epochs,
                "learning_rate": self.config.learning_rate,
                "note": "Not used by sklearn lbfgs; retained for CLI compatibility.",
            },
            "dataset_hash": self.dataset_hash,
            "dataset_content_sha256": self.dataset_hash,
            "model_hash": self.model_hash,
            "model_fingerprint_sha256": self.model_hash,
            "hash_semantics": {
                "dataset_hash": "SHA-256 of the canonical CSV content of the full dataset",
                "dataset_content_sha256": "Alias of dataset_hash; identifies content, not a file",
                "model_hash": "SHA-256 fingerprint of exported raw coefficients and preprocessing",
                "model_fingerprint_sha256": "Alias of model_hash",
                "artifact_file_sha256": "SHA-256 of the bytes of each produced file",
            },
            "artifact_file_sha256": dict(artifact_hashes or {}),
            "coefficients": self.coefficients.tolist(),
            "intercept": float(self.intercept),
            "scaled_coefficients": self.scaled_coefficients.tolist(),
            "scaled_intercept": float(self.scaled_intercept),
            "preprocessing": {
                "type": "StandardScaler",
                "mean": [float(x) for x in self.scaler.mean_],
                "scale": [float(x) for x in self.scaler.scale_],
            },
            "coefficientsSpace": "raw_features",
            "train_metrics": self.train_metrics,
            "test_metrics": self.test_metrics,
            "feature_names": EXPECTED_FEATURES,
        }
        path.write_text(json.dumps(metadata, indent=2))
        logger.info("Saved training metadata to %s", path)

    def save_model(self, path: Path) -> None:
        """Save model in Backend-compatible JSON format.

        The exported intercept and weights are folded into the raw feature
        space so that a consumer applying them to ``[0, 1]`` features obtains
        exactly the same probabilities as the trained pipeline.
        """
        path = Path(path)
        model_dict = {
            "algorithmVersion": MODEL_VERSION,
            "technique": "binary logistic regression with L2 regularization",
            "target": "simulated passenger acceptance conditional on an eligible route match",
            "features": EXPECTED_FEATURES,
            "coefficientsSpace": "raw_features",
            "preprocessing": {
                "type": "StandardScaler",
                "mean": [float(x) for x in self.scaler.mean_],
                "scale": [float(x) for x in self.scaler.scale_],
            },
            "intercept": float(self.intercept),
            "weights": [float(x) for x in self.coefficients],
            "training": {
                "dataSeed": self.config.data_seed,
                "splitSeed": self.config.split_seed,
                "datasetSha256": self.dataset_hash,
                "datasetContentSha256": self.dataset_hash,
                "splitBy": "scenarioId",
                "solver": self.config.solver,
                "maxIter": self.config.max_iter,
                "tol": self.config.tol,
                "l2": self.config.l2,
                "C": self.config.C,
                "trainSamples": self.train_metrics.get("samples", 0),
                "testSamples": self.test_metrics.get("samples", 0),
            },
            "hashes": {
                "modelFingerprintSha256": self.model_hash,
            },
            "hashSemantics": {
                "datasetSha256": "SHA-256 of the canonical CSV content of the full dataset",
                "datasetContentSha256": "Alias of datasetSha256",
                "modelFingerprintSha256": "SHA-256 of canonical JSON of raw coefficients and preprocessing",
            },
            "trainMetrics": self.train_metrics,
            "heldOutMetrics": self.test_metrics,
        }
        path.write_text(json.dumps(model_dict, indent=2))
        logger.info("Saved model to %s", path)


def fold_scaler_into_coefficients(
    model: LogisticRegression,
    scaler: StandardScaler,
) -> tuple[float, np.ndarray]:
    """Fold a fitted ``StandardScaler`` into raw-feature coefficients.

    Thin wrapper around :func:`rutitas_ml.common.scaling.fold_standard_scaler`
    that reads the fitted sklearn objects.
    """
    return fold_standard_scaler(
        float(model.intercept_[0]),
        model.coef_[0],
        scaler.mean_,
        scaler.scale_,
    )


def compute_model_fingerprint(
    intercept: float,
    coefficients: np.ndarray,
    mean: np.ndarray,
    scale: np.ndarray,
    feature_names: list[str],
) -> str:
    """Compute a deterministic fingerprint of the exported model.

    The payload mirrors the model JSON: feature order, raw-space coefficients,
    and the scaler parameters kept for traceability. It can be recomputed from
    ``model.json`` without access to the fitted sklearn objects.
    """
    payload = {
        "modelVersion": MODEL_VERSION,
        "features": list(feature_names),
        "coefficientsSpace": "raw_features",
        "intercept": float(intercept),
        "weights": [float(x) for x in coefficients],
        "preprocessing": {
            "type": "StandardScaler",
            "mean": [float(x) for x in mean],
            "scale": [float(x) for x in scale],
        },
    }
    return sha256_json(payload)


def _compute_dataset_hash(df: pd.DataFrame) -> str:
    """Compute SHA-256 of the canonical CSV representation of a dataset."""
    content = df[FEATURE_NAMES + ["scenarioId", "label"]].to_csv(index=False)
    return sha256_text(content)


def _compute_heuristic_score(
    X: np.ndarray,
    weights: tuple[float, float, float, float, float] = (1.0, 1.0, 1.0, 1.0, 1.0),
) -> np.ndarray:
    """Compute Backend's heuristic score for comparison."""
    w1, w2, w3, w4, w5 = weights
    return 100 * (
        w1 * X[:, 0]
        + w2 * X[:, 1]
        + w3 * X[:, 2]
        + w4 * X[:, 3]
        + w5 * X[:, 4]
    )


def compute_metrics(
    y_true: np.ndarray,
    y_pred_proba: np.ndarray,
    y_pred_heuristic: np.ndarray | None = None,
) -> dict[str, float]:
    """Compute evaluation metrics."""
    from sklearn.metrics import (
        accuracy_score,
        brier_score_loss,
        log_loss,
        roc_auc_score,
    )

    # Optimal threshold for accuracy
    y_pred = (y_pred_proba >= 0.5).astype(int)

    metrics = {
        "samples": len(y_true),
        "positiveRate": float(y_true.mean()),
        "auc": float(roc_auc_score(y_true, y_pred_proba)),
        "accuracyAtHalf": float(accuracy_score(y_true, y_pred)),
        "brierScore": float(brier_score_loss(y_true, y_pred_proba)),
        "logLoss": float(log_loss(y_true, y_pred_proba, labels=[0, 1])),
    }

    if y_pred_heuristic is not None:
        from sklearn.metrics import roc_auc_score
        metrics["heuristicAuc"] = float(roc_auc_score(y_true, y_pred_heuristic))

    return metrics


def train_model(
    train_df: pd.DataFrame,
    test_df: pd.DataFrame,
    config: TrainingConfig | None = None,
    dataset_content_hash: str | None = None,
) -> TrainingResult:
    """
    Train logistic regression model with reproducible pipeline.

    Args:
        train_df: Training dataframe with features, label, scenarioId
        test_df: Test dataframe with features, label, scenarioId
        config: Training configuration. Uses defaults if None.
        dataset_content_hash: Optional content hash of the complete dataset as
            generated. When provided it is recorded in the artifact so that the
            model traces back to the dataset generation metadata. When omitted,
            a hash of ``concat(train_df, test_df)`` is computed (order differs
            from the generated dataset; prefer passing the generation hash).

    Returns:
        TrainingResult with model, metrics, and metadata.
    """
    if config is None:
        config = TrainingConfig()

    logger.info("Starting training with config: %s", config)

    # Extract features and labels
    X_train = train_df[EXPECTED_FEATURES].values
    y_train = train_df["label"].values
    X_test = test_df[EXPECTED_FEATURES].values
    y_test = test_df["label"].values

    # Validate features
    valid, errors = validate_features(np.vstack([X_train, X_test]))
    if not valid:
        raise ValueError(f"Feature validation failed: {errors}")

    # Create pipeline with scaler and logistic regression
    # Using StandardScaler to match typical ML practice
    pipeline = Pipeline([
        ("scaler", StandardScaler()),
        ("clf", LogisticRegression(
            C=config.C,
            max_iter=config.max_iter,
            tol=config.tol,
            solver=config.solver,
            random_state=config.random_state,
        )),
    ])

    # Train
    logger.info("Training model with %d samples", len(X_train))
    pipeline.fit(X_train, y_train)

    # Extract model and scaler
    scaler = pipeline.named_steps["scaler"]
    model = pipeline.named_steps["clf"]

    # Predict probabilities
    y_train_proba = model.predict_proba(scaler.transform(X_train))[:, 1]
    y_test_proba = model.predict_proba(scaler.transform(X_test))[:, 1]

    # Compute heuristic scores for comparison
    train_heuristic = _compute_heuristic_score(train_df[EXPECTED_FEATURES].values)
    test_heuristic = _compute_heuristic_score(test_df[EXPECTED_FEATURES].values)

    # Normalize heuristic scores to [0, 1] for AUC comparison
    max_score = 100 * 5.0  # 5 features * weight 1.0 * 100
    train_heuristic_norm = train_heuristic / max_score
    test_heuristic_norm = test_heuristic / max_score

    # Compute metrics
    train_metrics = compute_metrics(y_train, y_train_proba, train_heuristic_norm)
    test_metrics = compute_metrics(y_test, y_test_proba, test_heuristic_norm)

    # Extract coefficients in both spaces. The exported model must use raw
    # feature space because the Backend applies weights to unscaled features.
    scaled_coefficients = np.asarray(model.coef_[0], dtype=float)
    scaled_intercept = float(model.intercept_[0])
    intercept, coefficients = fold_scaler_into_coefficients(model, scaler)

    # Hash the complete dataset content. Prefer the generation hash so the
    # artifact traces back to generation_metadata.json.
    if dataset_content_hash is None:
        combined_df = pd.concat([train_df, test_df], ignore_index=True)
        dataset_content_hash = _compute_dataset_hash(combined_df)

    # Fingerprint of the exported raw-space model, recomputable from model.json.
    model_hash = compute_model_fingerprint(
        intercept,
        coefficients,
        scaler.mean_,
        scaler.scale_,
        EXPECTED_FEATURES,
    )

    logger.info(
        "Training complete: train_auc=%.4f, test_auc=%.4f, "
        "heuristic_train_auc=%.4f, heuristic_test_auc=%.4f",
        train_metrics["auc"],
        test_metrics["auc"],
        train_metrics.get("heuristicAuc", 0),
        test_metrics.get("heuristicAuc", 0),
    )

    return TrainingResult(
        model=model,
        scaler=scaler,
        config=config,
        train_metrics=train_metrics,
        test_metrics=test_metrics,
        dataset_hash=dataset_content_hash,
        model_hash=model_hash,
        coefficients=coefficients,
        intercept=intercept,
        scaled_coefficients=scaled_coefficients,
        scaled_intercept=scaled_intercept,
    )


def load_model(path: Path) -> dict[str, Any]:
    """Load model from JSON file (Backend-compatible format)."""
    content = path.read_text()
    return json.loads(content)  # type: ignore[no-any-return]
