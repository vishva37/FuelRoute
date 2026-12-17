
from pathlib import Path
import requests
import pandas as pd

BASE_DIR = Path(__file__).resolve().parents[2]
DATA_DIR = BASE_DIR / "data"

OVERPASS_URL = "https://overpass-api.de/api/interpreter"


def download_fuel_stations(state_name, state_code):

    query = f"""
    [out:json][timeout:120];
    area["ISO3166-2"="US-{state_code}"]
        ["boundary"="administrative"]->.region;
    nwr["amenity"="fuel"](area.region);
    out center;
    """

    print(f"Downloading fuel stations in {state_name}...")

    
    response = requests.get(
        OVERPASS_URL,
        params={"data": query},
        headers={
            "User-Agent": "FuelRoute-Assessment/1.0",
            "Accept": "application/json"
        },
        timeout=180
    )

    if not response.ok:
        print("API status:", response.status_code)
        print("API response:", response.text[:1000])


    response.raise_for_status()

    stations = []

    for item in response.json()["elements"]:

        tags = item.get("tags", {})
        location = item.get("center", item)

        latitude = location.get("lat")
        longitude = location.get("lon")

        if latitude is None or longitude is None:
            continue

        stations.append({
            "osm_id": item["id"],
            "osm_type": item["type"],
            "name": tags.get("name", ""),
            "brand": tags.get("brand", ""),
            "city": tags.get("addr:city", ""),
            "street": tags.get("addr:street", ""),
            "house_number": tags.get("addr:housenumber", ""),
            "state": state_code,
            "latitude": latitude,
            "longitude": longitude
        })

    df = pd.DataFrame(stations)

    if df.empty:
        raise RuntimeError("No fuel stations returned.")

    output = DATA_DIR / f"osm_stations_{state_code}.csv"

    df.to_csv(output, index=False)

    print(f"Downloaded stations: {len(df)}")
    print(f"Saved to: {output}")

    return df


if __name__ == "__main__":
    download_fuel_stations("Mississippi", "MS")
