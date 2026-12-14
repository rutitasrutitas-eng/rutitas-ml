"""Unit tests for model registry."""

import tempfile
from pathlib import Path

import pytest

from rutitas_ml.registry import ModelMetadata, ModelRegistry, create_model_metadata


class TestModelMetadata:
    """Tests for ModelMetadata."""

    def test_create_metadata(self):
        metadata = create_model_metadata(
            version="test-v1",
            algorithm="logistic regression",
            dataset_hash="abc123",
            model_hash="def456",
            train_metrics={"auc": 0.8},
            test_metrics={"auc": 0.75},
            config={"epochs": 100},
            artifact_path="models/test-v1/model.joblib",
            metadata_path="models/test-v1/metadata.json",
        )

        assert metadata.version == "test-v1"
        assert metadata.algorithm == "logistic regression"
        assert metadata.dataset_hash == "abc123"
        assert metadata.train_metrics["auc"] == 0.8

    def test_to_from_dict(self):
        metadata = create_model_metadata(
            version="test-v1",
            algorithm="logistic regression",
            dataset_hash="abc123",
            model_hash="def456",
            train_metrics={"auc": 0.8},
            test_metrics={"auc": 0.75},
            config={},
            artifact_path="",
            metadata_path="",
        )

        d = metadata.to_dict()
        restored = ModelMetadata.from_dict(d)

        assert restored.version == metadata.version
        assert restored.algorithm == metadata.algorithm
        assert restored.dataset_hash == metadata.dataset_hash

    def test_to_from_json(self):
        metadata = create_model_metadata(
            version="test-v1",
            algorithm="logistic regression",
            dataset_hash="abc123",
            model_hash="def456",
            train_metrics={"auc": 0.8},
            test_metrics={"auc": 0.75},
            config={},
            artifact_path="",
            metadata_path="",
        )

        json_str = metadata.to_json()
        restored = ModelMetadata.from_json(json_str)

        assert restored.version == metadata.version
        assert restored.dataset_hash == metadata.dataset_hash


class TestModelRegistry:
    """Tests for ModelRegistry."""

    @pytest.fixture
    def temp_registry(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            yield Path(tmpdir) / "registry"

    def test_register_and_get_model(self, temp_registry):
        registry = ModelRegistry(temp_registry)

        # Create dummy artifact
        artifact_path = temp_registry / "model.joblib"
        artifact_path.write_text("dummy model content")

        metadata = create_model_metadata(
            version="v1",
            algorithm="logistic regression",
            dataset_hash="abc123",
            model_hash="def456",
            train_metrics={"auc": 0.8},
            test_metrics={"auc": 0.75},
            config={"epochs": 100},
            artifact_path=str(artifact_path),
            metadata_path="",
        )

        version = registry.register_model(artifact_path, metadata, copy_artifact=True)

        assert version == "v1"
        assert "v1" in registry.index["models"]

        # Retrieve
        metadata_retrieved = registry.get_model("v1")
        assert metadata_retrieved.version == "v1"
        assert metadata_retrieved.dataset_hash == "abc123"

    def test_duplicate_version_fails(self, temp_registry):
        registry = ModelRegistry(temp_registry)

        artifact_path = temp_registry / "model.joblib"
        artifact_path.write_text("dummy")

        metadata = create_model_metadata(
            version="v1",
            algorithm="lr",
            dataset_hash="abc",
            model_hash="def",
            train_metrics={},
            test_metrics={},
            config={},
            artifact_path=str(temp_registry / "model.joblib"),
            metadata_path="v1/metadata.json",
        )

        registry.register_model(artifact_path, metadata)

        # Try to register same version again
        with pytest.raises(ValueError, match="already registered"):
            registry.register_model(artifact_path, metadata)

    def test_list_models(self, temp_registry):
        registry = ModelRegistry(temp_registry)

        # Register two models
        for v in ["v1", "v2"]:
            artifact = temp_registry / f"model_{v}.joblib"
            artifact.write_text("dummy")

            meta = create_model_metadata(
                version=v,
                algorithm="lr",
                dataset_hash="abc",
                model_hash="def",
                train_metrics={},
                test_metrics={},
                config={},
                artifact_path=str(artifact),
                metadata_path=f"{v}/metadata.json",
            )
            registry.register_model(artifact, meta)

        models = registry.list_models()
        assert len(models) == 2
        assert models[0]["version"] == "v2"  # Most recent first
        assert models[1]["version"] == "v1"

    def test_get_latest(self, temp_registry):
        registry = ModelRegistry(temp_registry)

        # No models
        assert registry.get_latest() is None

        # Add one
        artifact = temp_registry / "model.joblib"
        artifact.write_text("dummy")
        meta = create_model_metadata(
            version="v1",
            algorithm="lr",
            dataset_hash="abc",
            model_hash="def",
            train_metrics={},
            test_metrics={},
            config={},
            artifact_path=str(artifact),
            metadata_path="",
        )
        registry.register_model(artifact, meta)

        latest = registry.get_latest()
        assert latest.version == "v1"

    def test_verify_model(self, temp_registry):
        registry = ModelRegistry(temp_registry)

        artifact = temp_registry / "model.joblib"
        artifact.write_text("dummy model content")

        meta = create_model_metadata(
            version="v1",
            algorithm="lr",
            dataset_hash="abc",
            model_hash="def",
            train_metrics={},
            test_metrics={},
            config={},
            artifact_path=str(artifact),
            metadata_path="v1/metadata.json",
        )
        registry.register_model(artifact, meta)

        result = registry.verify_model("v1")

        assert result["version"] == "v1"
        assert result["artifact_hash_match"] is True
        assert result["metadata_hash_match"] is True

    def test_remove_model(self, temp_registry):
        registry = ModelRegistry(temp_registry)

        artifact = temp_registry / "model.joblib"
        artifact.write_text("dummy")

        meta = create_model_metadata(
            version="v1",
            algorithm="lr",
            dataset_hash="abc",
            model_hash="def",
            train_metrics={},
            test_metrics={},
            config={},
            artifact_path=str(artifact),
            metadata_path="v1/metadata.json",
        )
        registry.register_model(artifact, meta)

        assert "v1" in registry.index["models"]

        registry.remove_model("v1")

        assert "v1" not in registry.index["models"]

    def test_get_nonexistent_fails(self, temp_registry):
        registry = ModelRegistry(temp_registry)

        with pytest.raises(KeyError):
            registry.get_model("nonexistent")
