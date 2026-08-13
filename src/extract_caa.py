from pathlib import Path

import requests
from bs4 import BeautifulSoup


CAA_BASE_URL = (
    "https://www.caa.co.uk/data-and-analysis/"
    "uk-aviation-market/flight-punctuality/"
    "uk-flight-punctuality-statistics"
)

BRONZE_DIR = Path("data/bronze/caa")
BRONZE_DIR.mkdir(parents=True, exist_ok=True)


def get_year_url(year: int) -> str:
    """Return the CAA punctuality statistics page for a year."""
    return f"{CAA_BASE_URL}/{year}/"


def find_caa_csv(month: str) -> str:
    """
    Find the CAA Full Analysis Arrival Departure CSV
    download link for a YYYYMM month.
    """

    year = int(month[:4])
    year_url = get_year_url(year)

    response = requests.get(year_url, timeout=30)
    response.raise_for_status()

    soup = BeautifulSoup(response.text, "html.parser")

    target_text = (
        f"{month} Punctuality Statistics "
        "Full Analysis Arrival Departure"
    )

    for link in soup.find_all("a", href=True):
        link_text = " ".join(link.stripped_strings)

        if target_text.lower() in link_text.lower():
            return requests.compat.urljoin(
                year_url,
                link["href"],
            )

    raise ValueError(
        f"Could not find CAA CSV for {month}"
    )


def download_caa_month(month: str) -> str:
    """
    Download one monthly CAA punctuality CSV
    into the Bronze layer.
    """

    output_file = (
        BRONZE_DIR / f"caa_punctuality_{month}.csv"
    )

    # Do not download files we already have
    if output_file.exists():
        print(f"SKIP: {month} already exists")
        return "skipped"

    print(f"Finding CAA data for {month}...")

    try:
        download_url = find_caa_csv(month)
    except ValueError:
        print(f"NOT AVAILABLE: {month}")
        return "not_available"

    print(f"Downloading {month}...")

    response = requests.get(download_url, timeout=60)
    response.raise_for_status()

    output_file.write_bytes(response.content)

    print(
        f"SAVED: {output_file} "
        f"({output_file.stat().st_size / 1024:.1f} KB)"
    )

    return "downloaded"


def generate_months(
    start_year: int,
    start_month: int,
    end_year: int,
    end_month: int,
) -> list[str]:
    """Generate YYYYMM values between two dates."""

    months = []

    year = start_year
    month = start_month

    while (year, month) <= (end_year, end_month):
        months.append(f"{year}{month:02d}")

        month += 1

        if month == 13:
            month = 1
            year += 1

    return months


def extract_caa_history():
    """
    Download all available CAA monthly punctuality
    files required by the project.
    """

    print("Starting CAA historical extraction...\n")

    months = generate_months(
        start_year=2025,
        start_month=1,
        end_year=2026,
        end_month=12,
    )

    downloaded = 0
    skipped = 0
    not_available = 0
    failed = 0

    for month in months:
        try:
            result = download_caa_month(month)

            if result == "downloaded":
                downloaded += 1
            elif result == "skipped":
                skipped += 1
            elif result == "not_available":
                not_available += 1

        except requests.RequestException as exc:
            print(f"FAILED: {month} - {exc}")
            failed += 1

    print("\nCAA historical extraction complete.")
    print(f"Downloaded: {downloaded}")
    print(f"Already existed: {skipped}")
    print(f"Not available: {not_available}")
    print(f"Failed: {failed}")


if __name__ == "__main__":
    extract_caa_history()