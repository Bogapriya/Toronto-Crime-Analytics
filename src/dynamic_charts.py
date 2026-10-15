"""[US-11] Dynamic Charts

Module for generating dynamic charts that connect to sidebar filter inputs.
Provides chart generation functions for crime analysis with data filtering
and visualization formatting.
"""
import pandas as pd
import numpy as np
from typing import Dict, List, Any, Optional
import datetime


def generate_crime_by_hour_chart(df: pd.DataFrame) -> Dict[str, Any]:
    """
    [US-11]: Generate crime distribution by hour of day chart.
    
    Creates a bar chart showing crime incident counts for each hour,
    dynamically updated based on applied filters.
    
    Args:
        df (pd.DataFrame): Filtered crime dataset.
    
    Returns:
        Dict: Chart configuration with title, data, and chart type.
    """
    if len(df) == 0:
        return {"title": "Crimes by Hour", "data": [], "chart_type": "bar"}
    
    hourly_data = df.groupby("OCC_HOUR").size().reset_index(name="Count")
    
    return {
        "title": "Crime Incidents by Hour of Day",
        "chart_type": "bar",
        "data": hourly_data.to_dict("records"),
        "x_axis": "OCC_HOUR",
        "y_axis": "Count"
    }


def generate_offence_distribution_chart(df: pd.DataFrame) -> Dict[str, Any]:
    """
    [US-11]: Generate offence type distribution chart.
    
    Creates a bar chart showing crime counts by offence type,
    automatically sorted by frequency.
    
    Args:
        df (pd.DataFrame): Filtered crime dataset.
    
    Returns:
        Dict: Chart configuration with title, data, and chart type.
    """
    if len(df) == 0:
        return {"title": "Offence Distribution", "data": [], "chart_type": "bar"}
    
    offence_data = df["OFFENCE"].value_counts().reset_index()
    offence_data.columns = ["OFFENCE", "Count"]
    
    return {
        "title": "Crime Distribution by Offence Type",
        "chart_type": "bar",
        "data": offence_data.to_dict("records"),
        "x_axis": "OFFENCE",
        "y_axis": "Count"
    }


def generate_premises_type_chart(df: pd.DataFrame) -> Dict[str, Any]:
    """
    [US-11]: Generate premises type distribution chart.
    
    Creates a bar chart showing crime counts by premises/property type,
    useful for identifying which property types are most vulnerable.
    
    Args:
        df (pd.DataFrame): Filtered crime dataset.
    
    Returns:
        Dict: Chart configuration with title, data, and chart type.
    """
    if len(df) == 0:
        return {"title": "Premises Type Distribution", "data": [], "chart_type": "bar"}
    
    # Check for both possible column names
    premise_col = "PREMISE_TYPE" if "PREMISE_TYPE" in df.columns else "PREMISES_TYPE"
    if premise_col not in df.columns:
        return {"title": "Premises Type Distribution", "data": [], "chart_type": "bar"}
    
    premises_data = df[premise_col].value_counts().reset_index()
    premises_data.columns = [premise_col, "Count"]
    
    return {
        "title": "Crime Distribution by Premises Type",
        "chart_type": "bar",
        "data": premises_data.to_dict("records"),
        "x_axis": premise_col,
        "y_axis": "Count"
    }


def apply_filters_to_data(
    df: pd.DataFrame,
    filters: Dict[str, Any]
) -> pd.DataFrame:
    """
    [US-11]: Apply all selected filters to crime dataset.
    
    Applies date range, offence type, neighbourhood, and premises type
    filters to the dataset. All filters are applied simultaneously.
    
    Args:
        df (pd.DataFrame): Original crime dataset.
        filters (Dict): Dictionary containing filter selections.
    
    Returns:
        pd.DataFrame: Filtered dataset based on all active filters.
    """
    filtered_df = df.copy()
    
    # Apply date range filter
    if "start_date" in filters and "end_date" in filters:
        if "OCC_DATE" in df.columns:
            filtered_df["OCC_DATE"] = pd.to_datetime(filtered_df["OCC_DATE"])
            start = pd.Timestamp(filters["start_date"])
            end = pd.Timestamp(filters["end_date"])
            filtered_df = filtered_df[
                (filtered_df["OCC_DATE"] >= start) & (filtered_df["OCC_DATE"] <= end)
            ]
    
    # Apply offence type filter
    if filters.get("offence_types"):
        filtered_df = filtered_df[filtered_df["OFFENCE"].isin(filters["offence_types"])]
    
    # Apply neighbourhood filter
    if filters.get("neighbourhoods"):
        filtered_df = filtered_df[filtered_df["NEIGHBOURHOOD"].isin(filters["neighbourhoods"])]
    
    # Apply premises type filter
    if filters.get("premises_types"):
        premise_col = "PREMISE_TYPE" if "PREMISE_TYPE" in df.columns else "PREMISES_TYPE"
        if premise_col in df.columns:
            filtered_df = filtered_df[filtered_df[premise_col].isin(filters["premises_types"])]
    
    return filtered_df


def validate_chart_data(data: pd.Series) -> bool:
    """
    [US-11]: Validate that chart data is suitable for visualization.
    
    Ensures the data has sufficient non-null values and proper format
    for rendering on the dashboard.
    
    Args:
        data (pd.Series): Data to validate for charting.
    
    Returns:
        bool: True if data is valid for charting, False otherwise.
    """
    if data is None or len(data) == 0:
        return False
    
    # Check if there's at least one non-null value
    non_null_count = data.dropna().sum() if isinstance(data.iloc[0], (int, float)) else len(data.dropna())
    
    return non_null_count > 0
