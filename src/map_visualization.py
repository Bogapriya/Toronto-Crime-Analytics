"""[US-12] Map Visualization

Module for creating interactive maps with crime hotspot visualization.
Provides functions to plot hotspot coordinates dynamically and manage
map layers for Toronto crime data analysis.
"""
import pandas as pd
import numpy as np
from typing import Dict, List, Any, Tuple


# Toronto city center coordinates
TORONTO_CENTER_LAT = 43.6532
TORONTO_CENTER_LON = -79.3832
DEFAULT_ZOOM = 12


def create_interactive_map(
    center_lat: float = TORONTO_CENTER_LAT,
    center_lon: float = TORONTO_CENTER_LON,
    zoom: int = DEFAULT_ZOOM
) -> Dict[str, Any]:
    """
    [US-12]: Create an interactive map centered on Toronto.
    
    Initializes a map object with proper center coordinates and zoom level
    for displaying crime hotspots and incident data.
    
    Args:
        center_lat (float): Latitude of map center. Defaults to Toronto.
        center_lon (float): Longitude of map center. Defaults to Toronto.
        zoom (int): Initial zoom level for the map.
    
    Returns:
        Dict: Map configuration with center coordinates and zoom level.
    """
    return {
        "center": {
            "lat": center_lat,
            "lon": center_lon
        },
        "zoom": zoom,
        "type": "interactive",
        "layers": []
    }


def add_hotspot_markers(df: pd.DataFrame) -> List[Dict[str, Any]]:
    """
    [US-12]: Add hotspot markers to map based on crime incidents.
    
    Converts crime incident coordinates into map markers with color coding
    based on incident density/count.
    
    Args:
        df (pd.DataFrame): DataFrame containing LATITUDE, LONGITUDE, and COUNT columns.
    
    Returns:
        List: List of marker dictionaries with coordinates and metadata.
    """
    if len(df) == 0:
        return []
    
    markers = []
    for idx, row in df.iterrows():
        if pd.notna(row.get("LATITUDE")) and pd.notna(row.get("LONGITUDE")):
            marker = {
                "latitude": row["LATITUDE"],
                "longitude": row["LONGITUDE"],
                "count": row.get("COUNT", 1),
                "intensity": min(row.get("COUNT", 1) / 100, 1.0),  # Normalize 0-1
                "info": f"Incidents: {row.get('COUNT', 1)}"
            }
            markers.append(marker)
    
    return markers


def calculate_hotspot_coordinates(
    df: pd.DataFrame,
    radius: float = 0.01
) -> pd.DataFrame:
    """
    [US-12]: Calculate hotspot coordinates by clustering nearby incidents.
    
    Groups crime incidents within a specified geographic radius to identify
    high-density crime areas and their exact coordinates.
    
    Args:
        df (pd.DataFrame): Crime dataset with LATITUDE and LONGITUDE.
        radius (float): Geographic radius in degrees for clustering.
    
    Returns:
        pd.DataFrame: Hotspot locations with aggregated incident counts.
    """
    if len(df) == 0:
        return pd.DataFrame()
    
    # Remove rows with missing coordinates
    df = df.dropna(subset=["LATITUDE", "LONGITUDE"])
    
    if len(df) == 0:
        return pd.DataFrame()
    
    # Simple clustering: round coordinates to create grid cells
    df_copy = df.copy()
    df_copy["lat_grid"] = (df_copy["LATITUDE"] / radius).round() * radius
    df_copy["lon_grid"] = (df_copy["LONGITUDE"] / radius).round() * radius
    
    # Group by grid cells and count incidents
    hotspots = df_copy.groupby(["lat_grid", "lon_grid"]).size().reset_index(name="count")
    hotspots.rename(columns={
        "lat_grid": "LATITUDE",
        "lon_grid": "LONGITUDE"
    }, inplace=True)
    
    return hotspots.sort_values("count", ascending=False)


def filter_hotspots_by_bounds(
    df: pd.DataFrame,
    bounds: Dict[str, float]
) -> pd.DataFrame:
    """
    [US-12]: Filter hotspots to geographic bounds (for viewport filtering).
    
    Removes hotspot markers outside the specified geographic boundary,
    improving performance for large datasets.
    
    Args:
        df (pd.DataFrame): Hotspot DataFrame with LATITUDE and LONGITUDE.
        bounds (Dict): Dictionary with "north", "south", "east", "west" bounds.
    
    Returns:
        pd.DataFrame: Filtered hotspots within geographic bounds.
    """
    filtered = df.copy()
    
    if "north" in bounds:
        filtered = filtered[filtered["LATITUDE"] <= bounds["north"]]
    if "south" in bounds:
        filtered = filtered[filtered["LATITUDE"] >= bounds["south"]]
    if "east" in bounds:
        filtered = filtered[filtered["LONGITUDE"] <= bounds["east"]]
    if "west" in bounds:
        filtered = filtered[filtered["LONGITUDE"] >= bounds["west"]]
    
    return filtered


def validate_coordinates(latitude: float, longitude: float) -> bool:
    """
    [US-12]: Validate that coordinates are within valid geographic ranges.
    
    Ensures coordinates are within Earth's latitude/longitude bounds and
    approximately within Toronto area for data integrity.
    
    Args:
        latitude (float): Latitude coordinate to validate.
        longitude (float): Longitude coordinate to validate.
    
    Returns:
        bool: True if coordinates are valid, False otherwise.
    """
    # Check global bounds
    if not (-90 <= latitude <= 90):
        return False
    if not (-180 <= longitude <= 180):
        return False
    
    # Check if approximately within Toronto area (with some buffer)
    # Toronto is roughly 43.6-43.8 N, 79.0-79.5 W
    toronto_lat_range = (43.4, 43.9)
    toronto_lon_range = (-79.7, -79.0)
    
    if not (toronto_lat_range[0] <= latitude <= toronto_lat_range[1]):
        return False
    if not (toronto_lon_range[0] <= longitude <= toronto_lon_range[1]):
        return False
    
    return True
