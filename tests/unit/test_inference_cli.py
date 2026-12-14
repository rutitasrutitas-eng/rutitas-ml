"""Tests for inference CLI."""

from __future__ import annotations

import json
import subprocess
import tempfile
from pathlib import Path

import pytest

from rutitas_ml.data import GeneratorConfig, generate_dataset, split_by_scenario
from rutitas_ml.inference import LogisticRegressionPredictor
from rutitas_ml.training import TrainingConfig, train_model


class TestCLI:
    """Tests for the inference CLI."""

    @pytest.fixture
    def model_path(self):
        """Train a model and save it for CLI testing."""
        config = GeneratorConfig(n_samples=200, n_scenarios=20, data_seed=42)
        result = generate_dataset(config)
        train_df, test_df = split_by_scenario(result.dataframe, train_ratio=0.8, split_seed=1809)

        train_config = TrainingConfig(n_samples=200, n_scenarios=20, epochs=50)
        train_result = train_model(train_df, test_df, train_config, dataset_content_hash=result.dataset_hash)

        with tempfile.NamedTemporaryFile(suffix=".json", delete=False) as f:
            model_path = Path(f.name)
        train_result.save_model(model_path)
        return model_path

    @pytest.fixture
    def valid_features(self):
        """Valid features for testing."""
        return {
            "originCloseness": 0.8,
            "destinationCloseness": 0.7,
            "timeCloseness": 0.6,
            "directionSimilarity": 0.5,
            "seatCushion": 0.9,
        }

    def run_cli(self, args: list[str], input_data: str | None = None) -> subprocess.CompletedProcess:
        """Run the CLI with given arguments."""
        cmd = ["python", "-m", "rutitas_ml.inference.cli"] + args
        return subprocess.run(
            cmd,
            input=input_data,
            capture_output=True,
            text=True,
            cwd=Path(__file__).parent.parent.parent,
        )

    def test_single_prediction(self, model_path, valid_features):
        """Test single prediction via CLI."""
        features_json = json.dumps(valid_features)
        result = self.run_cli(["-m", str(model_path), "-f", features_json])

        assert result.returncode == 0
        output = json.loads(result.stdout)
        assert "score" in output
        assert "probability" in output
        assert "features" in output
        assert 0 <= output["probability"] <= 1
        assert 0 <= output["score"] <= 100

    def test_single_prediction_array_output(self, model_path, valid_features):
        """Test that output is valid JSON."""
        features_json = json.dumps(valid_features)
        result = self.run_cli(["-m", str(model_path), "-f", features_json])

        # Should be valid JSON
        output = json.loads(result.stdout)
        assert isinstance(output, dict)

    def test_batch_prediction(self, model_path, valid_features):
        """Test batch prediction via CLI."""
        batch = [valid_features, valid_features]
        with tempfile.NamedTemporaryFile(mode="w", suffix=".json", delete=False) as f:
            json.dump(batch, f)
            batch_path = Path(f.name)

        try:
            result = self.run_cli(["-m", str(model_path), "-b", str(batch_path)])

            assert result.returncode == 0
            output = json.loads(result.stdout)
            assert isinstance(output, list)
            assert len(output) == 2
            assert all("score" in r and "probability" in r for r in output)
        finally:
            batch_path.unlink()

    def test_batch_output_file(self, model_path, valid_features):
        """Test batch prediction with output file."""
        batch = [valid_features]
        with tempfile.NamedTemporaryFile(mode="w", suffix=".json", delete=False) as f:
            json.dump(batch, f)
            batch_path = Path(f.name)

        with tempfile.NamedTemporaryFile(suffix=".json", delete=False) as f:
            output_path = Path(f.name)

        try:
            result = self.run_cli(["-m", str(model_path), "-b", str(batch_path), "-o", str(output_path)])

            assert result.returncode == 0
            assert output_path.exists()

            output = json.loads(output_path.read_text())
            assert isinstance(output, list)
            assert len(output) == 1
        finally:
            batch_path.unlink()
            if output_path.exists():
                output_path.unlink()

    def test_model_not_found(self):
        """Test error when model file doesn't exist."""
        result = self.run_cli([
            "-m", "nonexistent.json",
            "-f", '{"originCloseness":0.8,"destinationCloseness":0.7,'
            '"timeCloseness":0.6,"directionSimilarity":0.5,"seatCushion":0.9}'
        ])

        assert result.returncode == 2
        assert "not found" in result.stderr.lower()

    def test_invalid_model_json(self):
        """Test error with invalid JSON in model file."""
        with tempfile.NamedTemporaryFile(mode="w", suffix=".json", delete=False) as f:
            f.write("not valid json")
            model_path = Path(f.name)

        try:
            result = self.run_cli([
                "-m", str(model_path),
                "-f", '{"originCloseness":0.8,"destinationCloseness":0.7,'
                '"timeCloseness":0.6,"directionSimilarity":0.5,"seatCushion":0.9}'
            ])

            assert result.returncode == 3
            assert "invalid json" in result.stderr.lower()
        finally:
            model_path.unlink()

    def test_model_version_mismatch(self, model_path):
        """Test error when model version doesn't match."""
        # Create a model with wrong version
        with tempfile.NamedTemporaryFile(mode="w", suffix=".json", delete=False) as f:
            json.dump({
                "algorithmVersion": "wrong-version",
                "features": [
                    "originCloseness",
                    "destinationCloseness",
                    "timeCloseness",
                    "directionSimilarity",
                    "seatCushion",
                ],
                "intercept": -3.0,
                "weights": [1.0, 1.0, 1.0, 1.0, 1.0],
            }, f)
            bad_model_path = Path(f.name)

        try:
            result = self.run_cli([
                "-m", str(bad_model_path),
                "-f", '{"originCloseness":0.8,"destinationCloseness":0.7,'
                '"timeCloseness":0.6,"directionSimilarity":0.5,"seatCushion":0.9}'
            ])

            assert result.returncode == 4
            assert "version mismatch" in result.stderr.lower()
        finally:
            bad_model_path.unlink()

    def test_missing_features(self, model_path):
        """Test error with missing features."""
        incomplete = {"originCloseness": 0.8}
        result = self.run_cli(["-m", str(model_path), "-f", json.dumps(incomplete)])

        assert result.returncode == 7
        assert "missing" in result.stderr.lower()

    def test_out_of_bounds(self, model_path):
        """Test error with out of bounds feature."""
        bad_features = {
            "originCloseness": 1.5,
            "destinationCloseness": 0.7,
            "timeCloseness": 0.6,
            "directionSimilarity": 0.5,
            "seatCushion": 0.9,
        }
        result = self.run_cli(["-m", str(model_path), "-f", json.dumps(bad_features)])

        assert result.returncode == 7
        assert "out of bounds" in result.stderr.lower() or "[0, 1]" in result.stderr

    def test_nan_feature(self, model_path):
        """Test error with NaN feature."""
        bad_features = {
            "originCloseness": float("nan"),
            "destinationCloseness": 0.7,
            "timeCloseness": 0.6,
            "directionSimilarity": 0.5,
            "seatCushion": 0.9,
        }
        result = self.run_cli(["-m", str(model_path), "-f", json.dumps(bad_features)])

        assert result.returncode == 7
        assert "finite" in result.stderr.lower() or "nan" in result.stderr.lower()

    def test_invalid_json_features(self, model_path):
        """Test error with invalid JSON for features."""
        result = self.run_cli(["-m", str(model_path), "-f", "not valid json"])

        assert result.returncode == 6
        assert "invalid json" in result.stderr.lower()

    def test_batch_file_not_found(self, model_path):
        """Test error when batch file doesn't exist."""
        result = self.run_cli(["-m", str(model_path), "-b", "nonexistent.json"])

        assert result.returncode == 2
        assert "not found" in result.stderr.lower()

    def test_batch_invalid_json(self, model_path):
        """Test error with invalid JSON in batch file."""
        with tempfile.NamedTemporaryFile(mode="w", suffix=".json", delete=False) as f:
            f.write("not valid json")
            batch_path = Path(f.name)

        try:
            result = self.run_cli(["-m", str(model_path), "-b", str(batch_path)])
            assert result.returncode == 6
        finally:
            batch_path.unlink()

    def test_batch_not_array(self, model_path):
        """Test error when batch file doesn't contain array."""
        with tempfile.NamedTemporaryFile(mode="w", suffix=".json", delete=False) as f:
            json.dump({"not": "array"}, f)
            batch_path = Path(f.name)

        try:
            result = self.run_cli(["-m", str(model_path), "-b", str(batch_path)])
            assert result.returncode == 6
            assert "array" in result.stderr.lower()
        finally:
            batch_path.unlink()

    def test_batch_item_not_object(self, model_path):
        """Test error when batch item is not an object."""
        with tempfile.NamedTemporaryFile(mode="w", suffix=".json", delete=False) as f:
            json.dump(["not an object"], f)
            batch_path = Path(f.name)

        try:
            result = self.run_cli(["-m", str(model_path), "-b", str(batch_path)])
            assert result.returncode == 6
            assert "object" in result.stderr.lower()
        finally:
            batch_path.unlink()

    def test_no_input_provided(self, model_path):
        """Test error when neither features nor batch provided."""
        result = self.run_cli(["-m", str(model_path)])

        assert result.returncode == 8
        assert "required" in result.stderr.lower()

    def test_both_features_and_batch(self, model_path, valid_features):
        """Test error when both features and batch provided."""
        with tempfile.NamedTemporaryFile(mode="w", suffix=".json", delete=False) as f:
            json.dump([valid_features], f)
            batch_path = Path(f.name)

        try:
            features_json = json.dumps(valid_features)
            result = self.run_cli(["-m", str(model_path), "-f", features_json, "-b", str(batch_path)])

            assert result.returncode == 8
            assert "both" in result.stderr.lower()
        finally:
            batch_path.unlink()

    def test_validate_only_single(self, model_path, valid_features):
        """Test --validate-only with single features."""
        features_json = json.dumps(valid_features)
        result = self.run_cli(["-m", str(model_path), "-f", features_json, "--validate-only"])

        assert result.returncode == 0
        assert "validation passed" in result.stderr.lower()

    def test_validate_only_batch(self, model_path, valid_features):
        """Test --validate-only with batch file."""
        with tempfile.NamedTemporaryFile(mode="w", suffix=".json", delete=False) as f:
            json.dump([valid_features], f)
            batch_path = Path(f.name)

        try:
            result = self.run_cli(["-m", str(model_path), "-b", str(batch_path), "--validate-only"])
            assert result.returncode == 0
            assert "validation passed" in result.stderr.lower()
        finally:
            batch_path.unlink()

    def test_validate_only_missing_features(self, model_path):
        """Test --validate-only with missing features."""
        incomplete = {"originCloseness": 0.8}
        result = self.run_cli(["-m", str(model_path), "-f", json.dumps(incomplete), "--validate-only"])

        assert result.returncode == 7

    def test_output_file(self, model_path, valid_features):
        """Test output to file."""
        features_json = json.dumps(valid_features)
        with tempfile.NamedTemporaryFile(suffix=".json", delete=False) as f:
            output_path = Path(f.name)

        try:
            result = self.run_cli(["-m", str(model_path), "-f", features_json, "-o", str(output_path)])
            assert result.returncode == 0
            assert output_path.exists()

            output = json.loads(output_path.read_text())
            assert "score" in output
        finally:
            if output_path.exists():
                output_path.unlink()

    def test_batch_empty_array(self, model_path):
        """Test error with empty batch array."""
        with tempfile.NamedTemporaryFile(mode="w", suffix=".json", delete=False) as f:
            json.dump([], f)
            batch_path = Path(f.name)

        try:
            result = self.run_cli(["-m", str(model_path), "-b", str(batch_path)])
            assert result.returncode == 8
            assert "empty" in result.stderr.lower()
        finally:
            batch_path.unlink()

    def test_help_message(self):
        """Test that help message works."""
        result = self.run_cli(["--help"])
        assert result.returncode == 0
        assert "rutitas-ml-inference" in result.stdout

    def test_version_flag(self):
        """Test --version flag."""
        result = self.run_cli(["--version"])
        assert result.returncode == 0
        assert "0.1.0" in result.stdout


