import json
from pathlib import Path

import pandas as pd


BRONZE_PATH = Path("data/bronze")
SILVER_PATH = Path("data/silver")


def get_latest_bronze_file():
    """Find the most recently created Bronze flight file."""

    bronze_files = list(BRONZE_PATH.glob("flights_*.json"))

    if not bronze_files:
        raise FileNotFoundError("No Bronze flight files found.")

    latest_file = max(bronze_files, key=lambda file: file.stat().st_mtime)

    return latest_file


def load_bronze_data(filepath):
    """Load raw JSON data from the Bronze layer."""

    with open(filepath, "r", encoding="utf-8") as file:
        data = json.load(file)

    return data["data"]


def transform_flights(flights):
    """Transform nested flight JSON into a clean tabular dataset."""

    records = []

    for flight in flights:

        departure = flight.get("departure") or {}
        arrival = flight.get("arrival") or {}
        airline = flight.get("airline") or {}
        flight_info = flight.get("flight") or {}
        aircraft = flight.get("aircraft") or {}

        record = {
            # Flight
            "flight_date": flight.get("flight_date"),
            "flight_status": flight.get("flight_status"),
            "flight_number": flight_info.get("number"),
            "flight_iata": flight_info.get("iata"),
            "flight_icao": flight_info.get("icao"),

            # Airline
            "airline_name": airline.get("name"),
            "airline_iata": airline.get("iata"),
            "airline_icao": airline.get("icao"),

            # Departure
            "departure_airport": departure.get("airport"),
            "departure_iata": departure.get("iata"),
            "departure_icao": departure.get("icao"),
            "departure_timezone": departure.get("timezone"),
            "departure_terminal": departure.get("terminal"),
            "departure_gate": departure.get("gate"),
            "departure_scheduled": departure.get("scheduled"),
            "departure_estimated": departure.get("estimated"),
            "departure_actual": departure.get("actual"),
            "departure_delay": departure.get("delay"),

            # Arrival
            "arrival_airport": arrival.get("airport"),
            "arrival_iata": arrival.get("iata"),
            "arrival_icao": arrival.get("icao"),
            "arrival_timezone": arrival.get("timezone"),
            "arrival_terminal": arrival.get("terminal"),
            "arrival_gate": arrival.get("gate"),
            "arrival_baggage": arrival.get("baggage"),
            "arrival_scheduled": arrival.get("scheduled"),
            "arrival_estimated": arrival.get("estimated"),
            "arrival_actual": arrival.get("actual"),
            "arrival_delay": arrival.get("delay"),

            # Aircraft
            "aircraft_registration": aircraft.get("registration"),
            "aircraft_iata": aircraft.get("iata"),
            "aircraft_icao": aircraft.get("icao"),
            "aircraft_icao24": aircraft.get("icao24"),
        }

        records.append(record)

    df = pd.DataFrame(records)

    return df


def clean_flights(df):
    """Apply Silver-layer cleaning and standardisation."""

    # Convert flight date
    df["flight_date"] = pd.to_datetime(
        df["flight_date"],
        errors="coerce"
    )

    # Convert timestamps
    datetime_columns = [
        "departure_scheduled",
        "departure_estimated",
        "departure_actual",
        "arrival_scheduled",
        "arrival_estimated",
        "arrival_actual",
    ]

    for column in datetime_columns:
        df[column] = pd.to_datetime(
            df[column],
            errors="coerce",
            utc=True
        )

    # Convert delay fields to numeric values
    df["departure_delay"] = pd.to_numeric(
        df["departure_delay"],
        errors="coerce"
    )

    df["arrival_delay"] = pd.to_numeric(
        df["arrival_delay"],
        errors="coerce"
    )

    # Standardise IATA codes
    iata_columns = [
        "flight_iata",
        "airline_iata",
        "departure_iata",
        "arrival_iata",
    ]

    for column in iata_columns:
        df[column] = df[column].str.upper()

    # Create route
    df["route"] = (
        df["departure_iata"].fillna("UNKNOWN")
        + "-"
        + df["arrival_iata"].fillna("UNKNOWN")
    )

    # Remove duplicate flight records
    df = df.drop_duplicates(
        subset=[
            "flight_date",
            "flight_iata",
            "departure_iata",
            "arrival_iata",
        ]
    )

    return df


def save_silver(df):
    """Save cleaned flight data into the Silver layer."""

    SILVER_PATH.mkdir(parents=True, exist_ok=True)

    filepath = SILVER_PATH / "flights_cleaned.csv"

    df.to_csv(filepath, index=False)

    print(f"Silver data saved successfully: {filepath}")
    print(f"Rows: {len(df)}")
    print(f"Columns: {len(df.columns)}")


if __name__ == "__main__":

    latest_file = get_latest_bronze_file()

    print(f"Reading Bronze file: {latest_file}")

    flights = load_bronze_data(latest_file)

    df = transform_flights(flights)

    df = clean_flights(df)

    save_silver(df)