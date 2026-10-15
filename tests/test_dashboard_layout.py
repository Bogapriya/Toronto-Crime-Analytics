"""[US-10] Dashboard Layout - TDD Test Suite

Test suite for the main Streamlit sidebar configuration.
This module implements TDD tests to ensure proper dashboard structure,
sidebar organization, and user input controls.
"""
import pandas as pd
from dashboard_layout import (
    create_sidebar_structure,
    get_sidebar_filters,
    validate_date_range,
)


def test_sidebar_structure_returns_dict():
    """[US-10] Test that sidebar structure returns proper dictionary with required keys."""
    sidebar = create_sidebar_structure()
    
    assert isinstance(sidebar, dict)
    assert "title" in sidebar
    assert "sections" in sidebar
    assert len(sidebar["sections"]) > 0


def test_sidebar_structure_contains_required_sections():
    """[US-10] Test that sidebar contains all required filter sections."""
    sidebar = create_sidebar_structure()
    sections = sidebar["sections"]
    section_names = [s["name"] for s in sections]
    
    assert "Date Range" in section_names
    assert "Offence Type" in section_names
    assert "Neighbourhood" in section_names
    assert "Premises Type" in section_names


def test_sidebar_structure_has_proper_format():
    """[US-10] Test that each sidebar section has required format (name, type, options)."""
    sidebar = create_sidebar_structure()
    
    for section in sidebar["sections"]:
        assert "name" in section
        assert "type" in section
        assert section["type"] in ["date_range", "multiselect", "slider"]
        assert "description" in section


def test_get_sidebar_filters_returns_dict():
    """[US-10] Test that sidebar filters collection returns dictionary."""
    filters = get_sidebar_filters({})
    
    assert isinstance(filters, dict)
    assert "date_range" in filters or "start_date" in filters


def test_validate_date_range_accepts_valid_dates():
    """[US-10] Test that date range validation accepts valid date ranges."""
    import datetime
    start = datetime.date(2020, 1, 1)
    end = datetime.date(2023, 12, 31)
    
    result = validate_date_range(start, end)
    
    assert result is True


def test_validate_date_range_rejects_invalid_dates():
    """[US-10] Test that date range validation rejects invalid date ranges."""
    import datetime
    start = datetime.date(2023, 12, 31)
    end = datetime.date(2020, 1, 1)
    
    result = validate_date_range(start, end)
    
    assert result is False


def test_validate_date_range_handles_equal_dates():
    """[US-10] Test that date range validation handles start date equal to end date."""
    import datetime
    start = datetime.date(2020, 1, 1)
    end = datetime.date(2020, 1, 1)
    
    result = validate_date_range(start, end)
    
    assert result is True


def test_sidebar_structure_has_accessible_title():
    """[US-10] Test that sidebar title is accessible and descriptive."""
    sidebar = create_sidebar_structure()
    
    assert "title" in sidebar
    assert isinstance(sidebar["title"], str)
    assert len(sidebar["title"]) > 0
    assert "Toronto" in sidebar["title"] or "Crime" in sidebar["title"]
