from pathlib import Path

import pandas as pd
from sqlalchemy import create_engine


SILVER_FILE = Path(
    "data/silver/caa/caa_punctuality_cleaned.csv"
)

DATABASE_URL = "postgresql://aaronjack@localhost:5432/flight_analytics"


def load_caa():
    print("Starting CAA PostgreSQL load...\n")

    # Read validated Silver data
    df = pd.read_csv(SILVER_FILE)

    print(f"Silver rows: {len(df):,}")
    print(f"Silver columns: {len(df.columns)}")

    # Connect to PostgreSQL
    engine = create_engine(DATABASE_URL)

    print("Connected to PostgreSQL.")

    # Load into staging schema
    df.to_sql(
        name="caa_punctuality",
        con=engine,
        schema="staging",
        if_exists="replace",
        index=False,
        method="multi",
        chunksize=1000,
    )

    print("\nCAA PostgreSQL load completed successfully.")
    print("Table: staging.caa_punctuality")
    print(f"Rows loaded: {len(df):,}")


if __name__ == "__main__":
    load_caa()