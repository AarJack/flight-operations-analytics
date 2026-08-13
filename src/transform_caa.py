from pathlib import Path

import pandas as pd


BRONZE_DIR = Path("data/bronze/caa")

SILVER_DIR = Path("data/silver/caa")
SILVER_DIR.mkdir(parents=True, exist_ok=True)

SILVER_FILE = SILVER_DIR / "caa_punctuality_cleaned.csv"


def transform_caa():
    print("Starting CAA transformation...\n")

    # Find all CAA Bronze CSV files
    bronze_files = sorted(
        BRONZE_DIR.glob("caa_punctuality_*.csv")
    )

    if not bronze_files:
        raise FileNotFoundError(
            "No CAA Bronze CSV files found"
        )

    print(f"CAA Bronze files found: {len(bronze_files)}")

    # Read and combine all monthly files
    dataframes = []

    for file in bronze_files:
        print(f"Reading: {file.name}")

        monthly_df = pd.read_csv(file)
        dataframes.append(monthly_df)

    df = pd.concat(
        dataframes,
        ignore_index=True
    )

    print(f"\nCombined Bronze rows: {len(df):,}")
    print(f"Bronze columns: {len(df.columns)}")

    # Convert dates
    df["run_date"] = pd.to_datetime(
        df["run_date"],
        dayfirst=True,
        errors="coerce"
    )

    df["reporting_period"] = pd.to_datetime(
        df["reporting_period"].astype("Int64").astype(str),
        format="%Y%m",
        errors="coerce"
    )

    # Create useful calendar columns
    df["year"] = df["reporting_period"].dt.year
    df["month_number"] = df["reporting_period"].dt.month
    df["month_name"] = df["reporting_period"].dt.month_name()

    # Standardise text columns
    text_columns = [
        "reporting_airport",
        "origin_destination_country",
        "origin_destination",
        "airline_name",
        "arrival_departure",
        "scheduled_charter",
    ]

    for column in text_columns:
        df[column] = (
            df[column]
            .astype("string")
            .str.strip()
        )

    # Create total flight volume
    df["total_flights"] = (
        df["number_flights_matched"].fillna(0)
        + df["actual_flights_unmatched"].fillna(0)
        + df["number_flights_cancelled"].fillna(0)
    )

    # Create on-time percentage
    df["on_time_percent"] = (
        df[
            "flights_more_than_15_minutes_early_percent"
        ].fillna(0)
        + df[
            "flights_15_minutes_early_to_1_minute_early_percent"
        ].fillna(0)
        + df[
            "flights_0_to_15_minutes_late_percent"
        ].fillna(0)
    ).round(6).clip(upper=100)

    # Remove exact duplicate records
    before = len(df)

    df = df.drop_duplicates()

    removed = before - len(df)

    print(f"Duplicate rows removed: {removed}")

    # Save Silver dataset
    df.to_csv(
        SILVER_FILE,
        index=False
    )

    print("\nCAA transformation completed successfully.")
    print(f"Silver file: {SILVER_FILE}")
    print(f"Rows: {len(df):,}")
    print(f"Columns: {len(df.columns)}")


if __name__ == "__main__":
    transform_caa()