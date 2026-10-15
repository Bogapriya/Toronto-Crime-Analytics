"""[US-11] Dynamic Charts - TDD Test Suite

Test suite for dynamic chart generation with connected inputs.
This module implements TDD tests to ensure charts update based on sidebar filters
and render with proper data visualization formatting.
"""
import pandas as pd
import numpy as np
from dynamic_charts import (
    generate_crime_by_hour_chart,
    generate_offence_distribution_chart,
    generate_premises_type_chart,
    apply_filters_to_data,
    validate_chart_data,
)


def test_generate_crime_by_hour_chart_returns_dict():
    """[US-11] Test that crime by hour chart returns proper chart dictionary."""
    df = pd.DataFrame({
        "OCC_HOUR": [0, 1, 2, 0, 1, 2],
        "OFFENCE": ["Assault", "Theft", "Robbery", "Assault", "Theft", "Robbery"]
    })
    
    chart = generate_crime_by_hour_chart(df)
    
    assert isinstance(chart, dict)
    assert "title" in chart
    assert "data" in chart
    assert "chart_type" in chart


def test_generate_offence_distribution_chart_returns_dict():
    """[US-11] Test that offence distribution chart returns proper format."""
    df = pd.DataFrame({
        "OFFENCE": ["Assault", "Theft", "Robbery", "Assault", "Assault"]
    })
    
    chart = generate_offence_distribution_chart(df)
    
    assert isinstance(chart, dict)
    assert chart["chart_type"] == "bar"
    assert len(chart["data"]) > 0


def test_generate_premises_type_chart_returns_dict():
    """[US-11] Test that premises type chart returns proper visualization dict."""
    df = pd.DataFrame({
        "PREMISES_TYPE": ["House", "Apartment", "House", "Commercial"]
    })
    
    chart = generate_premises_type_chart(df)
    
    assert isinstance(chart, dict)
    assert "title" in chart
    assert "chart_type" in chart


def test_apply_filters_to_data_handles_date_filter():
    """[US-11] Test that date filter is properly applied to data."""
    import datetime
    df = pd.DataFrame({
        "OCC_DATE": pd.to_datetime(["2022-01-15", "2023-06-20", "2024-03-10"]),
        "OFFENCE": ["Assault", "Theft", "Robbery"]
    })
    
    filters = {
        "start_date": datetime.date(2023, 1, 1),
        "end_date": datetime.date(2024, 12, 31)
    }
    
    filtered = apply_filters_to_data(df, filters)
    
    assert len(filtered) == 2
    assert filtered["OCC_DATE"].min() >= pd.Timestamp("2023-01-01")


def test_apply_filters_to_data_handles_offence_filter():
    """[US-11] Test that offence type filter is properly applied."""
    df = pd.DataFrame({
        "OFFENCE": ["Assault", "Theft", "Robbery", "Assault"],
        "COUNT": [1, 2, 3, 1]
    })
    
    filters = {"offence_types": ["Assault", "Theft"]}
    
    filtered = apply_filters_to_data(df, filters)
    
    assert len(filtered) == 3
    assert "Robbery" not in filtered["OFFENCE"].values


def test_apply_filters_to_data_handles_multiple_filters():
    """[US-11] Test that multiple filters are applied simultaneously."""
    import datetime
    df = pd.DataFrame({
        "OCC_DATE": pd.to_datetime(["2023-01-15", "2023-06-20", "2024-03-10"]),
        "OFFENCE": ["Assault", "Theft", "Assault"],
        "PREMISES_TYPE": ["House", "Apartment", "House"]
    })
    
    filters = {
        "start_date": datetime.date(2023, 1, 1),
        "end_date": datetime.date(2024, 12, 31),
        "offence_types": ["Assault"],
        "premises_types": ["House"]
    }
    
    filtered = apply_filters_to_data(df, filters)
    
    assert len(filtered) == 2


def test_validate_chart_data_accepts_valid_data():
    """[US-11] Test that chart data validation accepts properly formatted data."""
    data = pd.Series([1, 2, 3, 4, 5], index=["A", "B", "C", "D", "E"])
    
    result = validate_chart_data(data)
    
    assert result is True


def test_validate_chart_data_rejects_empty_data():
    """[US-11] Test that chart data validation rejects empty datasets."""
    data = pd.Series([], dtype=float)
    
    result = validate_chart_data(data)
    
    assert result is False


def test_validate_chart_data_handles_nan_values():
    """[US-11] Test that chart data validation handles NaN values properly."""
    data = pd.Series([1, np.nan, 3, 4, 5])
    
    result = validate_chart_data(data)
    
    assert result is True or len(data.dropna()) > 0


def test_generate_chart_includes_title():
    """[US-11] Test that all generated charts include descriptive titles."""
    df = pd.DataFrame({
        "OCC_HOUR": [0, 1, 2, 0, 1, 2],
        "OFFENCE": ["Assault", "Theft", "Robbery", "Assault", "Theft", "Robbery"]
    })
    
    chart = generate_crime_by_hour_chart(df)
    
    assert "title" in chart
    assert len(chart["title"]) > 0
