
from pathlib import Path
import re
import pandas as pd
from rapidfuzz import fuzz

BASE_DIR = Path(__file__).resolve().parents[2]
DATA_DIR = BASE_DIR / "data"


def normalize(value):
    return re.sub(
        r"[^a-z0-9]+", " ", str(value).lower()
    ).strip()


def match_stations(state_code="MS"):

    unmatched = pd.read_csv(
        DATA_DIR / "stations_unmatched.csv"
    )

    osm = pd.read_csv(
        DATA_DIR / f"osm_stations_{state_code}.csv"
    ).fillna("")

    unmatched = unmatched[
        unmatched["state"] == state_code
    ]

    osm["normalized_city"] = osm["city"].apply(
        normalize
    )

    recovered = []

    for _, station in unmatched.iterrows():

        name = normalize(station["station_name"])
        city = normalize(station["city"])

        if not name or not city or city == "nan":
            continue

        candidates = osm[
            osm["normalized_city"] == city
        ]

        matches = []

        for _, candidate in candidates.iterrows():

            osm_name = normalize(candidate["name"])

            if not osm_name:
                continue

            score = fuzz.ratio(name, osm_name)

            if score >= 90:
                matches.append((score, candidate))

        matches.sort(
            key=lambda item: item[0],
            reverse=True
        )

        if not matches:
            continue

        if len(matches) > 1:
            if matches[0][0] - matches[1][0] < 10:
                continue

        score, best = matches[0]

        record = station.to_dict()

        record["latitude"] = best["latitude"]
        record["longitude"] = best["longitude"]
        record["match_score"] = score
        record["coordinate_source"] = "OSM"
        record["osm_id"] = best["osm_id"]
        record["osm_type"] = best["osm_type"]
        record["matched_name"] = best["name"]

        recovered.append(record)

    output = DATA_DIR / f"recovered_{state_code}.csv"

    result = pd.DataFrame(
        recovered,
        columns=list(unmatched.columns) + [
            "match_score",
            "coordinate_source",
            "osm_id",
            "osm_type",
            "matched_name"
        ]
    )

    result.to_csv(output, index=False)

    print("Station matching completed!")
    print(f"State: {state_code}")
    print(f"Unmatched stations checked: {len(unmatched)}")
    print(f"Candidate matches recovered: {len(result)}")
    print(f"Saved to: {output}")


if __name__ == "__main__":
    match_stations("MS")
