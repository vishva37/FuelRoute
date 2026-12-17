
import csv
import io
import requests
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry
import pandas as pd

from .fuel_loader import load_fuel_data, BASE_DIR

CENSUS_URL = (
    "https://geocoding.geo.census.gov"
    "/geocoder/locations/addressbatch"
)

OUTPUT_PATH = BASE_DIR / "data" / "stations_geocoded.csv"
UNMATCHED_PATH = BASE_DIR / "data" / "stations_unmatched.csv"

US_STATES = set("""
AL AK AZ AR CA CO CT DE FL GA HI ID IL IN IA KS KY
LA ME MD MA MI MN MS MO MT NE NV NH NJ NM NY NC ND
OH OK OR PA RI SC SD TN TX UT VT VA WA WV WI WY DC
""".split())


def prepare_stations():
    df = load_fuel_data().copy()

    df["state"] = df["state"].str.strip().str.upper()

    df = df[df["state"].isin(US_STATES)]
    df = df.dropna(subset=["address", "city", "station_id"])

    df = df.sort_values("retail_price")
    df = df.drop_duplicates(subset=["station_id"])
    df = df.reset_index(drop=True)

    df["batch_id"] = df.index.astype(str)

    print(f"Total stations to process: {len(df)}")

    results = []

    session = requests.Session()

    retry = Retry(
        total=3,
        backoff_factor=2,
        status_forcelist=[429, 500, 502, 503, 504],
        allowed_methods=["POST"]
    )

    session.mount(
        "https://",
        HTTPAdapter(max_retries=retry)
    )


    batch_size = 100

    for start in range(0, len(df), batch_size):
        batch = df.iloc[start:start + batch_size]

        buffer = io.StringIO()
        writer = csv.writer(buffer)

        for _, row in batch.iterrows():
            writer.writerow([
                row["batch_id"],
                row["address"],
                row["city"],
                row["state"],
                ""
            ])

        print(
            f"Processing stations {start + 1}"
            f" to {start + len(batch)}...",
            flush=True
        )

        response = session.post(
            CENSUS_URL,
            files={
                "addressFile": (
                    "stations.csv",
                    buffer.getvalue().encode("utf-8"),
                    "text/csv"
                )
            },
            data={
                "benchmark": "Public_AR_Current"
            },
            timeout=600
        )

        response.raise_for_status()

        matched = 0

        for row in csv.reader(io.StringIO(response.text)):
            if len(row) >= 6 and row[2] == "Match":
                try:
                    longitude, latitude = map(
                        float, row[5].split(",")
                    )

                    results.append({
                        "batch_id": row[0],
                        "latitude": latitude,
                        "longitude": longitude
                    })

                    matched += 1

                except ValueError:
                    continue

        print(f"Matched stations: {matched}")

    if not results:
        raise RuntimeError("No stations were geocoded.")

    coordinates = pd.DataFrame(results)

    final_df = df.merge(
        coordinates,
        on="batch_id",
        how="left"
    )

    matched_df = final_df.dropna(
        subset=["latitude", "longitude"]
    )

    unmatched_df = final_df[
        final_df["latitude"].isna()
    ]

    matched_df.to_csv(OUTPUT_PATH, index=False)
    unmatched_df.to_csv(UNMATCHED_PATH, index=False)

    print("\nGeocoding completed!")
    print(f"Successful stations: {len(matched_df)}")
    print(f"Unmatched stations: {len(unmatched_df)}")
    print(f"Saved to: {OUTPUT_PATH}")


if __name__ == "__main__":
    prepare_stations()
