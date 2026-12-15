"""
Synthetic data generator for Rutitas route recommendation.

Generates reproducible datasets with labels following the same rules
as the Backend's heuristic. No real user data is used.
"""

from __future__ import annotations

import hashlib
import json
from dataclasses import dataclass
from pathlib import Path

import numpy as np
import pandas as pd

from rutitas_ml.common.logging import get_logger

logger = get_logger(__name__)

# Feature names must match the Backend's TrainedRouteModel.ExpectedFeatures
FEATURE_NAMES = [
    "originCloseness",
    "destinationCloseness",
    "timeCloseness",
    "directionSimilarity",
    "seatCushion",
]

# Column names for the generated DataFrame
COLUMN_NAMES = FEATURE_NAMES + ["scenarioId", "label"]


@dataclass(frozen=True)
class GeneratorConfig:
    """Configuration for synthetic data generation."""

    n_samples: int = 3000
    n_scenarios: int = 100
    data_seed: int = 20261202
    positive_rate: float = 0.55
    # Heuristic weights (matching Backend's RecommendationOptions defaults)
    origin_weight: float = 1.0
    destination_weight: float = 1.0
    time_weight: float = 1.0
    route_weight: float = 1.0
    seats_weight: float = 1.0
    # Feature bounds
    max_pickup_km: float = 5.0
    max_dropoff_km: float = 5.0
    max_departure_diff_min: float = 60.0
    # Label generation
    label_noise: float = 0.15  # Probability of flipping heuristic label
    # Output
    output_path: str | None = None


@dataclass
class GenerationResult:
    """Result of data generation."""

    dataframe: pd.DataFrame
    config: GeneratorConfig
    dataset_hash: str
    scenario_ids: np.ndarray
    positive_rate: float

    def to_json(self, path: str | Path) -> None:
        """Save result metadata to JSON (not the full dataframe)."""
        path = Path(path)
        metadata = {
            "config": {
                "n_samples": self.config.n_samples,
                "n_scenarios": self.config.n_scenarios,
                "data_seed": self.config.data_seed,
                "positive_rate": self.config.positive_rate,
                "positive_rate_applied": False,
                "positive_rate_note": (
                    "Not used by the current label rule; labels follow "
                    "label_noise applied to the equal-weight heuristic score."
                ),
                "origin_weight": self.config.origin_weight,
                "destination_weight": self.config.destination_weight,
                "time_weight": self.config.time_weight,
                "route_weight": self.config.route_weight,
                "seats_weight": self.config.seats_weight,
                "max_pickup_km": self.config.max_pickup_km,
                "max_dropoff_km": self.config.max_dropoff_km,
                "max_departure_diff_min": self.config.max_departure_diff_min,
                "label_noise": self.config.label_noise,
            },
            "dataset_hash": self.dataset_hash,
            "dataset_content_sha256": self.dataset_hash,
            "n_samples": len(self.dataframe),
            "n_scenarios": int(len(np.unique(self.scenario_ids))),
            "positive_rate": self.positive_rate,
            "feature_names": FEATURE_NAMES,
            "hash_semantics": {
                "dataset_hash": "SHA-256 of the canonical CSV content of the generated dataset",
                "dataset_content_sha256": "Alias of dataset_hash; identifies content, not a file",
            },
        }
        path.write_text(json.dumps(metadata, indent=2))
        logger.info("Saved generation metadata to %s", path)

    def save_parquet(self, path: str | Path) -> None:
        """Save full dataframe as parquet."""
        path = Path(path)
        self.dataframe.to_parquet(path, index=False)
        logger.info("Saved dataset to %s (%d rows)", path, len(self.dataframe))


def _heuristic_score(
    origin_closeness: np.ndarray,
    destination_closeness: np.ndarray,
    time_closeness: np.ndarray,
    direction_similarity: np.ndarray,
    seat_cushion: np.ndarray,
    weights: tuple[float, float, float, float, float],
) -> np.ndarray:
    """
    Compute the Backend's heuristic score.

    Matches RouteRecommendationService scoring:
    100 * (w1*origin + w2*dest + w3*time + w4*route + w5*seats)
    """
    w1, w2, w3, w4, w5 = weights
    return 100 * (
        w1 * origin_closeness
        + w2 * destination_closeness
        + w3 * time_closeness
        + w4 * direction_similarity
        + w5 * seat_cushion
    )


def _generate_features(
    rng: np.random.Generator,
    n_samples: int,
    n_scenarios: int,
    config: GeneratorConfig,
) -> tuple[np.ndarray, np.ndarray]:
    """
    Generate synthetic feature vectors.

    Returns:
        - features: (n_samples, 5) array
        - scenario_ids: (n_samples,) array
    """
    # Assign each sample to a scenario
    scenario_ids = rng.integers(0, n_scenarios, size=n_samples)

    # Generate features in [0, 1] range
    # Using slightly different distributions per feature to create variety
    origin_closeness = rng.beta(2, 2, size=n_samples)
    destination_closeness = rng.beta(2, 3, size=n_samples)
    time_closeness = rng.beta(3, 2, size=n_samples)
    direction_similarity = rng.beta(2, 5, size=n_samples)  # Skewed towards lower
    seat_cushion = rng.beta(3, 3, size=n_samples)

    features = np.column_stack([
        origin_closeness,
        destination_closeness,
        time_closeness,
        direction_similarity,
        seat_cushion,
    ])

    return features, scenario_ids


