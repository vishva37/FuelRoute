
import requests
import time
from functools import lru_cache
from threading import Lock

GEOCODING_URL = "https://nominatim.openstreetmap.org/search"

HEADERS = {
    "User-Agent": "FuelRoute-Spotter-Assessment/1.0"
}

_request_lock = Lock()
_last_request = 0.0


@lru_cache(maxsize=1024)
def geocode_location(location):
    global _last_request

    params = {
        "q": location,
        "format": "json",
        "countrycodes": "us",
        "limit": 1
    }

    with _request_lock:
        delay = 1.1 - (time.monotonic() - _last_request)

        if delay > 0:
            time.sleep(delay)

        try:
            response = requests.get(
                GEOCODING_URL,
                params=params,
                headers=HEADERS,
                timeout=15
            )
        finally:
            _last_request = time.monotonic()

    response.raise_for_status()
    data = response.json()

    if not data:
        raise ValueError(
            f"Location not found in USA: {location}"
        )

    return {
        "latitude": float(data[0]["lat"]),
        "longitude": float(data[0]["lon"]),
        "display_name": data[0]["display_name"]
    }
