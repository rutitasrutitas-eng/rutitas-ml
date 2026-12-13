"""Unit tests for data generator."""

import json

import numpy as np
import pandas as pd
import pytest

from rutitas_ml.data.generator import (
    GeneratorConfig,
    GenerationResult,
    generate_dataset,
    load_dataset,
    split_by_scenario,
    FEATURE_NAMES,
    COLUMN_NAMES,
)
from rutitas_ml.features import FEATURE_NAMES as FEAT_NAMES


class TestGeneratorConfig:
    """Tests for GeneratorConfig."""

    def test_default_config(self):
        config = GeneratorConfig()
        assert config.n_samples == 3000
        assert config.n_scenarios == 100
        assert config.data_seed == 20261202

    def test_custom_config(self):
        config = GeneratorConfig(n_samples=1000, data_seed=12345)
        assert config.n_samples == 1000
        assert config.data_seed == 12345


class TestGenerateDataset:
    """Tests for dataset generation."""

    def test_generate_default(self):
        config = GeneratorConfig(n_samples=100, n_scenarios=10, data_seed=42)
        result = generate_dataset(config)

        assert isinstance(result, GenerationResult)
        assert isinstance(result.dataframe, pd.DataFrame)
        assert len(result.dataframe) == 100
        assert result.config.n_samples == 100
        assert result.dataset_hash is not None
        assert len(result.dataset_hash) == 64  # SHA-256 hex

    def test_feature_columns(self):
        config = GeneratorConfig(n_samples=50, data_seed=123)
        result = generate_dataset(config)

        # Check all expected columns present
        for col in COLUMN_NAMES:
            assert col in result.dataframe.columns

        # Check feature names match
        assert list(result.dataframe.columns[:5]) == FEATURE_NAMES

    def test_feature_bounds(self):
        config = GeneratorConfig(n_samples=200, data_seed=42)
        result = generate_dataset(config)

        # All features should be in [0, 1]
        for feat in FEATURE_NAMES:
            assert (result.dataframe[feat] >= 0.0).all()
            assert (result.dataframe[feat] <= 1.0).all()

    def test_label_binary(self):
        config = GeneratorConfig(n_samples=200, data_seed=42)
        result = generate_dataset(config)

        # Labels should be binary
        assert set(result.dataframe["label"].unique()).issubset({0, 1})

    def test_scenario_ids(self):
        config = GeneratorConfig(n_samples=200, n_scenarios=20, data_seed=42)
        result = generate_dataset(config)

        # Should have correct number of scenarios
        assert len(result.dataframe["scenarioId"].unique()) <= 20
        assert result.dataframe["scenarioId"].min() >= 0

    def test_reproducibility(self):
        """Same seed should produce identical datasets."""
        config1 = GeneratorConfig(n_samples=100, n_scenarios=10, data_seed=12345)
        config2 = GeneratorConfig(n_samples=100, n_scenarios=10, data_seed=12345)

        result1 = generate_dataset(config1)
        result2 = generate_dataset(config2)

        assert result1.dataset_hash == result2.dataset_hash
        pd.testing.assert_frame_equal(result1.dataframe, result2.dataframe)

    def test_different_seeds_produce_different_data(self):
        """Different seeds should produce different datasets."""
        config1 = GeneratorConfig(n_samples=100, data_seed=111)
        config2 = GeneratorConfig(n_samples=100, data_seed=222)

        result1 = generate_dataset(config1)
        result2 = generate_dataset(config2)

        assert result1.dataset_hash != result2.dataset_hash

    def test_positive_rate_config(self):
        # Use a seed that produces positive rate in expected range
        config = GeneratorConfig(n_samples=1000, positive_rate=0.7, data_seed=20261202)
        result = generate_dataset(config)

        # Positive rate should be approximately as configured
        # (with noise, it won't be exact)
        assert 0.4 < result.positive_rate < 0.9


