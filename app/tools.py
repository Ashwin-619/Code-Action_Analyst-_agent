import pandas as pd
from smolagents import tool


@tool
def inspect_csv_schema(file_path: str) -> str:
    """Inspect a CSV file's row count, column dtypes, null counts, and first 5 rows.

    Args:
        file_path: Path to the CSV file to inspect.
    """
    df = pd.read_csv(file_path)
    nulls = df.isna().sum().to_dict()
    dtypes = {col: str(dtype) for col, dtype in df.dtypes.items()}
    return (
        f"Rows: {len(df)}\n"
        f"Dtypes: {dtypes}\n"
        f"Null counts: {nulls}\n"
        f"Head (5):\n{df.head(5).to_string()}"
    )
