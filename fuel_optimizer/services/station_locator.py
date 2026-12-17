
from pathlib import Path
from functools import lru_cache

import pandas as pd
from shapely.geometry import LineString, Point
from shapely.ops import transform
from pyproj import CRS, Transformer

BASE_DIR = Path(__file__).resolve().parents[2]
DATA_DIR = BASE_DIR / "data"

METERS_PER_MILE = 1609.344


@lru_cache(maxsize=1)
def load_stations():

    df = pd.read_csv(
        DATA_DIR / "stations_geocoded.csv"
    )

    for column in [
        "latitude", "longitude", "retail_price"
    ]:
        df[column] = pd.to_numeric(
            df[column], errors="coerce"
        )

    df = df.dropna(
        subset=[
            "latitude",
            "longitude",
            "retail_price"
        ]
    )

    df = df[
        (df["retail_price"] > 0)
        & df["latitude"].between(-90, 90)
        & df["longitude"].between(-180, 180)
    ]

    df = df.drop_duplicates(
        subset=["station_id"]
    )

    return df


def find_nearby_stations(route, max_detour_miles=5):

    coordinates = route["geometry"]["coordinates"]

    if len(coordinates) < 2:
        return []

    route_line = LineString(coordinates)

    center = route_line.centroid

    local_crs = CRS.from_proj4(
        f"+proj=aeqd +lat_0={center.y} "
        f"+lon_0={center.x} "
        "+datum=WGS84 +units=m +no_defs"
    )

    transformer = Transformer.from_crs(
        "EPSG:4326",
        local_crs,
        always_xy=True
    )

    projected_route = transform(
        transformer.transform,
        route_line
    )

    if projected_route.length == 0:
        return []

    total_distance = route["distance_miles"]

    stations = load_stations()

    nearby_stations = []

    for _, station in stations.iterrows():

        point = Point(
            station["longitude"],
            station["latitude"]
        )

        projected_point = transform(
            transformer.transform,
            point
        )

        detour_miles = (
            projected_route.distance(projected_point)
            / METERS_PER_MILE
        )

        if detour_miles > max_detour_miles:
            continue

        position = projected_route.project(
            projected_point
        )

        distance_along_route = (
            position / projected_route.length
        ) * total_distance

        nearby_stations.append({
            "station_id": str(station["station_id"]),
            "station_name": str(station["station_name"]),
            "address": str(station["address"]),
            "city": str(station["city"]),
            "state": str(station["state"]),
            "latitude": float(station["latitude"]),
            "longitude": float(station["longitude"]),
            "price_per_gallon": round(
                float(station["retail_price"]), 3
            ),
            "distance_along_route": round(
                distance_along_route, 2
            ),
            "distance_from_route": round(
                detour_miles, 2
            )
        })

    nearby_stations.sort(
        key=lambda station:
        station["distance_along_route"]
    )

    return nearby_stations
