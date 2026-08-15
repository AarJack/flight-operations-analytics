import pandas as pd
from sqlalchemy import text

from load import create_database_engine


# ---------------------------------------------------------
# Configuration
# ---------------------------------------------------------

AIRPORTS_URL = (
    "https://davidmegginson.github.io/"
    "ourairports-data/airports.csv"
)


# CAA reporting airport name -> IATA code
CAA_AIRPORT_IATA = {
    "ABERDEEN": "ABZ",
    "BELFAST CITY (GEORGE BEST)": "BHD",
    "BELFAST INTERNATIONAL": "BFS",
    "BIRMINGHAM": "BHX",
    "BOURNEMOUTH": "BOH",
    "BRISTOL": "BRS",
    "CARDIFF WALES": "CWL",
    "EAST MIDLANDS INTERNATIONAL": "EMA",
    "EDINBURGH": "EDI",
    "EXETER": "EXT",
    "GATWICK": "LGW",
    "GLASGOW": "GLA",
    "HEATHROW": "LHR",
    "ISLE OF MAN": "IOM",
    "JERSEY": "JER",
    "LEEDS BRADFORD": "LBA",
    "LIVERPOOL (JOHN LENNON)": "LPL",
    "LONDON CITY": "LCY",
    "LUTON": "LTN",
    "MANCHESTER": "MAN",
    "NEWCASTLE": "NCL",
    "SOUTHAMPTON": "SOU",
    "SOUTHEND": "SEN",
    "STANSTED": "STN",
    "TEESSIDE INTERNATIONAL AIRPORT": "MME",
}


COUNTRY_NAMES = {
    "GB": "United Kingdom",
    "IM": "Isle of Man",
    "JE": "Jersey",
}


# ---------------------------------------------------------
# Download airport reference data
# ---------------------------------------------------------

def download_airport_reference():
    """Download global airport reference data from OurAirports."""

    print("\nDownloading global airport reference data...")

    airports = pd.read_csv(AIRPORTS_URL)

    print(f"Downloaded {len(airports):,} airports.")

    return airports


# ---------------------------------------------------------
# Match CAA airports
# ---------------------------------------------------------

def match_caa_airports(airports):
    """Match the CAA reporting airports to OurAirports by IATA."""

    iata_codes = list(CAA_AIRPORT_IATA.values())

    matched = airports[
        airports["iata_code"].isin(iata_codes)
    ].copy()

    matched = matched[
        [
            "iata_code",
            "name",
            "municipality",
            "iso_country",
            "latitude_deg",
            "longitude_deg",
        ]
    ]

    # Remove duplicate IATA records if the source ever contains them
    matched = matched.drop_duplicates(
        subset=["iata_code"],
        keep="first",
    )

    return matched


# ---------------------------------------------------------
# Validate matches
# ---------------------------------------------------------

def validate_matches(matched):
    """Ensure every CAA reporting airport has been matched."""

    expected_codes = set(CAA_AIRPORT_IATA.values())
    matched_codes = set(matched["iata_code"].dropna())

    missing = sorted(expected_codes - matched_codes)

    print(
        f"\nMatched {len(matched_codes)} "
        f"of {len(expected_codes)} CAA airports."
    )

    if missing:
        print("\nERROR: Missing airport matches:")
        for code in missing:
            print(f" - {code}")

        raise ValueError(
            "Not all CAA airports were matched. "
            "Database update cancelled."
        )

    print("All 25 CAA airports matched successfully.")


# ---------------------------------------------------------
# Prepare enrichment records
# ---------------------------------------------------------

def prepare_airport_records(matched):
    """Convert matched airport data into database-ready records."""

    iata_to_caa_name = {
        iata: caa_name
        for caa_name, iata in CAA_AIRPORT_IATA.items()
    }

    records = []

    for _, row in matched.iterrows():

        iso_country = row["iso_country"]

        records.append(
            {
                "reporting_airport":
                    iata_to_caa_name[row["iata_code"]],

                "airport_iata":
                    row["iata_code"],

                "city":
                    row["municipality"],

                "country":
                    COUNTRY_NAMES.get(
                        iso_country,
                        iso_country,
                    ),

                "latitude":
                    row["latitude_deg"],

                "longitude":
                    row["longitude_deg"],

                "is_uk_airport":
                    iso_country == "GB",
            }
        )

    return records


# ---------------------------------------------------------
# Update PostgreSQL
# ---------------------------------------------------------

def update_caa_airports(engine, records):
    """Update gold.dim_caa_airport with airport attributes."""

    update_sql = text(
        """
        UPDATE gold.dim_caa_airport
        SET
            airport_iata = :airport_iata,
            city = :city,
            country = :country,
            latitude = :latitude,
            longitude = :longitude,
            is_uk_airport = :is_uk_airport
        WHERE reporting_airport = :reporting_airport;
        """
    )

    updated = 0

    with engine.begin() as connection:

        for record in records:

            result = connection.execute(
                update_sql,
                record,
            )

            updated += result.rowcount

    print(
        f"\nUpdated {updated} airports "
        "in gold.dim_caa_airport."
    )

    if updated != len(CAA_AIRPORT_IATA):
        raise ValueError(
            f"Expected to update "
            f"{len(CAA_AIRPORT_IATA)} airports "
            f"but updated {updated}."
        )


# ---------------------------------------------------------
# Main
# ---------------------------------------------------------

def main():

    print("\nCAA Airport Enrichment")
    print("----------------------")

    # Download reference dataset
    airports = download_airport_reference()

    # Match CAA airports
    matched = match_caa_airports(airports)

    # Validate before touching PostgreSQL
    validate_matches(matched)

    # Show what will be loaded
    print("\nMatched airport reference data:\n")

    print(
        matched
        .sort_values("iata_code")
        .to_string(index=False)
    )

    # Prepare database records
    records = prepare_airport_records(matched)

    # Connect to PostgreSQL
    print("\nConnecting to PostgreSQL...")

    engine = create_database_engine()

    # Update dimension
    update_caa_airports(
        engine,
        records,
    )

    print("\nAirport enrichment completed successfully.\n")


if __name__ == "__main__":
    main()