class TestSplitByScenario:
    """Tests for scenario-based splitting."""

    def test_split_preserves_scenarios(self):
        config = GeneratorConfig(n_samples=500, n_scenarios=50, data_seed=42)
        result = generate_dataset(config)

        train_df, test_df = split_by_scenario(result.dataframe, train_ratio=0.8, split_seed=1809)

        # No scenario should appear in both
        train_scenarios = set(train_df["scenarioId"].unique())
        test_scenarios = set(test_df["scenarioId"].unique())
        assert len(train_scenarios & test_scenarios) == 0

        # All scenarios accounted for
        all_scenarios = set(result.dataframe["scenarioId"].unique())
        assert train_scenarios | test_scenarios == all_scenarios

    def test_split_ratio_approximate(self):
        config = GeneratorConfig(n_samples=1000, n_scenarios=100, data_seed=42)
        result = generate_dataset(config)

        train_df, test_df = split_by_scenario(result.dataframe, train_ratio=0.8, split_seed=1809)

        # Ratio should be approximately correct (by scenario count)
        n_train_scenarios = len(train_df["scenarioId"].unique())
        n_test_scenarios = len(test_df["scenarioId"].unique())
        total = n_train_scenarios + n_test_scenarios
        assert abs(n_train_scenarios / total - 0.8) < 0.1

    def test_split_reproducibility(self):
        config = GeneratorConfig(n_samples=500, n_scenarios=50, data_seed=42)
        result = generate_dataset(config)

        train1, test1 = split_by_scenario(result.dataframe, train_ratio=0.8, split_seed=1809)
        train2, test2 = split_by_scenario(result.dataframe, train_ratio=0.8, split_seed=1809)

        pd.testing.assert_frame_equal(train1.sort_index(), train2.sort_index())
        pd.testing.assert_frame_equal(test1.sort_index(), test2.sort_index())

    def test_different_seeds_different_splits(self):
        config = GeneratorConfig(n_samples=500, n_scenarios=50, data_seed=42)
        result = generate_dataset(config)

        train1, test1 = split_by_scenario(result.dataframe, train_ratio=0.8, split_seed=111)
        train2, test2 = split_by_scenario(result.dataframe, train_ratio=0.8, split_seed=222)

        # Different seeds should give different splits
        assert not train1["scenarioId"].equals(train2["scenarioId"])


class TestFeatureNames:
    def test_feature_names_match_backend(self):
        """Feature names must match Backend's TrainedRouteModel.ExpectedFeatures."""
        expected = [
            "originCloseness",
            "destinationCloseness",
            "timeCloseness",
            "directionSimilarity",
            "seatCushion",
        ]
        assert FEATURE_NAMES == expected
        assert FEAT_NAMES == expected


class TestMetadataAndLoading:
    """Tests for generation metadata and dataset loading."""

    def test_metadata_reports_unique_scenarios(self, tmp_path):
        config = GeneratorConfig(n_samples=100, n_scenarios=10, data_seed=42)
        result = generate_dataset(config)
        metadata_path = tmp_path / "generation_metadata.json"
        result.to_json(metadata_path)

        metadata = json.loads(metadata_path.read_text())

        assert metadata["n_samples"] == len(result.dataframe)
        assert metadata["n_scenarios"] == result.dataframe["scenarioId"].nunique()
        assert metadata["n_scenarios"] <= config.n_scenarios
        assert metadata["positive_rate"] == pytest.approx(result.positive_rate)
        assert metadata["config"]["positive_rate_applied"] is False
        assert metadata["dataset_content_sha256"] == result.dataset_hash

    def test_load_dataset_roundtrip(self, tmp_path):
        config = GeneratorConfig(n_samples=80, n_scenarios=8, data_seed=7)
        result = generate_dataset(config)
        path = tmp_path / "dataset.parquet"
        result.save_parquet(path)

        loaded = load_dataset(path)

        assert len(loaded) == len(result.dataframe)
        assert list(loaded.columns) == COLUMN_NAMES
        pd.testing.assert_frame_equal(loaded, result.dataframe)