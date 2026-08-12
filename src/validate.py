import pandas as pd
from pathlib import Path


SILVER_FILE = Path("data/silver/flights_cleaned.csv")


def load_silver_data():
    """Load the cleaned Silver flight dataset."""

    if not SILVER_FILE.exists():
        raise FileNotFoundError(
            "Silver dataset not found. Run transform.py first."
        )

    return pd.read_csv(SILVER_FILE)


def validate_required_columns(df):
    """Check that essential columns exist."""

    required_columns = [
        "flight_date",
        "flight_iata",
        "airline_name",
        "departure_iata",
        "arrival_iata",
        "departure_scheduled",
        "arrival_scheduled",
        "route",
    ]

    missing_columns = [
        column
        for column in required_columns
        if column not in df.columns
    ]

    if missing_columns:
        raise ValueError(
            f"Missing required columns: {missing_columns}"
        )

    print("✓ Required columns passed")


def validate_row_count(df):
    """Check that the dataset contains records."""

    if df.empty:
        raise ValueError("Silver dataset contains no flight records.")

    print(f"✓ Row count passed: {len(df)} records")


def validate_duplicates(df):
    """Check for duplicate flight records."""

    duplicate_count = df.duplicated(
        subset=[
            "flight_date",
            "flight_iata",
            "departure_iata",
            "arrival_iata",
        ]
    ).sum()

    if duplicate_count > 0:
        raise ValueError(
            f"Found {duplicate_count} duplicate flight records."
        )

    print("✓ Duplicate check passed")


def validate_airport_codes(df):
    """Check for missing departure or arrival IATA codes."""

    missing_departure = df["departure_iata"].isna().sum()
    missing_arrival = df["arrival_iata"].isna().sum()

    print(
        f"Missing departure IATA codes: {missing_departure}"
    )

    print(
        f"Missing arrival IATA codes: {missing_arrival}"
    )


def run_validation():

    print("\nStarting Silver data validation...\n")

    df = load_silver_data()

    validate_required_columns(df)
    validate_row_count(df)
    validate_duplicates(df)
    validate_airport_codes(df)

    print("\n✓ Silver data validation completed successfully.\n")


if __name__ == "__main__":
    run_validation()