class TestCLIEquivalence:
    """Test that CLI produces same results as direct API."""

    def test_cli_matches_direct_api(self):
        """CLI output should match direct API call."""
        # Train a model
        config = GeneratorConfig(n_samples=200, n_scenarios=20, data_seed=42)
        result = generate_dataset(config)
        train_df, test_df = split_by_scenario(result.dataframe, train_ratio=0.8, split_seed=1809)

        train_config = TrainingConfig(n_samples=200, n_scenarios=20, epochs=50)
        train_result = train_model(train_df, test_df, train_config, dataset_content_hash=result.dataset_hash)

        with tempfile.NamedTemporaryFile(suffix=".json", delete=False) as f:
            model_path = Path(f.name)
        train_result.save_model(model_path)

        # Direct API
        predictor = LogisticRegressionPredictor.from_json(model_path)
        features = {
            "originCloseness": 0.8,
            "destinationCloseness": 0.7,
            "timeCloseness": 0.6,
            "directionSimilarity": 0.5,
            "seatCushion": 0.9,
        }
        direct_result = predictor.predict(features).to_dict()

        # CLI
        features_json = json.dumps(features)
        cli_proc = subprocess.run(
            ["python", "-m", "rutitas_ml.inference.cli", "-m", str(model_path), "-f", features_json],
            capture_output=True,
            text=True,
            cwd=Path(__file__).parent.parent.parent,
        )
        assert cli_proc.returncode == 0
        cli_result = json.loads(cli_proc.stdout)

        # Compare
        assert cli_result["score"] == direct_result["score"]
        assert cli_result["probability"] == direct_result["probability"]
        assert cli_result["features"] == direct_result["features"]

        model_path.unlink()
