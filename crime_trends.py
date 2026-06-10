def crime_trends_over_years(df, column="OCC_YEAR"):
    """
    Count crime incidents by year and return results in chronological order.
    """

    if column not in df.columns:
        raise KeyError(f"{column} column not found in dataframe")

    return df[column].dropna().astype(int).value_counts().sort_index()