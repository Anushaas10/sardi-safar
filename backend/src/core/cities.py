"""Look up our preset cities, saved in cities.json by spikes/make_cities.py."""

import json
from pathlib import Path

# Read once when the code loads, then reuse it for every request.
_CITIES = {
    city["id"]: city
    for city in json.loads((Path(__file__).parent / "cities.json").read_text(encoding="utf-8"))
}


def find_city(city_id):
    """Find one preset city.

    In: a city id such as "delhi".
    Out: {"id", "name", "lat", "lon"}, or None if we do not know the city.
    Why: the web page sends only the id; the backend needs the coordinates.
    """
    return _CITIES.get(city_id)
