import os
import pandas as pd


def load_crime_data(file_path: str) -> pd.DataFrame:
    """Loads the Toronto Crime Indicators CSV dataset safely.

    Args:
        file_path (str): The path to the CSV file.

    Returns:
        pd.DataFrame: The loaded dataset.

    Raises:
        FileNotFoundError: If the file does not exist at the specified path.
    """
    if not os.path.exists(file_path):
        raise FileNotFoundError(f"Error: The file at '{file_path}' was not found.")

    try:
        # Load the dataset
        df = pd.read_csv(file_path)
        print(
            f"Successfully loaded dataset with {df.shape[0]} rows and {df.shape[1]} columns."
        )
        return df
    except Exception as e:
        raise IOError(f"An error occurred while reading the CSV file: {e}")