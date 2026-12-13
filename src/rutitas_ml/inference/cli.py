"""Command-line interface for Rutitas ML inference.

Allows loading a model.json and running predictions without training dependencies.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path
from typing import Any

import click

from rutitas_ml.inference import (
    LogisticRegressionPredictor,
    PredictionResult,
    validate_input_features,
    MODEL_VERSION,
    EXPECTED_FEATURES,
)


class CLIError(Exception):
    """CLI-specific error with exit code."""

    def __init__(self, message: str, exit_code: int = 1):
        super().__init__(message)
        self.exit_code = exit_code


def load_predictor(model_path: str | Path) -> LogisticRegressionPredictor:
    """Load predictor from model.json, with clear error messages."""
    path = Path(model_path)
    if not path.exists():
        raise CLIError(f"Model file not found: {path}", exit_code=2)

    try:
        predictor = LogisticRegressionPredictor.from_json(path)
    except json.JSONDecodeError as e:
        raise CLIError(f"Invalid JSON in model file: {e}", exit_code=3)
    except ValueError as e:
        raise CLIError(f"Model validation failed: {e}", exit_code=4)
    except Exception as e:
        raise CLIError(f"Failed to load model: {e}", exit_code=5)

    return predictor


def parse_features_input(input_data: str) -> dict[str, float]:
    """Parse features from JSON string."""
    try:
        features = json.loads(input_data)
    except json.JSONDecodeError as e:
        raise CLIError(f"Invalid JSON for features: {e}", exit_code=6)

    if not isinstance(features, dict):
        raise CLIError("Features must be a JSON object", exit_code=6)

    return features


def parse_batch_file(batch_path: str | Path) -> list[dict[str, float]]:
    """Parse batch features from JSON file."""
    path = Path(batch_path)
    if not path.exists():
        raise CLIError(f"Batch file not found: {path}", exit_code=2)

    try:
        with path.open("r", encoding="utf-8") as f:
            batch = json.load(f)
    except json.JSONDecodeError as e:
        raise CLIError(f"Invalid JSON in batch file: {e}", exit_code=6)

    if not isinstance(batch, list):
        raise CLIError("Batch file must contain a JSON array", exit_code=6)

    for i, item in enumerate(batch):
        if not isinstance(item, dict):
            raise CLIError(f"Batch item {i} must be a JSON object", exit_code=6)

    return batch


def run_prediction(predictor: LogisticRegressionPredictor, features: dict[str, float]) -> dict[str, Any]:
    """Run single prediction and return result as dict."""
    # Validate first
    valid, errors = validate_input_features(features)
    if not valid:
        raise CLIError("Input validation failed: " + "; ".join(errors), exit_code=7)

    result = predictor.predict(features)
    return result.to_dict()


def run_batch_prediction(predictor: LogisticRegressionPredictor, batch: list[dict[str, float]]) -> list[dict[str, Any]]:
    """Run batch prediction and return results as list of dicts."""
    results = []
    for i, features in enumerate(batch):
        try:
            result = run_prediction(predictor, features)
            results.append(result)
        except CLIError as e:
            raise CLIError(f"Batch item {i}: {e}", exit_code=e.exit_code)
    return results


def output_result(result: dict[str, Any] | list[dict[str, Any]], output_path: str | Path | None) -> None:
    """Write result to file or stdout."""
    json_output = json.dumps(result, indent=2, ensure_ascii=False)

    if output_path:
        Path(output_path).write_text(json_output, encoding="utf-8")
        click.echo(f"Results written to {output_path}", err=True)
    else:
        click.echo(json_output)


@click.command()
@click.option(
    "--model",
    "-m",
    required=True,
    type=click.Path(exists=False, dir_okay=False, path_type=Path),
    help="Path to model.json file",
)
@click.option(
    "--features",
    "-f",
    type=str,
    help="Features as JSON string (for single prediction)",
)
@click.option(
    "--batch",
    "-b",
    type=click.Path(exists=False, dir_okay=False, path_type=Path),
    help="Path to JSON file with array of feature objects (for batch prediction)",
)
@click.option(
    "--output",
    "-o",
    type=click.Path(dir_okay=False, path_type=Path),
    help="Output file path (default: stdout)",
)
@click.option(
    "--validate-only",
    is_flag=True,
    help="Only validate input features without running prediction",
)
@click.version_option(version="0.1.0", prog_name="rutitas-ml-inference")
def main(
    model: Path,
    features: str | None,
    batch: Path | None,
    output: Path | None,
    validate_only: bool,
) -> None:
    """Rutitas ML Inference CLI.

    Run predictions using a trained model.json file.

    Examples:

    \b
    # Single prediction
    rutitas-ml-inference -m model.json -f '{"originCloseness":0.8,"destinationCloseness":0.7,"timeCloseness":0.6,"directionSimilarity":0.5,"seatCushion":0.9}'

    \b
    # Batch prediction from file
    rutitas-ml-inference -m model.json -b batch.json -o results.json

    \b
    # Validate features only
    rutitas-ml-inference -m model.json -f '{"originCloseness":0.8}' --validate-only
    """
    try:
        # Load predictor
        predictor = load_predictor(model)

        if validate_only:
            # Just validate, no prediction
            if not features and not batch:
                raise CLIError("Either --features or --batch required for validation", exit_code=8)

            if features:
                feature_dict = parse_features_input(features)
                from rutitas_ml.inference import validate_input_features
                valid, errors = validate_input_features(feature_dict)
                if not valid:
                    raise CLIError("Validation failed: " + "; ".join(errors), exit_code=7)
            elif batch:
                batch_data = parse_batch_file(batch)
                from rutitas_ml.inference import validate_input_features
                for i, item in enumerate(batch_data):
                    valid, errors = validate_input_features(item)
                    if not valid:
                        raise CLIError(f"Batch item {i} invalid: {'; '.join(errors)}", exit_code=7)

            click.echo("Validation passed", err=True)
            return

        # Single prediction
        if features:
            if batch:
                raise CLIError("Cannot use both --features and --batch", exit_code=8)

            feature_dict = parse_features_input(features)
            result = run_prediction(predictor, feature_dict)
            output_result(result, output)
            return

        # Batch prediction
        if batch:
            batch_data = parse_batch_file(batch)
            if not batch_data:
                raise CLIError("Batch file contains empty array", exit_code=8)

            results = run_batch_prediction(predictor, batch_data)
            output_result(results, output)
            return

        # No input provided
        raise CLIError("Either --features or --batch required", exit_code=8)

    except CLIError as e:
        click.echo(f"Error: {e}", err=True)
        sys.exit(e.exit_code)
    except Exception as e:
        click.echo(f"Unexpected error: {e}", err=True)
        sys.exit(99)


if __name__ == "__main__":
    main()