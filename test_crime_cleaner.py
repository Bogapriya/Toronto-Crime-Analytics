import pandas as pd

def crimes_by_hour(df: pd.DataFrame) -> pd.DataFrame:
    """Count crimes occurring during each hour of the day."""

    hourly_counts = (
        df.groupby("OCC_HOUR")
        .size()
        .reset_index(name="Crime_Count")
        .sort_values("OCC_HOUR")
    )

    return hourly_counts