import pandas as pd


def calculate_division_workloads(file_path, division_column="AREA"):
    """
    Aggregates incident volume by police division code.
    """
    try:
        df = pd.read_csv(file_path)

        if division_column not in df.columns:
            raise ValueError(f"Column '{division_column}' not found in dataset.")

        workload = (
            df.groupby(division_column)
            .size()
            .reset_index(name="incident_count")
            .sort_values(by="incident_count", ascending=False)
        )

        print("Police division workload summary generated successfully.")
        print(workload.head(10))

        return workload

    except FileNotFoundError:
        print("Error: File not found. Please check the file path.")
    except Exception as e:
        print(f"Unexpected error: {e}")

    return None


if __name__ == "__main__":
    pass