def _generate_labels(
    features: np.ndarray,
    scenario_ids: np.ndarray,
    rng: np.random.Generator,
    config: GeneratorConfig,
) -> np.ndarray:
    """
    Generate binary labels using the heuristic with noise.

    The heuristic computes a score, and labels are generated by comparing
    against a threshold with some noise to create realistic labels.
    """
    weights = (
        config.origin_weight,
        config.destination_weight,
        config.time_weight,
        config.route_weight,
        config.seats_weight,
    )

    scores = _heuristic_score(
        features[:, 0],  # originCloseness
        features[:, 1],  # destinationCloseness
        features[:, 2],  # timeCloseness
        features[:, 3],  # directionSimilarity
        features[:, 4],  # seatCushion
        weights,
    )

    # Normalize scores to [0, 1] for probability interpretation
    # Heuristic scores are in range [0, 100 * sum(weights)]
    max_score = 100 * sum(weights)
    probs = scores / max_score

    # Apply label noise: flip some labels
    # This creates a more realistic dataset where heuristic isn't perfect
    label_probs = probs * (1 - config.label_noise) + (1 - probs) * config.label_noise

    # Generate binary labels
    labels = rng.random(len(label_probs)) < label_probs

    return labels.astype(int)


def _compute_dataset_hash(df: pd.DataFrame) -> str:
    """Compute SHA-256 hash of the dataset for reproducibility."""
    # Hash the feature columns + label + scenarioId
    content = df[COLUMN_NAMES].to_csv(index=False).encode("utf-8")
    return hashlib.sha256(content).hexdigest()


def generate_dataset(config: GeneratorConfig | None = None) -> GenerationResult:
    """
    Generate a synthetic dataset for training and evaluation.

    Args:
        config: Generator configuration. Uses defaults if not provided.

    Returns:
        GenerationResult with dataframe, metadata, and dataset hash.
    """
    if config is None:
        config = GeneratorConfig()

    rng = np.random.default_rng(config.data_seed)

    logger.info(
        "Generating dataset: n_samples=%d, n_scenarios=%d, seed=%d",
        config.n_samples,
        config.n_scenarios,
        config.data_seed,
    )

    # Generate features and scenario IDs
    features, scenario_ids = _generate_features(
        rng, config.n_samples, config.n_scenarios, config
    )

    # Generate labels
    labels = _generate_labels(features, scenario_ids, rng, config)

    # Create DataFrame
    df = pd.DataFrame(
        np.column_stack([features, scenario_ids, labels]),
        columns=COLUMN_NAMES,
    )

    # Ensure correct dtypes
    df[FEATURE_NAMES] = df[FEATURE_NAMES].astype(float)
    df["scenarioId"] = df["scenarioId"].astype(int)
    df["label"] = df["label"].astype(int)

    # Compute dataset hash
    dataset_hash = _compute_dataset_hash(df)

    # Calculate actual positive rate
    actual_positive_rate = df["label"].mean()

    logger.info(
        "Generated dataset: %d samples, %d scenarios, positive_rate=%.4f, hash=%s",
        len(df),
        len(np.unique(scenario_ids)),
        actual_positive_rate,
        dataset_hash[:16] + "...",
    )

    result = GenerationResult(
        dataframe=df,
        config=config,
        dataset_hash=dataset_hash,
        scenario_ids=scenario_ids,
        positive_rate=actual_positive_rate,
    )

    # Save if output path specified
    if config.output_path:
        output_path = Path(config.output_path)
        output_path.parent.mkdir(parents=True, exist_ok=True)
        result.save_parquet(output_path)
        result.to_json(output_path.with_suffix(".json"))

    return result


def load_dataset(path: str | Path) -> pd.DataFrame:
    """Load dataset from parquet file."""
    path = Path(path)
    if not path.exists():
        raise FileNotFoundError(f"Dataset not found: {path}")
    df = pd.read_parquet(path)
    logger.info("Loaded dataset from %s: %d rows", path, len(df))
    return df


def split_by_scenario(
    df: pd.DataFrame,
    train_ratio: float = 0.8,
    split_seed: int = 1809,
) -> tuple[pd.DataFrame, pd.DataFrame]:
    """
    Split dataset by scenario ID to avoid leakage.

    Ensures all samples from a scenario go entirely to train or test.
    """
    unique_scenarios = df["scenarioId"].unique()
    n_scenarios = len(unique_scenarios)
    n_train = int(n_scenarios * train_ratio)

    shuffled = np.random.default_rng(split_seed).permutation(unique_scenarios)
    train_scenarios = set(shuffled[:n_train])
    test_scenarios = set(shuffled[n_train:])

    train_df = df[df["scenarioId"].isin(train_scenarios)].copy()
    test_df = df[df["scenarioId"].isin(test_scenarios)].copy()

    logger.info(
        "Split by scenario: train=%d scenarios (%d samples), test=%d scenarios (%d samples)",
        len(train_scenarios),
        len(train_df),
        len(test_scenarios),
        len(test_df),
    )

    return train_df, test_df


def _get_feature_matrix(df: pd.DataFrame) -> np.ndarray:
    """Extract feature matrix from dataframe."""
    return df[FEATURE_NAMES].values  # type: ignore[no-any-return]


def _get_labels(df: pd.DataFrame) -> np.ndarray:
    """Extract labels from dataframe."""
    return df["label"].values  # type: ignore[no-any-return]


def _get_scenario_ids(df: pd.DataFrame) -> np.ndarray:
    """Extract scenario IDs from dataframe."""
    return df["scenarioId"].values  # type: ignore[no-any-return]
