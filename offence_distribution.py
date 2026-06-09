def offence_type_distribution(df, column="OFFENCE"):
    """
    Count crime incidents by offence type.
    """
    if column not in df.columns:
        raise KeyError(f"{column} column not found in dataframe")

    return df[column].dropna().value_counts()