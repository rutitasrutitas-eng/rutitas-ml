"""
Model registry for Rutitas ML.

Manages model versions, metadata, checksums, and artifacts.
"""

from __future__ import annotations

import hashlib
import json
import shutil
from dataclasses import dataclass, field
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

import joblib

from rutitas_ml.common.logging import get_logger

logger = get_logger(__name__)


@dataclass
class ModelMetadata:
    """Metadata for a registered model."""

    version: str
    algorithm: str
    created_at: str
    dataset_hash: str
    model_hash: str
    train_metrics: dict[str, float]
    test_metrics: dict[str, float]
    config: dict[str, Any]
    artifact_path: str
    metadata_path: str
    git_commit: str | None = None
    git_branch: str | None = None
    author: str | None = None

    def to_dict(self) -> dict[str, Any]:
        return {
            "version": self.version,
            "algorithm": self.algorithm,
            "created_at": self.created_at,
            "dataset_hash": self.dataset_hash,
            "model_hash": self.model_hash,
            "train_metrics": self.train_metrics,
            "test_metrics": self.test_metrics,
            "config": self.config,
            "artifact_path": self.artifact_path,
            "metadata_path": self.metadata_path,
            "git_commit": self.git_commit,
            "git_branch": self.git_branch,
            "author": self.author,
        }

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> "ModelMetadata":
        return cls(**data)

    def to_json(self) -> str:
        return json.dumps(self.to_dict(), indent=2)

    @classmethod
    def from_json(cls, json_str: str) -> "ModelMetadata":
        return cls.from_dict(json.loads(json_str))


