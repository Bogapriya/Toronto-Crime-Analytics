"""Toronto Crime Analytics Dashboard - Main Application

Integrates dashboard layout (US-10), dynamic charts (US-11), and map visualization (US-12).
This Streamlit application provides an interactive interface for analyzing Toronto crime data.
"""
import streamlit as st
import pandas as pd
import numpy as np
import os
from datetime import datetime, timedelta
from typing import Dict, List, Any, Tuple
import folium
from streamlit_folium import st_folium
import plotly.express as px
import plotly.graph_objects as go

# Import modules for US-10, US-11, US-12
from dashboard_layout import create_sidebar_structure, validate_date_range, get_sidebar_filters
from dynamic_charts import (
    generate_crime_by_hour_chart,
    generate_offence_distribution_chart,
    generate_premises_type_chart,
    apply_filters_to_data as apply_chart_filters
)
from map_visualization import (
    create_interactive_map,
    calculate_hotspot_coordinates,
    filter_hotspots_by_bounds,
    add_hotspot_markers,
    validate_coordinates
)
from data_loader import load_crime_data
from nsa_removal import remove_nsa_rows
from crime_cleaner import remove_invalid_coordinates


# ============================================================================
# STREAMLIT PAGE CONFIGURATION
# ============================================================================
st.set_page_config(
    page_title="Toronto Crime Analytics",
    page_icon="📍",
    layout="wide",
    initial_sidebar_state="expanded"
)

st.title("🚨 Toronto Crime Analytics Dashboard")
st.markdown("Interactive analysis and visualization of Toronto crime incidents")


# ============================================================================
# [US-10] SIDEBAR FILTERS - Dashboard Layout
# ============================================================================
def create_filters(df: pd.DataFrame) -> Dict[str, Any]:
    """
    [US-10]: Create sidebar filters for the dashboard.
    Implements date range, offense type, neighborhood, and premise filters.
    """
    with st.sidebar:
        st.header("📊 Filters")
        
        # Date Range Filter
        col1, col2 = st.columns(2)
        with col1:
            start_date = st.date_input(
                "Start Date",
                value=datetime(2014, 1, 1),
                help="Select start date for crime analysis"
            )
        with col2:
            end_date = st.date_input(
                "End Date",
                value=datetime.now(),
                help="Select end date for crime analysis"
            )
        
        # Offense Type Filter - Get from actual data
        offense_options = sorted(df["OFFENCE"].dropna().unique().tolist())
        selected_offenses = st.multiselect(
            "Offense Types",
            offense_options,
            help="Select one or more offense types"
        )
        
        # Neighborhood Filter - Get from actual data
        neighborhoods = sorted(df["NEIGHBOURHOOD"].dropna().unique().tolist())
        selected_neighborhoods = st.multiselect(
            "Neighbourhoods",
            neighborhoods,
            help="Select neighborhoods to analyze"
        )
        
        # Premise Type Filter - Get from actual data
        premises = sorted(df["PREMISES_TYPE"].dropna().unique().tolist())
        selected_premises = st.multiselect(
            "Premise Types",
            premises,
            help="Select premise types"
        )
        
        # Filter Buttons
        col1, col2 = st.columns(2)
        with col1:
            apply_filters = st.button("🔍 Apply Filters", use_container_width=True)
        with col2:
            reset_filters = st.button("🔄 Reset", use_container_width=True)
        
        return {
            "date_range": (start_date, end_date),
            "offenses": selected_offenses,
            "neighborhoods": selected_neighborhoods,
            "premises": selected_premises,
            "apply": apply_filters,
            "reset": reset_filters
        }


