from pathlib import Path

import pandas as pd


SILVER_FILE = Path(
    "data/silver/caa/caa_punctuality_cleaned.csv"
)


def validate_caa():
    print("Starting CAA Silver data validation...\n")

    df = pd.read_csv(SILVER_FILE)

    # 1. Required columns
    required_columns = [
        "reporting_period",
        "reporting_airport",
        "origin_destination",
        "airline_name",
        "arrival_departure",
        "number_flights_matched",
        "number_flights_cancelled",
        "average_delay_mins",
        "total_flights",
        "on_time_percent",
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

    # 2. Row count
    if len(df) == 0:
        raise ValueError("CAA Silver dataset contains no rows")

    print(f"✓ Row count passed: {len(df):,} records")

    # 3. Exact duplicates
    duplicate_count = df.duplicated().sum()

    if duplicate_count > 0:
        raise ValueError(
            f"Found {duplicate_count} duplicate rows"
        )

    print("✓ Duplicate check passed")

    # 4. Critical dimensions
    critical_columns = [
        "reporting_period",
        "reporting_airport",
        "origin_destination",
        "airline_name",
        "arrival_departure",
    ]

    for column in critical_columns:
        missing = df[column].isna().sum()

        print(f"Missing {column}: {missing:,}")

    # 5. Flight volumes cannot be negative
    if (df["total_flights"] < 0).any():
        raise ValueError(
            "Negative total_flights values detected"
        )

    print("✓ Flight volume check passed")

    # 6. Percentages must be sensible
    TOLERANCE = 0.00001

    invalid_on_time = (
        (df["on_time_percent"] < -TOLERANCE)
        | (df["on_time_percent"] > 100 + TOLERANCE)
    ).sum()

    if invalid_on_time > 0:
        raise ValueError(
            f"Found {invalid_on_time} invalid on-time percentages"
        )

    print("✓ Percentage range check passed")

    print("\n✓ CAA Silver data validation completed successfully.")


if __name__ == "__main__":
    validate_caa()