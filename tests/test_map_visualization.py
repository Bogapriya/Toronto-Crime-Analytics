"""[US-12] Map Visualization - TDD Test Suite

Test suite for interactive map visualization of crime hotspots.
This module implements TDD tests to ensure hotspot coordinates are properly
plotted on the map with correct filtering and layer management.
"""
import pandas as pd
import numpy as np
from map_visualization import (
    create_interactive_map,
    add_hotspot_markers,
    calculate_hotspot_coordinates,
    filter_hotspots_by_bounds,
    validate_coordinates,
)


def test_create_interactive_map_returns_map_object():
    """[US-12] Test that interactive map creation returns proper map object."""
    center_lat = 43.6532
    center_lon = -79.3832
    
    map_obj = create_interactive_map(center_lat, center_lon)
    
    assert isinstance(map_obj, dict)
    assert "center" in map_obj
    assert "zoom" in map_obj
    assert map_obj["center"]["lat"] == center_lat
    assert map_obj["center"]["lon"] == center_lon


def test_create_interactive_map_has_default_center():
    """[US-12] Test that map has proper default center for Toronto."""
    map_obj = create_interactive_map()
    
    assert isinstance(map_obj, dict)
    assert "center" in map_obj
    assert abs(map_obj["center"]["lat"] - 43.6532) < 0.01
    assert abs(map_obj["center"]["lon"] - (-79.3832)) < 0.01


def test_add_hotspot_markers_returns_list():
    """[US-12] Test that hotspot markers are added and returned as list."""
    df = pd.DataFrame({
        "LATITUDE": [43.65, 43.66, 43.67],
        "LONGITUDE": [-79.38, -79.39, -79.40],
        "COUNT": [100, 150, 80]
    })
    
    markers = add_hotspot_markers(df)
    
    assert isinstance(markers, list)
    assert len(markers) == 3


def test_add_hotspot_markers_has_required_fields():
    """[US-12] Test that each marker has required fields (lat, lon, count, info)."""
    df = pd.DataFrame({
        "LATITUDE": [43.65, 43.66],
        "LONGITUDE": [-79.38, -79.39],
        "COUNT": [100, 150]
    })
    
    markers = add_hotspot_markers(df)
    
    for marker in markers:
        assert "latitude" in marker
        assert "longitude" in marker
        assert "count" in marker or "value" in marker


def test_calculate_hotspot_coordinates_groups_data():
    """[US-12] Test that hotspot calculation groups nearby coordinates."""
    df = pd.DataFrame({
        "LATITUDE": [43.65, 43.651, 43.75, 43.751],
        "LONGITUDE": [-79.38, -79.381, -79.38, -79.381]
    })
    
    hotspots = calculate_hotspot_coordinates(df, radius=0.01)
    
    assert isinstance(hotspots, pd.DataFrame)
    assert len(hotspots) <= len(df)


def test_calculate_hotspot_coordinates_counts_incidents():
    """[US-12] Test that hotspot calculation includes incident counts."""
    df = pd.DataFrame({
        "LATITUDE": [43.65, 43.65, 43.75],
        "LONGITUDE": [-79.38, -79.38, -79.38]
    })
    
    hotspots = calculate_hotspot_coordinates(df)
    
    assert "count" in hotspots.columns or "COUNT" in hotspots.columns


def test_filter_hotspots_by_bounds_removes_out_of_range():
    """[US-12] Test that geographic bounds filter removes out-of-range hotspots."""
    df = pd.DataFrame({
        "LATITUDE": [43.60, 43.65, 43.70],
        "LONGITUDE": [-79.40, -79.38, -79.35]
    })
    
    bounds = {"north": 43.68, "south": 43.62, "east": -79.36, "west": -79.40}
    
    filtered = filter_hotspots_by_bounds(df, bounds)
    
    assert len(filtered) <= len(df)
    assert all(filtered["LATITUDE"] >= bounds["south"])
    assert all(filtered["LATITUDE"] <= bounds["north"])


def test_validate_coordinates_accepts_valid_toronto_coords():
    """[US-12] Test that coordinate validation accepts valid Toronto coordinates."""
    lat = 43.6532
    lon = -79.3832
    
    result = validate_coordinates(lat, lon)
    
    assert result is True


def test_validate_coordinates_rejects_out_of_range_latitude():
    """[US-12] Test that coordinate validation rejects invalid latitude."""
    lat = 100  # Invalid
    lon = -79.3832
    
    result = validate_coordinates(lat, lon)
    
    assert result is False


def test_validate_coordinates_rejects_out_of_range_longitude():
    """[US-12] Test that coordinate validation rejects invalid longitude."""
    lat = 43.6532
    lon = -200  # Invalid
    
    result = validate_coordinates(lat, lon)
    
    assert result is False


def test_add_hotspot_markers_handles_empty_dataframe():
    """[US-12] Test that empty dataframe is handled gracefully."""
    df = pd.DataFrame({
        "LATITUDE": [],
        "LONGITUDE": [],
        "COUNT": []
    })
    
    markers = add_hotspot_markers(df)
    
    assert isinstance(markers, list)
    assert len(markers) == 0


def test_create_interactive_map_has_proper_zoom_level():
    """[US-12] Test that map has proper default zoom level for city view."""
    map_obj = create_interactive_map()
    
    assert "zoom" in map_obj
    assert 10 <= map_obj["zoom"] <= 14  # City-level zoom
