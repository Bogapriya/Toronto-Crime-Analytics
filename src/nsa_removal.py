import pandas as pd

def remove_nsa_rows(df):
    """Filters out any rows where any column contains the string 'NSA'."""
    return df[~df.isin(['NSA']).any(axis=1)]