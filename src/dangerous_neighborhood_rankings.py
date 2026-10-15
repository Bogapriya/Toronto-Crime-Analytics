import pandas as pd


def dangerous_neighborhood_rankings(df: pd.DataFrame) -> pd.DataFrame:
    """
    Rank neighborhoods by total crime incidents (highest to lowest).
    """

    rankings = (
        df.groupby("NEIGHBOURHOOD_158")
        .size()
        .reset_index(name="Crime_Count")
        .sort_values("Crime_Count", ascending=False)
    )

    return rankings
