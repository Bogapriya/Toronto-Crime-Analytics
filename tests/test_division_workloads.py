import pandas as pd
from division_workloads import calculate_division_workloads


def test_calculate_division_workloads(tmp_path):
    test_data = pd.DataFrame({
        "AREA": [1, 1, 2, 3, 3, 3]
    })

    test_file = tmp_path / "test_crime_data.csv"
    test_data.to_csv(test_file, index=False)

    result = calculate_division_workloads(test_file, division_column="AREA")

    assert result is not None
    assert result.iloc[0]["AREA"] == 3
    assert result.iloc[0]["incident_count"] == 3
    assert len(result) == 3