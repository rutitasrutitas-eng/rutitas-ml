"""Tests that the exported artifact reproduces the trained pipeline."""

from __future__ import annotations

import hashlib
import json
import tempfile
from pathlib import Path

import joblib
import numpy as np
import pytest

from rutitas_ml.common.hashes import sha256_file
from rutitas_ml.data import GeneratorConfig, generate_dataset, split_by_scenario
from rutitas_ml.inference import LogisticRegressionPredictor
from rutitas_ml.training import (
    EXPECTED_FEATURES,
    TrainingConfig,
    compute_model_fingerprint,
    train_model,
)


@pytest.fixture(scope="module")
def trained_pipeline():
    """Train a small model once for all equivalence tests."""
    generator_config = GeneratorConfig(n_samples=600, n_scenarios=60, data_seed=42)
    generation = generate_dataset(generator_config)
    train_df, test_df = split_by_scenario(
        generation.dataframe, train_ratio=0.8, split_seed=1809
    )
    training_config = TrainingConfig(n_samples=600, n_scenarios=60, epochs=100)
    result = train_model(
        train_df,
        test_df,
        training_config,
        dataset_content_hash=generation.dataset_hash,
    )
    return result, train_df, test_df, generation


def test_exported_model_matches_pipeline_probabilities(trained_pipeline):
    """model.json must reproduce the scaled pipeline on raw features."""
    result, _, test_df, _ = trained_pipeline

    with tempfile.TemporaryDirectory() as tmpdir:
        model_path = Path(tmpdir) / "model.json"
        result.save_model(model_path)
        predictor = LogisticRegressionPredictor.from_json(model_path)

    X_test = test_df[EXPECTED_FEATURES].to_numpy(dtype=float)
    pipeline_probs = result.model.predict_proba(result.scaler.transform(X_test))[:, 1]
    artifact_probs = np.array([predictor.predict_proba(row) for row in X_test])

    np.testing.assert_allclose(artifact_probs, pipeline_probs, rtol=0.0, atol=1e-12)
    assert float(np.max(np.abs(artifact_probs - pipeline_probs))) <= 1e-12


def test_exported_model_declares_raw_space_and_preprocessing(trained_pipeline):
    result, _, _, _ = trained_pipeline

    with tempfile.TemporaryDirectory() as tmpdir:
        model_path = Path(tmpdir) / "model.json"
        result.save_model(model_path)
        payload = json.loads(model_path.read_text())

    assert payload["coefficientsSpace"] == "raw_features"
    assert payload["features"] == EXPECTED_FEATURES
    assert len(payload["weights"]) == len(EXPECTED_FEATURES)
    assert payload["preprocessing"]["type"] == "StandardScaler"
    assert len(payload["preprocessing"]["mean"]) == len(EXPECTED_FEATURES)
    assert len(payload["preprocessing"]["scale"]) == len(EXPECTED_FEATURES)

    # Exported weights are the folded raw-space values, not the scaled ones.
    np.testing.assert_allclose(payload["weights"], result.coefficients, atol=0.0)
    np.testing.assert_allclose(
        result.coefficients, result.scaled_coefficients / result.scaler.scale_, atol=0.0
    )


def test_model_fingerprint_is_recomputable_from_json(trained_pipeline):
    result, _, _, _ = trained_pipeline

    with tempfile.TemporaryDirectory() as tmpdir:
        model_path = Path(tmpdir) / "model.json"
        result.save_model(model_path)
        payload = json.loads(model_path.read_text())

    recomputed = compute_model_fingerprint(
        payload["intercept"],
        np.asarray(payload["weights"]),
        np.asarray(payload["preprocessing"]["mean"]),
        np.asarray(payload["preprocessing"]["scale"]),
        payload["features"],
    )

    assert recomputed == payload["hashes"]["modelFingerprintSha256"]
    assert recomputed == result.model_hash


def test_dataset_content_hash_is_recorded_in_artifact(trained_pipeline):
    result, _, _, generation = trained_pipeline

    with tempfile.TemporaryDirectory() as tmpdir:
        model_path = Path(tmpdir) / "model.json"
        result.save_model(model_path)
        payload = json.loads(model_path.read_text())

    assert result.dataset_hash == generation.dataset_hash
    assert payload["training"]["datasetContentSha256"] == generation.dataset_hash
    assert payload["training"]["datasetSha256"] == generation.dataset_hash


def test_from_training_artifact_folds_scaler(trained_pipeline):
    result, _, test_df, _ = trained_pipeline

    with tempfile.TemporaryDirectory() as tmpdir:
        artifact_path = Path(tmpdir) / "model.joblib"
        joblib.dump((result.model, result.scaler), artifact_path)
        predictor = LogisticRegressionPredictor.from_training_artifact(artifact_path)

    X_test = test_df[EXPECTED_FEATURES].to_numpy(dtype=float)
    pipeline_probs = result.model.predict_proba(result.scaler.transform(X_test))[:, 1]
    artifact_probs = np.array([predictor.predict_proba(row) for row in X_test])

    np.testing.assert_allclose(artifact_probs, pipeline_probs, rtol=0.0, atol=1e-12)


def test_sha256_file_matches_hashlib(tmp_path):
    path = tmp_path / "payload.bin"
    content = b"rutitas-ml-artifact-integrity"
    path.write_bytes(content)

    assert sha256_file(path) == hashlib.sha256(content).hexdigest()
