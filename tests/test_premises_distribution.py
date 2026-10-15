"""[US-9] Premises Type Breakdown - TDD Test Suite

Test suite for calculating crime volume distributed by property types.
This module implements TDD tests to ensure accurate crime counting by
premises/property type (e.g., House, Apartment, Commercial, etc.).
"""
import pandas as pd
from premises_distribution import premises_type_distribution


def test_premises_type_distribution_counts_correctly():
    """[US-9] Test that premises type distribution accurately counts crime incidents by property type."""
    df = pd.DataFrame({
        "PREMISES_TYPE": ["House", "Apartment", "House", "Commercial", "Apartment", "House"]
    })

    result = premises_type_distribution(df)

    assert result.loc["House"] == 3
    assert result.loc["Apartment"] == 2
    assert result.loc["Commercial"] == 1


def test_premises_type_distribution_handles_missing_column():
    """[US-9] Test error handling when PREMISES_TYPE column is missing from dataset."""
    df = pd.DataFrame({
        "OFFENCE": ["Assault", "Robbery"]
    })

    try:
        premises_type_distribution(df)
        assert False, "Should have raised KeyError"
    except KeyError as e:
        assert "PREMISES_TYPE" in str(e)


def test_premises_type_distribution_handles_null_values():
    """[US-9] Test that null/NA values in premises type are properly filtered out."""
    df = pd.DataFrame({
        "PREMISES_TYPE": ["House", None, "Apartment", "House", pd.NA, "Commercial"]
    })

    result = premises_type_distribution(df)

    assert len(result) == 3  # Only non-null values
    assert result.loc["House"] == 2
    assert result.loc["Apartment"] == 1
    assert result.loc["Commercial"] == 1


def test_premises_type_distribution_empty_dataframe():
    """[US-9] Test graceful handling of empty dataframes."""
    df = pd.DataFrame({
        "PREMISES_TYPE": []
    })

    result = premises_type_distribution(df)

    assert len(result) == 0
    assert isinstance(result, pd.Series)


def test_premises_type_distribution_custom_column():
    """[US-9] Test flexible column naming for premises type breakdown analysis."""
    df = pd.DataFrame({
        "PROPERTY_TYPE": ["Retail", "Industrial", "Retail"]
    })

    result = premises_type_distribution(df, column="PROPERTY_TYPE")

    assert result.loc["Retail"] == 2
    assert result.loc["Industrial"] == 1


def test_premises_type_distribution_return_type():
    """[US-9] Test that crime volume distribution returns proper pandas Series format."""
    df = pd.DataFrame({
        "PREMISES_TYPE": ["House", "Apartment", "House"]
    })

    result = premises_type_distribution(df)

    assert isinstance(result, pd.Series)
    assert result.index.name == "PREMISES_TYPE"
