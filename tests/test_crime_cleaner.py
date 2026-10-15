import pandas as pd

from crime_cleaner import remove_invalid_coordinates


def test_removes_rows_with_zero_coordinates():
    df = pd.DataFrame({
        "LAT_WGS84": [43.65, 0.0, 43.70, 43.71],
        "LONG_WGS84": [-79.38, -79.40, 0.0, -79.41],
    })

    result = remove_invalid_coordinates(df)

    assert len(result) == 2
    assert (result["LAT_WGS84"] != 0.0).all()
    assert (result["LONG_WGS84"] != 0.0).all()


def test_keeps_all_rows_when_coordinates_are_valid():
    df = pd.DataFrame({"LAT_WGS84": [43.65, 43.70], "LONG_WGS84": [-79.38, -79.40]})

    assert len(remove_invalid_coordinates(df)) == 2


def test_returns_a_copy_not_a_view():
    df = pd.DataFrame({"LAT_WGS84": [43.65], "LONG_WGS84": [-79.38]})

    result = remove_invalid_coordinates(df)
    result.loc[result.index[0], "LAT_WGS84"] = 1.0

    assert df.loc[0, "LAT_WGS84"] == 43.65
