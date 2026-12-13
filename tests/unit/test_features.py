"""Unit tests for feature engineering."""

import numpy as np
import pandas as pd
import pytest

from rutitas_ml.features import (
    FEATURE_CONTRACT,
    FEATURE_NAMES,
    FEATURE_SPECS,
    FeatureSpec,
    FeatureValidator,
    get_feature_contract,
    validate_features,
)


class TestFeatureContract:
    """Tests for feature contract definitions."""

    def test_feature_names_match_backend(self):
        """Feature names must match Backend's expected features."""
        expected = [
            "originCloseness",
            "destinationCloseness",
            "timeCloseness",
            "directionSimilarity",
            "seatCushion",
        ]
        assert FEATURE_NAMES == expected

    def test_contract_has_all_features(self):
        """Contract should have all 5 features."""
        assert len(FEATURE_CONTRACT) == 5
        for name in FEATURE_NAMES:
            assert name in FEATURE_CONTRACT

    def test_contract_structure(self):
        """Each feature spec should have required fields."""
        for name, spec in FEATURE_CONTRACT.items():
            assert "type" in spec
            assert "min" in spec
            assert "max" in spec
            assert "unit" in spec
            assert spec["min"] == 0.0
            assert spec["max"] == 1.0

    def test_get_feature_contract(self):
        """get_feature_contract should return serializable dict."""
        contract = get_feature_contract()
        assert isinstance(contract, dict)
        assert len(contract) == 5


class TestFeatureSpec:
    """Tests for FeatureSpec dataclass."""

    def test_validate_single_value(self):
        spec = FEATURE_SPECS["originCloseness"]
        assert spec.validate(0.5) is True
        assert spec.validate(0.0) is True
        assert spec.validate(1.0) is True
        assert spec.validate(-0.1) is False
        assert spec.validate(1.1) is False

    def test_validate_array(self):
        spec = FEATURE_SPECS["originCloseness"]
        valid_arr = np.array([0.1, 0.5, 0.9])
        invalid_arr = np.array([0.1, 1.5, 0.9])  # 1.5 > 1.0
        nan_arr = np.array([0.1, np.nan, 0.9])

        valid, errors = spec.validate_array(valid_arr)
        assert valid is True
        assert len(errors) == 0

        valid, errors = spec.validate_array(invalid_arr)
        assert valid is False
        assert len(errors) > 0

        valid, errors = spec.validate_array(nan_arr)
        assert valid is False
        assert len(errors) > 0


class TestFeatureValidator:
    """Tests for FeatureValidator class."""

    def test_valid_matrix(self):
        validator = FeatureValidator()
        X = np.random.rand(100, 5)
        valid, errors = validator.validate_matrix(X)
        assert valid is True
        assert len(errors) == 0

    def test_wrong_dimensions(self):
        validator = FeatureValidator()
        X = np.random.rand(100, 3)  # Only 3 features
        valid, errors = validator.validate_matrix(X)
        assert valid is False
        assert any("features" in e for e in errors)

    def test_wrong_ndim(self):
        validator = FeatureValidator()
        X = np.random.rand(100)  # 1D
        valid, errors = validator.validate_matrix(X)
        assert valid is False

    def test_nan_values(self):
        validator = FeatureValidator()
        X = np.random.rand(10, 5)
        X[0, 0] = np.nan
        valid, errors = validator.validate_matrix(X)
        assert valid is False
        assert any("non-finite" in e for e in errors)

    def test_out_of_bounds(self):
        validator = FeatureValidator()
        X = np.random.rand(10, 5)
        X[0, 0] = 1.5  # > 1.0
        valid, errors = validator.validate_matrix(X)
        assert valid is False
        assert any("outside" in e for e in errors)

    def test_validate_dataframe(self):
        validator = FeatureValidator()
        df = pd.DataFrame(
            np.random.rand(10, 5),
            columns=list(FEATURE_CONTRACT.keys())
        )
        valid, errors = validator.validate_dataframe(df)
        assert valid is True

    def test_dataframe_missing_columns(self):
        validator = FeatureValidator()
        df = pd.DataFrame(
            np.random.rand(10, 4),
            columns=list(FEATURE_CONTRACT.keys())[:4]
        )
        valid, errors = validator.validate_dataframe(df)
        assert valid is False
        assert any("Missing columns" in e for e in errors)

    def test_dataframe_extra_columns_allowed(self):
        """Extra columns (like scenarioId, label) should be allowed."""
        validator = FeatureValidator()
        df = pd.DataFrame(
            np.random.rand(10, 7),
            columns=list(FEATURE_CONTRACT.keys()) + ["scenarioId", "label"]
        )
        valid, errors = validator.validate_dataframe(df)
        assert valid is True