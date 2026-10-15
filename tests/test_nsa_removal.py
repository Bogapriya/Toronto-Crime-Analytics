import pandas as pd
import pytest
# We will create this function in the next step
from nsa_removal import remove_nsa_rows 

def test_remove_nsa_rows():
    # Sample data containing an 'NSA' value
    data = {'Incident_Type': ['Robbery', 'NSA', 'Burglary']}
    df = pd.DataFrame(data)
    
    clean_df = remove_nsa_rows(df)
    
    # The clean data should only have 2 rows left, and no 'NSA'
    assert len(clean_df) == 2
    assert 'NSA' not in clean_df['Incident_Type'].values