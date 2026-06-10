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
def create_filters() -> Dict[str, Any]:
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
                value=datetime(2023, 1, 1),
                help="Select start date for crime analysis"
            )
        with col2:
            end_date = st.date_input(
                "End Date",
                value=datetime.now(),
                help="Select end date for crime analysis"
            )
        
        # Offense Type Filter
        offense_options = [
            "Assault",
            "Theft",
            "Robbery",
            "Break and Enter",
            "Motor Vehicle Theft",
            "Homicide",
            "Sexual Assault",
            "Fraud",
            "Mischief"
        ]
        selected_offenses = st.multiselect(
            "Offense Types",
            offense_options,
            default=offense_options[:3],
            help="Select one or more offense types"
        )
        
        # Neighborhood Filter
        neighborhoods = [
            "Downtown Toronto",
            "North York",
            "Scarborough",
            "Etobicoke",
            "York",
            "East York"
        ]
        selected_neighborhoods = st.multiselect(
            "Neighbourhoods",
            neighborhoods,
            help="Select neighborhoods to analyze"
        )
        
        # Premise Type Filter
        premises = [
            "Apartment",
            "House",
            "Commercial",
            "Street",
            "Park",
            "Parking Lot",
            "Vehicle",
            "Other"
        ]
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
        # Try common file paths
        possible_paths = [
            "crime_data.csv",
            "toronto_crime_data.csv",
            "data.csv",
            "../data/crime_data.csv"
        ]
        
        for path in possible_paths:
            if os.path.exists(path):
                df = load_crime_data(path)
                return df
        
        # If no file found, create sample data for demonstration
        st.warning("Crime data file not found. Using sample data for demonstration.")
        sample_df = pd.DataFrame({
            "OCC_DATE": pd.date_range("2023-01-01", periods=100, freq="D"),
            "OCC_HOUR": np.random.randint(0, 24, 100),
            "OFFENCE": np.random.choice(["Assault", "Theft", "Robbery"], 100),
            "NEIGHBOURHOOD": np.random.choice(["Downtown", "North York", "Scarborough"], 100),
            "PREMISE_TYPE": np.random.choice(["Apartment", "House", "Street"], 100),
            "LATITUDE": np.random.uniform(43.6, 43.8, 100),
            "LONGITUDE": np.random.uniform(-79.5, -79.0, 100),
        })
        return sample_df
        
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
    [US-11]: Display dynamic charts that update based on filters.
    """
    st.header("📈 Crime Analytics")
    
    if filtered_df.empty:
        st.warning("No data available for selected filters. Please adjust your selections.")
        return
    
    # Create tabs for different visualizations
    tab1, tab2, tab3 = st.tabs([
        "By Hour",
        "By Offense",
        "By Premise"
    ])
    
    with tab1:
        st.subheader("Crime Incidents by Hour of Day")
        hour_chart = generate_crime_by_hour_chart(filtered_df)
        if hour_chart.get("data"):
            chart_df = pd.DataFrame(hour_chart["data"])
            st.bar_chart(
                chart_df.set_index(hour_chart["x_axis"])[hour_chart["y_axis"]]
            )
        else:
            st.info("No hourly data available")
    
    with tab2:
        st.subheader("Crime Distribution by Offense Type")
        offense_chart = generate_offence_distribution_chart(filtered_df)
        if offense_chart.get("data"):
            chart_df = pd.DataFrame(offense_chart["data"])
            st.bar_chart(
                chart_df.set_index(offense_chart["x_axis"])[offense_chart["y_axis"]]
            )
        else:
            st.info("No offense data available")
    
    with tab3:
        st.subheader("Crime Distribution by Premise Type")
        premise_chart = generate_premises_type_chart(filtered_df)
        if premise_chart.get("data"):
            chart_df = pd.DataFrame(premise_chart["data"])
            st.bar_chart(
                chart_df.set_index(premise_chart["x_axis"])[premise_chart["y_axis"]]
            )
        else:
            st.info("No premise data available")


# ============================================================================
# [US-12] MAP VISUALIZATION - Hotspot Mapping
# ============================================================================
def display_map(filtered_df: pd.DataFrame) -> None:
    """
    [US-12]: Display interactive map with crime hotspots.
    """
    st.header("🗺️ Crime Hotspots Map")
    
    if filtered_df.empty:
        st.warning("No data available for map. Please adjust filters.")
        return
    
    # Create interactive map
    map_config = create_interactive_map()
    
    # Calculate hotspots
    hotspots = calculate_hotspot_coordinates(
        filtered_df,
        radius=0.01  # ~1 km grid
    )
    
    if hotspots.empty:
        st.warning("No valid coordinates in filtered data for hotspot visualization.")
        return
    
    # Add markers
    markers = add_hotspot_markers(hotspots)
    
    # Display map statistics
    col1, col2, col3, col4 = st.columns(4)
    with col1:
        st.metric("Total Incidents", len(filtered_df))
    with col2:
        st.metric("Hotspots Identified", len(hotspots))
    with col3:
        max_count = hotspots["count"].max() if "count" in hotspots.columns else 0
        st.metric("Highest Concentration", max_count)
    with col4:
        avg_count = hotspots["count"].mean() if "count" in hotspots.columns else 0
        st.metric("Avg Incidents/Hotspot", f"{avg_count:.1f}")
    
    # Display data table
    st.subheader("Top Crime Hotspots")
    top_hotspots = hotspots.head(10)
    st.dataframe(
        top_hotspots[[col for col in ["LATITUDE", "LONGITUDE", "count"] if col in top_hotspots.columns]],
        use_container_width=True
    )
    
    st.info("📌 Map visualization requires integration with Folium or Plotly for interactive rendering.")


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
    filters = create_filters()
    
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
        
        Data Source: Toronto Police Service | Last Updated: 2024
        """
    )


if __name__ == "__main__":
    main()