# ============================================================================
# DATA LOADING & FILTERING
# ============================================================================
@st.cache_data
def load_and_prepare_data() -> pd.DataFrame:
    """Load crime data with proper error handling."""
    try:
        # The CSV is not committed (see data/README.md); look in data/raw/
        data_dir = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "data")
        possible_names = [
            "raw/Major_Crime_Indicators.csv",
            "raw/Toronto_Crime_Indicators.csv",
            "raw/Toronto_Crime_Indicators (1).csv",
            "crime_slim.csv.gz",
        ]

        df = None
        for name in possible_names:
            path = os.path.join(data_dir, name)
            if os.path.exists(path):
                df = load_crime_data(path)
                break

        if df is None:
            st.error("Crime data file not found. See data/README.md for download steps.")
            return pd.DataFrame()

        # [US-02] drop 'NSA' (not specified) placeholder rows
        # [US-03] drop rows with 0,0 coordinates
        df = remove_nsa_rows(df)
        if {"LAT_WGS84", "LONG_WGS84"}.issubset(df.columns):
            df = remove_invalid_coordinates(df)

        # Standardize column names
        df = df.rename(columns={
            "LAT_WGS84": "LATITUDE",
            "LONG_WGS84": "LONGITUDE",
            "OCC_DATE": "OCC_DATE",
            "OCC_HOUR": "OCC_HOUR",
            "OFFENCE": "OFFENCE",
            "PREMISES_TYPE": "PREMISES_TYPE",
            "NEIGHBOURHOOD_158": "NEIGHBOURHOOD"
        })
        
        # Convert OCC_DATE to datetime
        if "OCC_DATE" in df.columns:
            df["OCC_DATE"] = pd.to_datetime(df["OCC_DATE"], errors="coerce")
        
        # Convert hour column
        if "OCC_HOUR" in df.columns:
            df["OCC_HOUR"] = pd.to_numeric(df["OCC_HOUR"], errors="coerce")
        
        # Convert coordinates
        if "LATITUDE" in df.columns:
            df["LATITUDE"] = pd.to_numeric(df["LATITUDE"], errors="coerce")
        if "LONGITUDE" in df.columns:
            df["LONGITUDE"] = pd.to_numeric(df["LONGITUDE"], errors="coerce")
        
        # Remove invalid coordinates
        df = df.dropna(subset=["LATITUDE", "LONGITUDE"])
        
        return df
        
    except Exception as e:
        st.error(f"Error loading data: {str(e)}")
        return pd.DataFrame()


def apply_filters_to_data(
    df: pd.DataFrame,
    filters: Dict[str, Any]
) -> pd.DataFrame:
    """
    Apply sidebar filters to the crime dataset.
    """
    if df.empty:
        return df
    
    # Convert filter keys to match dynamic_charts module
    converted_filters = {
        "start_date": filters.get("date_range")[0] if filters.get("date_range") else None,
        "end_date": filters.get("date_range")[1] if filters.get("date_range") else None,
        "offence_types": filters.get("offenses", []),
        "neighbourhoods": filters.get("neighborhoods", []),
        "premises_types": filters.get("premises", [])
    }
    
    # Remove None values
    converted_filters = {k: v for k, v in converted_filters.items() if v is not None}
    
    return apply_chart_filters(df, converted_filters)


