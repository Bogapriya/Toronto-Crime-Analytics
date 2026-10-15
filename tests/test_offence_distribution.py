import pandas as pd
from offence_distribution import offence_type_distribution

def test_offence_type_distribution_counts_correctly():
    df = pd.DataFrame({
        "OFFENCE": ["Assault", "Robbery", "Assault", "Theft"]
    })

    result = offence_type_distribution(df)

    assert result.loc["Assault"] == 2
    assert result.loc["Robbery"] == 1
    assert result.loc["Theft"] == 1