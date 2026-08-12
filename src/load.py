import os
from pathlib import Path

import pandas as pd
from dotenv import load_dotenv
from sqlalchemy import create_engine, text


load_dotenv()

SILVER_FILE = Path("data/silver/flights_cleaned.csv")

DB_NAME = os.getenv("DB_NAME")
DB_USER = os.getenv("DB_USER")
DB_HOST = os.getenv("DB_HOST")
DB_PORT = os.getenv("DB_PORT")


def create_database_engine():
    """Create a connection to the PostgreSQL database."""

    connection_string = (
        f"postgresql+psycopg2://{DB_USER}@"
        f"{DB_HOST}:{DB_PORT}/{DB_NAME}"
    )

    return create_engine(connection_string)


def load_silver_data():
    """Read validated Silver flight data."""

    if not SILVER_FILE.exists():
        raise FileNotFoundError(
            "Silver dataset not found. Run transform.py first."
        )

    return pd.read_csv(SILVER_FILE)


def create_staging_schema(engine):
    """Create the staging schema if it does not already exist."""

    with engine.begin() as connection:
        connection.execute(
            text("CREATE SCHEMA IF NOT EXISTS staging;")
        )


def load_to_staging(df, engine):
    """Load Silver flight data into PostgreSQL staging."""

    df.to_sql(
        name="flights",
        con=engine,
        schema="staging",
        if_exists="replace",
        index=False,
    )

    print(
        f"Successfully loaded {len(df)} rows "
        "into staging.flights"
    )


if __name__ == "__main__":

    print("\nLoading Silver data into PostgreSQL...\n")

    engine = create_database_engine()

    df = load_silver_data()

    create_staging_schema(engine)

    load_to_staging(df, engine)

    print("\nPostgreSQL staging load completed successfully.\n")