# ============================================================================
# [US-11] DYNAMIC CHARTS - Chart Generation
# ============================================================================
def display_charts(filtered_df: pd.DataFrame) -> None:
    """
    [US-11]: Display dynamic interactive charts that update based on filters.
    Implements multiple interactive chart types for comprehensive crime analysis.
    """
    st.header("📈 Crime Analytics")
    
    if filtered_df.empty:
        st.warning("No data available for selected filters. Please adjust your selections.")
        return
    
    # Create tabs for different visualizations
    tab1, tab2, tab3, tab4, tab5 = st.tabs([
        "By Hour",
        "By Offense",
        "By Premise",
        "By Neighborhood",
        "Timeline"
    ])
    
    # [US-11 #120] - Prepare chart data structure
    with tab1:
        st.subheader("Crime Incidents by Hour of Day")
        hour_chart = generate_crime_by_hour_chart(filtered_df)
        if hour_chart.get("data"):
            chart_df = pd.DataFrame(hour_chart["data"])
            chart_df = chart_df.sort_values(hour_chart["x_axis"])
            
            # [US-11 #119] - Use Plotly for interactive visualization
            fig = px.bar(
                chart_df,
                x=hour_chart["x_axis"],
                y=hour_chart["y_axis"],
                title="Crimes by Hour",
                labels={hour_chart["y_axis"]: "Incident Count", hour_chart["x_axis"]: "Hour of Day"},
                color=hour_chart["y_axis"],
                color_continuous_scale="Viridis"
            )
            fig.update_layout(hovermode="x unified", height=400)
            st.plotly_chart(fig, use_container_width=True)
        else:
            st.info("No hourly data available")
    
    # [US-11 #120] - Chart data structure for offenses
    with tab2:
        st.subheader("Crime Distribution by Offense Type")
        offense_chart = generate_offence_distribution_chart(filtered_df)
        if offense_chart.get("data"):
            chart_df = pd.DataFrame(offense_chart["data"])
            chart_df = chart_df.sort_values(offense_chart["y_axis"], ascending=True).tail(20)
            
            # Interactive horizontal bar chart
            fig = px.bar(
                chart_df,
                y=offense_chart["x_axis"],
                x=offense_chart["y_axis"],
                title="Top 20 Offense Types",
                labels={offense_chart["y_axis"]: "Incident Count"},
                color=offense_chart["y_axis"],
                color_continuous_scale="Blues",
                orientation="h"
            )
            fig.update_layout(height=500, hovermode="y unified")
            st.plotly_chart(fig, use_container_width=True)
        else:
            st.info("No offense data available")
    
    # [US-11 #120] - Chart data for premises
    with tab3:
        st.subheader("Crime Distribution by Premise Type")
        premise_chart = generate_premises_type_chart(filtered_df)
        if premise_chart.get("data"):
            chart_df = pd.DataFrame(premise_chart["data"])
            chart_df = chart_df.sort_values(premise_chart["y_axis"], ascending=True).tail(15)
            
            # Interactive horizontal bar chart
            fig = px.bar(
                chart_df,
                y=premise_chart["x_axis"],
                x=premise_chart["y_axis"],
                title="Top 15 Premise Types",
                labels={premise_chart["y_axis"]: "Incident Count"},
                color=premise_chart["y_axis"],
                color_continuous_scale="Greens",
                orientation="h"
            )
            fig.update_layout(height=450, hovermode="y unified")
            st.plotly_chart(fig, use_container_width=True)
        else:
            st.info("No premise data available")
    
    # [US-11 #120] - Neighborhood chart
    with tab4:
        st.subheader("Crime Distribution by Neighborhood")
        if "NEIGHBOURHOOD" in filtered_df.columns:
            neighborhood_data = filtered_df["NEIGHBOURHOOD"].value_counts().reset_index()
            neighborhood_data.columns = ["NEIGHBOURHOOD", "Count"]
            neighborhood_data = neighborhood_data.head(15)
            
            fig = px.bar(
                neighborhood_data,
                x="Count",
                y="NEIGHBOURHOOD",
                title="Top 15 Neighborhoods by Incident Count",
                color="Count",
                color_continuous_scale="Reds",
                orientation="h"
            )
            fig.update_layout(height=500, hovermode="y unified")
            st.plotly_chart(fig, use_container_width=True)
        else:
            st.info("Neighborhood data not available")
    
    # [US-11 #120] - Timeline chart
    with tab5:
        st.subheader("Crime Incidents Over Time")
        if "OCC_DATE" in filtered_df.columns:
            timeline_data = filtered_df.groupby(filtered_df["OCC_DATE"].dt.date).size().reset_index()
            timeline_data.columns = ["Date", "Count"]
            
            fig = px.line(
                timeline_data,
                x="Date",
                y="Count",
                title="Crime Incidents Over Time",
                markers=True,
                labels={"Count": "Incident Count"}
            )
            fig.update_layout(height=400, hovermode="x unified")
            st.plotly_chart(fig, use_container_width=True)
        else:
            st.info("Date data not available")


