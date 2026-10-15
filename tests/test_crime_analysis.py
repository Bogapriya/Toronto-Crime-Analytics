import pandas as pd
from crime_analysis import crimes_by_hour

def test_crimes_by_hour():

    df = pd.DataFrame({
        "OCC_HOUR": [1, 1, 2, 3, 3, 3]
    })

    result = crimes_by_hour(df)

    assert result.loc[result["OCC_HOUR"] == 1, "Crime_Count"].iloc[0] == 2
    assert result.loc[result["OCC_HOUR"] == 2, "Crime_Count"].iloc[0] == 1
    assert result.loc[result["OCC_HOUR"] == 3, "Crime_Count"].iloc[0] == 3