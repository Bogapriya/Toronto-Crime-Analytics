import pandas as pd
from crime_trends import crime_trends_over_years

def test_crime_trends_over_years_counts_correctly():
    df = pd.DataFrame({
        "OCC_YEAR": [2020, 2020, 2021, 2022, 2022, 2022]
    })

    result = crime_trends_over_years(df)

    assert result.loc[2020] == 2
    assert result.loc[2021] == 1
    assert result.loc[2022] == 3