# ============================================================================
# [US-12] MAP VISUALIZATION - Hotspot Mapping
# ============================================================================
def display_map(filtered_df: pd.DataFrame) -> None:
    """
    [US-12]: Display interactive map with crime hotspots.
    Implements hotspot identification and visualization using Folium.
    """
    st.header("🗺️ Crime Hotspots Map")
    
    if filtered_df.empty:
        st.warning("No data available for map. Please adjust filters.")
        return
    
    # [US-12 #123] - Identify location fields and validate coordinates
    valid_coords = filtered_df.dropna(subset=["LATITUDE", "LONGITUDE"])
    
    if valid_coords.empty:
        st.warning("No valid coordinates in filtered data for hotspot visualization.")
        return
    
    # [US-12 #122] - Review map requirements and setup
    # Calculate hotspots
    hotspots = calculate_hotspot_coordinates(
        valid_coords,
        radius=0.01  # ~1 km grid
    )
    
    if hotspots.empty:
        st.warning("No valid coordinates in filtered data for hotspot visualization.")
        return
    
    # [US-12 #124] - Design hotspot visualization
    # Display map statistics
    col1, col2, col3, col4 = st.columns(4)
    with col1:
        st.metric("Total Incidents", len(filtered_df))
    with col2:
        st.metric("Hotspots Identified", len(hotspots))
    with col3:
        max_count = hotspots["count"].max() if "count" in hotspots.columns else 0
        st.metric("Highest Concentration", int(max_count))
    with col4:
        avg_count = hotspots["count"].mean() if "count" in hotspots.columns else 0
        st.metric("Avg Incidents/Hotspot", f"{avg_count:.1f}")
    
    # [US-12 #125] - Select mapping library (Folium)
    # Create Folium map
    st.subheader("Interactive Hotspot Map")
    m = folium.Map(
        location=[43.6532, -79.3832],  # Toronto center
        zoom_start=12,
        tiles="OpenStreetMap"
    )
    
    # Add hotspot markers with color intensity based on incident count
    max_incidents = hotspots["count"].max()
    min_incidents = hotspots["count"].min()
    
    for idx, row in hotspots.iterrows():
        # Normalize color intensity
        intensity = (row["count"] - min_incidents) / (max_incidents - min_incidents) if max_incidents > min_incidents else 0.5
        
        # Color gradient from yellow (low) to red (high)
        if intensity < 0.33:
            color = "yellow"
        elif intensity < 0.67:
            color = "orange"
        else:
            color = "red"
        
        folium.CircleMarker(
            location=[row["LATITUDE"], row["LONGITUDE"]],
            radius=5 + intensity * 10,  # Scale radius by intensity
            popup=f"Incidents: {int(row['count'])}",
            tooltip=f"Lat: {row['LATITUDE']:.4f}, Lon: {row['LONGITUDE']:.4f}, Count: {int(row['count'])}",
            color=color,
            fill=True,
            fillColor=color,
            fillOpacity=0.7,
            weight=2
        ).add_to(m)
    
    # Display the map
    st_folium(m, width=1200, height=600)
    
    # Display data table
    st.subheader("Top Crime Hotspots")
    top_hotspots = hotspots.head(15).copy()
    top_hotspots = top_hotspots.rename(columns={"count": "Incident_Count"})
    st.dataframe(
        top_hotspots[[col for col in ["LATITUDE", "LONGITUDE", "Incident_Count"] if col in top_hotspots.columns]],
        use_container_width=True,
        hide_index=True
    )


# ============================================================================
# MAIN APPLICATION FLOW
# ============================================================================
def main():
    """Main application entry point."""
    
    # Load data
    df = load_and_prepare_data()
    
    if df.empty:
        st.error("Unable to load crime data. Please check data files.")
        return
    
    # Create filters (US-10)
    filters = create_filters(df)
    
    # Apply filters to data
    filtered_df = apply_filters_to_data(df, filters)
    
    # Display summary
    st.markdown("---")
    col1, col2, col3 = st.columns(3)
    with col1:
        st.metric("Total Records", len(df), delta=None)
    with col2:
        st.metric("Filtered Records", len(filtered_df))
    with col3:
        percentage = (len(filtered_df) / len(df) * 100) if len(df) > 0 else 0
        st.metric("Data Coverage", f"{percentage:.1f}%")
    
    st.markdown("---")
    
    # Display charts (US-11)
    display_charts(filtered_df)
    
    # Display map (US-12)
    display_map(filtered_df)
    
    # Footer
    st.markdown("---")
    st.markdown(
        """
        **Toronto Crime Analytics Dashboard**
        
        *Sprint 2 Implementation: US-10 (Dashboard Layout), US-11 (Dynamic Charts), US-12 (Map Visualization)*
        
        Data Source: Toronto Police Service Public Safety Data Portal (Major Crime Indicators)
        """
    )


if __name__ == "__main__":
    main()
