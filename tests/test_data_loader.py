import os
import pytest
import pandas as pd
from data_loader import load_crime_data

def test_load_crime_data_file_not_found():
    """TDD Test: Ensures a FileNotFoundError is raised if the CSV path does not exist."""
    invalid_path = "this_file_does_not_exist.csv"
    
    # The test passes if your code correctly catches that the file is missing
    with pytest.raises(FileNotFoundError):
        load_crime_data(invalid_path)