class ModelRegistry:
    """
    Manages model artifacts and metadata.

    Stores models in a local directory structure:
    registry/
        models/
            <version>/
                model.joblib
                model.json
                metadata.json
        index.json
    """

    def __init__(self, registry_path: str | Path = "models"):
        """
        Initialize registry.

        Args:
            registry_path: Path to registry directory (relative to cwd or absolute).
        """
        self.registry_path = Path(registry_path).resolve()
        self.models_dir = self.registry_path / "models"
        self.index_path = self.registry_path / "index.json"

        self.models_dir.mkdir(parents=True, exist_ok=True)
        self._load_index()

    def _load_index(self) -> None:
        """Load registry index."""
        if self.index_path.exists():
            try:
                self.index = json.loads(self.index_path.read_text())
            except json.JSONDecodeError:
                logger.warning("Corrupt index file, starting fresh")
                self.index = {"models": {}}
        else:
            self.index = {"models": {}}

    def _save_index(self) -> None:
        """Save registry index."""
        self.index_path.write_text(json.dumps(self.index, indent=2))

    def _compute_file_hash(self, path: Path) -> str:
        """Compute SHA-256 hash of a file."""
        sha256 = hashlib.sha256()
        with path.open("rb") as f:
            for chunk in iter(lambda: f.read(8192), b""):
                sha256.update(chunk)
        return sha256.hexdigest()

    def _get_git_info(self) -> tuple[str | None, str | None]:
        """Get current git commit and branch."""
        import subprocess
        try:
            commit = subprocess.run(
                ["git", "rev-parse", "HEAD"],
                capture_output=True, text=True, check=False
            ).stdout.strip()
            branch = subprocess.run(
                ["git", "rev-parse", "--abbrev-ref", "HEAD"],
                capture_output=True, text=True, check=False
            ).stdout.strip()
            return commit if commit else None, branch if branch else None
        except Exception:
            return None, None

    def register_model(
        self,
        model_path: Path,
        metadata: ModelMetadata,
        copy_artifact: bool = True,
    ) -> str:
        """
        Register a model in the registry.

        Args:
            model_path: Path to model artifact (joblib or JSON).
            metadata: Model metadata.
            copy_artifact: Whether to copy artifact to registry.

        Returns:
            Registered model version.
        """
        version = metadata.version
        if version in self.index["models"]:
            raise ValueError(f"Model version {version} already registered")

        # Create version directory
        version_dir = self.models_dir / version
        version_dir.mkdir(parents=True, exist_ok=True)

        # Copy artifact
        if copy_artifact:
            artifact_name = model_path.name
            dest_path = version_dir / artifact_name
            shutil.copy2(model_path, dest_path)
            metadata.artifact_path = str(dest_path.relative_to(self.registry_path))
        else:
            metadata.artifact_path = str(model_path.relative_to(self.registry_path))

        # Save metadata (update metadata_path first so JSON has correct path)
        metadata_path = version_dir / "metadata.json"
        metadata.metadata_path = str(metadata_path.relative_to(self.registry_path))
        metadata_path.write_text(metadata.to_json())

        # Compute hashes
        artifact_hash = self._compute_file_hash(model_path)
        metadata_hash = self._compute_file_hash(metadata_path)

        # Get git info
        commit, branch = self._get_git_info()
        metadata.git_commit = commit
        metadata.git_branch = branch

        # Update index
        self.index["models"][version] = {
            "version": version,
            "algorithm": metadata.algorithm,
            "created_at": metadata.created_at,
            "dataset_hash": metadata.dataset_hash,
            "model_hash": metadata.model_hash,
            "artifact_hash": artifact_hash,
            "metadata_hash": metadata_hash,
            "artifact_path": metadata.artifact_path,
            "metadata_path": metadata.metadata_path,
            "git_commit": commit,
            "git_branch": branch,
            "train_auc": metadata.train_metrics.get("auc"),
            "test_auc": metadata.test_metrics.get("auc"),
        }

        self._save_index()
        logger.info("Registered model version %s", version)

        return version

    def get_model(self, version: str) -> ModelMetadata:
        """Get model metadata by version."""
        if version not in self.index["models"]:
            raise KeyError(f"Model version {version} not found")

        model_info = self.index["models"][version]
        metadata_path = self.registry_path / model_info["metadata_path"]
        return ModelMetadata.from_json(metadata_path.read_text())

    def load_model(self, version: str) -> Any:
        """Load model artifact for a version."""
        metadata = self.get_model(version)
        artifact_path = self.registry_path / metadata.artifact_path

        if artifact_path.suffix == ".joblib":
            return joblib.load(artifact_path)
        elif artifact_path.suffix == ".json":
            return artifact_path.read_text()
        else:
            raise ValueError(f"Unsupported artifact format: {artifact_path.suffix}")

    def list_models(self) -> list[dict[str, Any]]:
        """List all registered models."""
        models = []
        for version, info in self.index["models"].items():
            models.append({
                "version": version,
                "algorithm": info.get("algorithm"),
                "created_at": info.get("created_at"),
                "train_auc": info.get("train_auc"),
                "test_auc": info.get("test_auc"),
                "git_commit": info.get("git_commit"),
            })
        return sorted(models, key=lambda x: x["created_at"], reverse=True)

    def get_latest(self) -> ModelMetadata | None:
        """Get the most recently registered model."""
        models = self.list_models()
        if not models:
            return None
        return self.get_model(models[0]["version"])

    def verify_model(self, version: str) -> dict[str, Any]:
        """Verify model integrity by checking hashes."""
        metadata = self.get_model(version)
        model_info = self.index["models"][version]

        artifact_path = self.registry_path / metadata.artifact_path
        metadata_path = self.registry_path / metadata.metadata_path

        artifact_hash = self._compute_file_hash(artifact_path)
        metadata_hash = self._compute_file_hash(metadata_path)

        return {
            "version": version,
            "artifact_hash": artifact_hash,
            "artifact_hash_match": artifact_hash == model_info.get("artifact_hash"),
            "metadata_hash": metadata_hash,
            "metadata_hash_match": metadata_hash == model_info.get("metadata_hash"),
        }

    def remove_model(self, version: str) -> None:
        """Remove a model from the registry."""
        if version not in self.index["models"]:
            raise KeyError(f"Model version {version} not found")

        model_info = self.index["models"][version]
        version_dir = self.registry_path / model_info["artifact_path"].split("/")[0]
        shutil.rmtree(version_dir, ignore_errors=True)

        del self.index["models"][version]
        self._save_index()
        logger.info("Removed model version %s", version)


def create_model_metadata(
    version: str,
    algorithm: str,
    dataset_hash: str,
    model_hash: str,
    train_metrics: dict[str, float],
    test_metrics: dict[str, float],
    config: dict[str, Any],
    artifact_path: str,
    metadata_path: str,
    author: str | None = None,
) -> ModelMetadata:
    """Create model metadata with current timestamp and git info."""
    import subprocess

    try:
        commit = subprocess.run(
            ["git", "rev-parse", "HEAD"],
            capture_output=True, text=True, check=False
        ).stdout.strip()
        branch = subprocess.run(
            ["git", "rev-parse", "--abbrev-ref", "HEAD"],
            capture_output=True, text=True, check=False
        ).stdout.strip()
    except Exception:
        commit = None
        branch = None

    return ModelMetadata(
        version=version,
        algorithm=algorithm,
        created_at=datetime.now(timezone.utc).isoformat().replace("+00:00", "Z"),
        dataset_hash=dataset_hash,
        model_hash=model_hash,
        train_metrics=train_metrics,
        test_metrics=test_metrics,
        config=config,
        artifact_path=artifact_path,
        metadata_path=metadata_path,
        git_commit=commit,
        git_branch=branch,
        author=author,
    )