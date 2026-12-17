
import requests
from functools import lru_cache
from .geocoding import geocode_location

OSRM_URL = "https://router.project-osrm.org/route/v1/driving/"


@lru_cache(maxsize=256)
def get_route(start, finish):

    start_location = geocode_location(start)
    finish_location = geocode_location(finish)

    coordinates = (
        f"{start_location['longitude']},"
        f"{start_location['latitude']};"
        f"{finish_location['longitude']},"
        f"{finish_location['latitude']}"
    )

    params = {
        "overview": "full",
        "geometries": "geojson",
        "steps": "false"
    }

    response = requests.get(
        OSRM_URL + coordinates,
        params=params,
        timeout=30
    )

    response.raise_for_status()
    data = response.json()

    if data.get("code") != "Ok" or not data.get("routes"):
        raise ValueError("Unable to calculate route")

    route = data["routes"][0]

    distance_miles = route["distance"] / 1609.344
    duration_hours = route["duration"] / 3600

    return {
        "start": start_location,
        "finish": finish_location,
        "distance_miles": round(distance_miles, 2),
        "duration_hours": round(duration_hours, 2),
        "fuel_required_gallons": round(distance_miles / 10, 2),
        "geometry": route["geometry"]
    }
