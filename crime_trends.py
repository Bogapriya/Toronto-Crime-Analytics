def crime_trends_over_years(df):
    return df.groupby("OCC_YEAR").size().sort_index()