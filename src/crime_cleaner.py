import pandas as pd

def remove_invalid_coordinates(df: pd.DataFrame) -> pd.DataFrame:
    """Remove rows with invalid coordinates."""

    valid_rows = (
        (df["LAT_WGS84"] != 0.0)
        & (df["LONG_WGS84"] != 0.0)
    )

    return df[valid_rows].copy()