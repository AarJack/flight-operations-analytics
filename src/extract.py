import os
import json
from datetime import datetime

import requests
from dotenv import load_dotenv


# Load variables stored in the .env file
load_dotenv()

API_KEY = os.getenv("AVIATIONSTACK_API_KEY")
BASE_URL = "https://api.aviationstack.com/v1/flights"


def extract_flights():
    """Extract flight data from the Aviationstack API."""

    if not API_KEY:
        raise ValueError("AVIATIONSTACK_API_KEY was not found in .env")

    params = {
        "access_key": API_KEY,
        "limit": 100,
    }

    response = requests.get(
        BASE_URL,
        params=params,
        timeout=30,
    )

    response.raise_for_status()

    return response.json()


def save_bronze(data):
    """Save the raw API response to the Bronze layer."""

    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")

    filepath = f"data/bronze/flights_{timestamp}.json"

    with open(filepath, "w", encoding="utf-8") as file:
        json.dump(data, file, indent=4)

    print(f"Bronze data saved successfully: {filepath}")


if __name__ == "__main__":
    flight_data = extract_flights()
    save_bronze(flight_data)