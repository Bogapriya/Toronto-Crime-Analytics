"""[US-9] Premises Type Breakdown

Module for calculating crime volume distributed by property/premises types.
Provides functionality to analyze crime incident distribution across different
property types (e.g., House, Apartment, Commercial, etc.) in Toronto.
"""
import pandas as pd


def premises_type_distribution(df, column="PREMISES_TYPE"):
    """
    [US-9]: Calculate crime volume distributed by premises type.
    
    Counts the number of crime incidents for each property type, enabling
    analysis of which premises types are most affected by crime in Toronto.
    
    Args:
        df (pd.DataFrame): The crime dataset containing premises type information.
        column (str): The column name containing premises type data. 
                     Defaults to "PREMISES_TYPE".
    
    Returns:
        pd.Series: Crime volume by premises type, indexed by premises type name,
                  sorted in descending order by incident count.
    
    Raises:
        KeyError: If the specified column is not found in the dataframe.
    """
    if column not in df.columns:
        raise KeyError(f"{column} column not found in dataframe")

    return df[column].dropna().value_counts()
