#!/usr/bin/env python
"""
Reproduction script for Rutitas ML pipeline.

Runs the complete pipeline from data generation to model training and evaluation.
All steps are deterministic with fixed seeds for reproducibility.

Usage:
    python reproduce.py [--output-dir DIR] [--epochs N] [--samples N]
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

import numpy as np

from rutitas_ml.data import generate_dataset, GeneratorConfig, split_by_scenario
from rutitas_ml.training import train_model, TrainingConfig, EXPECTED_FEATURES
from rutitas_ml.evaluation import check_leakage, evaluate_model
from rutitas_ml.inference import LogisticRegressionPredictor
from rutitas_ml.registry import ModelRegistry, create_model_metadata
from rutitas_ml.common.hashes import sha256_file
from rutitas_ml.common.logging import setup_logging, get_logger

logger = get_logger(__name__)


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Reproduce Rutitas ML pipeline")
    parser.add_argument(
        "--output-dir",
        type=Path,
        default=Path("output"),
        help="Output directory for artifacts",
    )
    parser.add_argument(
        "--epochs",
        type=int,
        default=900,
        help="Number of training epochs",
    )
    parser.add_argument(
        "--samples",
        type=int,
        default=3000,
        help="Number of synthetic samples to generate",
    )
    parser.add_argument(
        "--scenarios",
        type=int,
        default=100,
        help="Number of scenarios",
    )
    parser.add_argument(
        "--train-ratio",
        type=float,
        default=0.8,
        help="Train/test split ratio",
    )
    parser.add_argument(
        "--data-seed",
        type=int,
        default=20261202,
        help="Random seed for data generation",
    )
    parser.add_argument(
        "--split-seed",
        type=int,
        default=1809,
        help="Random seed for train/test split",
    )
    parser.add_argument(
        "--model-version",
        type=str,
        default="synthetic-logreg-v1",
        help="Model version string",
    )
    parser.add_argument(
        "--register",
        action="store_true",
        help="Register model in local registry",
    )
    parser.add_argument(
        "--verbose",
        action="store_true",
        help="Enable verbose logging",
    )
    return parser.parse_args()


def main() -> int:
    args = parse_args()

    # Setup logging
    setup_logging(level="DEBUG" if args.verbose else "INFO")

    logger.info("Starting Rutitas ML pipeline reproduction")
    logger.info("Args: %s", vars(args))

    # Create output directory
    output_dir = args.output_dir
    output_dir.mkdir(parents=True, exist_ok=True)

    data_dir = output_dir / "data"
    models_dir = output_dir / "models"
    artifacts_dir = output_dir / "artifacts"
    registry_dir = output_dir / "registry"

    for d in [data_dir, models_dir, artifacts_dir, registry_dir]:
        d.mkdir(parents=True, exist_ok=True)

    # 1. Generate dataset
    logger.info("Step 1: Generating synthetic dataset")
    gen_config = GeneratorConfig(
        n_samples=args.samples,
        n_scenarios=args.scenarios,
        data_seed=args.data_seed,
    )
    gen_result = generate_dataset(gen_config)

    # Save dataset
    dataset_path = data_dir / "dataset.parquet"
    gen_result.save_parquet(dataset_path)
    gen_result.to_json(data_dir / "generation_metadata.json")

    logger.info(
        "Dataset generated: %d samples, %d scenarios, positive_rate=%.4f, hash=%s",
        len(gen_result.dataframe),
        gen_result.dataframe["scenarioId"].nunique(),
        gen_result.positive_rate,
        gen_result.dataset_hash[:16] + "...",
    )

    # 2. Split by scenario
    logger.info("Step 2: Splitting dataset by scenario")
    train_df, test_df = split_by_scenario(
        gen_result.dataframe,
        train_ratio=args.train_ratio,
        split_seed=args.split_seed,
    )

    # 3. Check for leakage
    logger.info("Step 3: Checking for data leakage")
    leakage = check_leakage(train_df, test_df, list(gen_result.dataframe.columns[:5]))
    if not leakage["passed"]:
        logger.warning("Leakage detected: %s", leakage["issues"])
    else:
        logger.info("No leakage detected")

    # 4. Train model
    logger.info("Step 4: Training logistic regression model")
    train_config = TrainingConfig(
        n_samples=args.samples,
        n_scenarios=args.scenarios,
        data_seed=args.data_seed,
        split_seed=args.split_seed,
        train_ratio=args.train_ratio,
        epochs=args.epochs,
    )

    train_result = train_model(
        train_df,
        test_df,
        train_config,
        dataset_content_hash=gen_result.dataset_hash,
    )

    logger.info(
        "Training complete: train_auc=%.4f, test_auc=%.4f",
        train_result.train_metrics["auc"],
        train_result.test_metrics["auc"],
    )
    logger.info(
        "Heuristic: train_auc=%.4f, test_auc=%.4f",
        train_result.train_metrics.get("heuristicAuc", 0),
        train_result.test_metrics.get("heuristicAuc", 0),
    )

    # 5. Evaluate model against the heuristic on identical rows and labels
    logger.info("Step 5: Evaluating model and heuristic baseline")
    X_test = test_df[EXPECTED_FEATURES].to_numpy(dtype=float)

    evaluation = evaluate_model(
        train_result.model,
        train_result.scaler,
        test_df,
        EXPECTED_FEATURES,
        train_df=train_df,
    )
    comparison = evaluation.comparison

    logger.info(
        "Comparison: model_auc=%.4f, heuristic_auc=%.4f, diff=%.4f",
        comparison["model_auc"],
        comparison["heuristic_auc"],
        comparison["auc_difference"],
    )

    # 6. Save artifacts
    logger.info("Step 6: Saving artifacts")
    model_json_path = artifacts_dir / "model.json"
    train_result.save_model(model_json_path)

    evaluation_path = artifacts_dir / "evaluation.json"
    evaluation.to_json(evaluation_path)

    metadata_path = artifacts_dir / "training_metadata.json"

    dataset_file_sha = sha256_file(dataset_path)
    model_file_sha = sha256_file(model_json_path)
    train_result.to_json(
        metadata_path,
        artifact_hashes={
            "datasetFileSha256": dataset_file_sha,
            "modelFileSha256": model_file_sha,
        },
    )
    metadata_file_sha = sha256_file(metadata_path)
    evaluation_file_sha = sha256_file(evaluation_path)

    # Explicit hash scopes. File hashes identify bytes on disk; content hashes
    # identify the logical dataset; fingerprints identify the exported model.
    checksums = {
        "dataset": {
            "path": "data/dataset.parquet",
            "fileSha256": dataset_file_sha,
            "contentSha256": train_result.dataset_hash,
        },
        "model": {
            "path": "artifacts/model.json",
            "fileSha256": model_file_sha,
            "fingerprintSha256": train_result.model_hash,
        },
        "trainingMetadata": {
            "path": "artifacts/training_metadata.json",
            "fileSha256": metadata_file_sha,
        },
        "evaluation": {
            "path": "artifacts/evaluation.json",
            "fileSha256": evaluation_file_sha,
        },
        "hashSemantics": {
            "fileSha256": "SHA-256 of the raw bytes of the named file",
            "contentSha256": "SHA-256 of the canonical CSV content of the full dataset",
            "fingerprintSha256": "SHA-256 of canonical JSON of exported raw coefficients and preprocessing",
        },
    }
    (artifacts_dir / "checksums.json").write_text(json.dumps(checksums, indent=2))

    # The .txt files now contain file hashes (previously they mixed content
    # hashes and model fingerprints, which made verification ambiguous).
    (artifacts_dir / "dataset_hash.txt").write_text(dataset_file_sha)
    (artifacts_dir / "model_hash.txt").write_text(model_file_sha)

    logger.info("Model saved to %s", model_json_path)
    logger.info("Metadata saved to %s", metadata_path)
    logger.info("Evaluation saved to %s", evaluation_path)

    # 6b. Verify inference and artifact/pipeline equivalence
    logger.info("Step 7: Verifying inference and artifact equivalence")
    predictor = LogisticRegressionPredictor.from_json(model_json_path)

    pipeline_probs = train_result.model.predict_proba(
        train_result.scaler.transform(X_test)
    )[:, 1]
    artifact_probs = np.array([predictor.predict_proba(row) for row in X_test])
    max_diff = float(np.max(np.abs(pipeline_probs - artifact_probs)))
    if max_diff > 1e-9:
        raise RuntimeError(
            "Exported model does not reproduce the trained pipeline: "
            f"max probability difference = {max_diff:.3e}"
        )
    logger.info("Artifact/pipeline equivalence verified: max |diff| = %.3e", max_diff)

    # Test a few predictions
    test_features = [
        {"originCloseness": 0.8, "destinationCloseness": 0.7, "timeCloseness": 0.6,
         "directionSimilarity": 0.5, "seatCushion": 0.9},
        {"originCloseness": 0.2, "destinationCloseness": 0.3, "timeCloseness": 0.4,
         "directionSimilarity": 0.5, "seatCushion": 0.6},
    ]

    for feat in test_features:
        score = predictor.predict_score(feat)
        prob = predictor.predict_proba(feat)
        logger.info("  Features: %s -> score=%.1f, prob=%.4f", feat, score, prob)

    # 7. Register model (optional)
    if args.register:
        logger.info("Step 8: Registering model in local registry")
        registry = ModelRegistry(output_dir / "registry")

        metadata = create_model_metadata(
            version="synthetic-logreg-v1",
            algorithm="binary logistic regression with L2 regularization",
            dataset_hash=train_result.dataset_hash,
            model_hash=train_result.model_hash,
            train_metrics=train_result.train_metrics,
            test_metrics=train_result.test_metrics,
            config={
                "solver": train_config.solver,
                "max_iter": train_config.max_iter,
                "tol": train_config.tol,
                "l2": train_config.l2,
                "C": train_config.C,
                "data_seed": train_config.data_seed,
                "split_seed": train_config.split_seed,
                "legacy_unused_epochs": train_config.epochs,
                "legacy_unused_learning_rate": train_config.learning_rate,
            },
            artifact_path=str(model_json_path),
            metadata_path="",
        )

        version = registry.register_model(
            model_json_path,
            metadata,
            copy_artifact=True,
        )
        logger.info("Model registered as version: %s", version)

    # Final summary
    logger.info("=" * 60)
    logger.info("REPRODUCTION COMPLETE")
    logger.info("=" * 60)
    logger.info("Dataset hash: %s", train_result.dataset_hash)
    logger.info("Model hash: %s", train_result.model_hash)
    logger.info("Train AUC: %.4f", train_result.train_metrics["auc"])
    logger.info("Test AUC: %.4f", train_result.test_metrics["auc"])
    logger.info("Heuristic Test AUC: %.4f", train_result.test_metrics.get("heuristicAuc", 0))
    logger.info("AUC Difference: %.4f", comparison["auc_difference"])
    logger.info("Artifacts saved to: %s", output_dir)
    logger.info("Run ID: %s", train_result.dataset_hash[:8])

    return 0


if __name__ == "__main__":
    sys.exit(main())