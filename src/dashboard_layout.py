"""[US-10] Dashboard Layout

Module for creating the main Streamlit sidebar configuration and filter controls.
Provides sidebar structure, filter organization, and date range validation
for the Toronto Crime Analytics dashboard.
"""
import datetime
from typing import Dict, List, Any


def create_sidebar_structure() -> Dict[str, Any]:
    """
    [US-10]: Create the main dashboard sidebar structure with filter sections.
    
    Defines the complete sidebar layout including all filter sections,
    their types, and descriptions for the Streamlit dashboard.
    
    Returns:
        Dict: Sidebar configuration with title and organized filter sections.
    """
    return {
        "title": "Toronto Crime Analytics - Filters",
        "sections": [
            {
                "name": "Date Range",
                "type": "date_range",
                "description": "Select date range for crime incidents",
                "default": {
                    "start": datetime.date(2020, 1, 1),
                    "end": datetime.date.today()
                }
            },
            {
                "name": "Offence Type",
                "type": "multiselect",
                "description": "Filter by specific crime types",
                "options": [
                    "Assault",
                    "Theft",
                    "Robbery",
                    "Break and Enter",
                    "Motor Vehicle Theft",
                    "Homicide"
                ]
            },
            {
                "name": "Neighbourhood",
                "type": "multiselect",
                "description": "Select neighborhoods to analyze",
                "options": []  # Will be populated from data
            },
            {
                "name": "Premises Type",
                "type": "multiselect",
                "description": "Filter by property/premises type",
                "options": [
                    "House",
                    "Apartment",
                    "Commercial",
                    "Street",
                    "School"
                ]
            }
        ]
    }


def get_sidebar_filters(user_inputs: Dict[str, Any]) -> Dict[str, Any]:
    """
    [US-10]: Collect all sidebar filter values from user inputs.
    
    Gathers and organizes all filter selections from the sidebar for
    application to the crime data analysis.
    
    Args:
        user_inputs (Dict): Dictionary of user-selected filter values.
    
    Returns:
        Dict: Organized filters ready for data filtering operations.
    """
    return {
        "start_date": user_inputs.get("start_date", datetime.date(2020, 1, 1)),
        "end_date": user_inputs.get("end_date", datetime.date.today()),
        "offence_types": user_inputs.get("offence_types", []),
        "neighbourhoods": user_inputs.get("neighbourhoods", []),
        "premises_types": user_inputs.get("premises_types", [])
    }


def validate_date_range(start_date: datetime.date, end_date: datetime.date) -> bool:
    """
    [US-10]: Validate that the selected date range is valid.
    
    Ensures start date is not after end date and dates are reasonable
    for crime data analysis.
    
    Args:
        start_date (datetime.date): Beginning of date range.
        end_date (datetime.date): End of date range.
    
    Returns:
        bool: True if date range is valid, False otherwise.
    """
    if start_date is None or end_date is None:
        return False
    
    return start_date <= end_date
