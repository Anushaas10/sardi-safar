"""Spike: look up our preset cities once and save their coordinates.

Run from the project folder:  python spikes/make_cities.py
Writes the same list to backend/src/core/cities.json and frontend/cities.json.
"""

import json
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import boto3
from botocore.config import Config

REGION = "ap-south-1"
PROJECT = Path(__file__).resolve().parent.parent
OUTPUT_FILES = [PROJECT / "backend/src/core/cities.json", PROJECT / "frontend/cities.json"]
FAST_FAIL = Config(connect_timeout=5, read_timeout=20, retries={"total_max_attempts": 3})

# City name -> state. The state stops us matching a same-named place elsewhere.
CITIES = {
    "Delhi": "Delhi",
    "Chandigarh": "Chandigarh",
    "Ambala": "Haryana",
    "Ludhiana": "Punjab",
    "Jalandhar": "Punjab",
    "Amritsar": "Punjab",
    "Jammu": "Jammu and Kashmir",
    "Lucknow": "Uttar Pradesh",
    "Agra": "Uttar Pradesh",
    "Jaipur": "Rajasthan",
    "Dehradun": "Uttarakhand",
    "Haridwar": "Uttarakhand",
    "Mussoorie": "Uttarakhand",
    "Nainital": "Uttarakhand",
    "Shimla": "Himachal Pradesh",
    "Kufri": "Himachal Pradesh",
    "Manali": "Himachal Pradesh",
    "Solang Valley": "Himachal Pradesh",
    "Dharamshala": "Himachal Pradesh",
    "Srinagar": "Jammu and Kashmir",
    "Gulmarg": "Jammu and Kashmir",
    # Added on Saturday: more of the fog belt, and more hill towns.
    "Patiala": "Punjab",
    "Bathinda": "Punjab",
    "Pathankot": "Punjab",
    "Karnal": "Haryana",
    "Hisar": "Haryana",
    "Rohtak": "Haryana",
    "Meerut": "Uttar Pradesh",
    "Moradabad": "Uttar Pradesh",
    "Bareilly": "Uttar Pradesh",
    "Kanpur": "Uttar Pradesh",
    "Prayagraj": "Uttar Pradesh",
    "Varanasi": "Uttar Pradesh",
    "Gorakhpur": "Uttar Pradesh",
    "Patna": "Bihar",
    "Rishikesh": "Uttarakhand",
    "Haldwani": "Uttarakhand",
    "Almora": "Uttarakhand",
    "Joshimath": "Uttarakhand",
    "Auli": "Uttarakhand",
    "Kasauli": "Himachal Pradesh",
    "Narkanda": "Himachal Pradesh",
    "Mandi": "Himachal Pradesh",
    "Kullu": "Himachal Pradesh",
    "Kasol": "Himachal Pradesh",
    "Dalhousie": "Himachal Pradesh",
    "Katra": "Jammu and Kashmir",
    "Pahalgam": "Jammu and Kashmir",
}

# The page lists these under "Hills", and every other city under "Plains".
HILLS = {
    "Mussoorie", "Nainital", "Shimla", "Kufri", "Manali", "Solang Valley", "Dharamshala",
    "Srinagar", "Gulmarg", "Almora", "Joshimath", "Auli", "Kasauli", "Narkanda", "Mandi",
    "Kullu", "Kasol", "Dalhousie", "Katra", "Pahalgam",
}

# Places AWS gets wrong without a hint: search close to this other city.
SEARCH_NEAR = {"Solang Valley": "Manali", "Kasol": "Kullu"}

client = boto3.client("geo-places", region_name=REGION, config=FAST_FAIL)


def geocode(name, near=None):
    """Ask AWS for the best match for one city.

    In: a city name from CITIES, and optionally a [lon, lat] to search close to.
    Out: the best match, or None if AWS found nothing.
    Why: both the cities and the "search near" hints need this same call.
    """
    request = {
        "QueryText": f"{name}, {CITIES[name]}, India",
        "MaxResults": 1,
        "Filter": {"IncludeCountries": ["IND"]},
        "IntendedUse": "Storage",  # AWS requires this when we save the result
    }
    if near:
        request["BiasPosition"] = near
    items = client.geocode(**request)["ResultItems"]
    return items[0] if items else None


def look_up(name):
    """Find one city.

    In: a city name.
    Out: a dictionary with the saved city and the label AWS matched.
         "city" is None if the match is missing or looks like another place.
    Why: a wrong match can still score highly, so we check the name ourselves.
    """
    near = geocode(SEARCH_NEAR[name])["Position"] if name in SEARCH_NEAR else None
    best = geocode(name, near)
    label = best["Title"] if best else "NOT FOUND"
    if name.lower() not in label.lower():
        return {"name": name, "city": None, "label": label}
    lon, lat = best["Position"]
    city = {
        "id": name.lower().replace(" ", "-"),
        "name": name,
        "area": "hills" if name in HILLS else "plains",
        "lat": round(lat, 5),
        "lon": round(lon, 5),
    }
    return {"name": name, "city": city, "label": label}


def main():
    """Look up every city, print the matches, and save only if all were found."""
    with ThreadPoolExecutor(max_workers=4) as pool:
        results = list(pool.map(look_up, CITIES))

    for result in results:
        city = result["city"] or {"lat": "-", "lon": "-"}
        print(f"{result['name']:<14} {city['lat']:<9} {city['lon']:<9} {result['label']}")

    missing = [result["name"] for result in results if result["city"] is None]
    if missing:
        print("Nothing saved. Wrong or missing:", ", ".join(missing))
        return 1

    text = json.dumps([result["city"] for result in results], indent=2, ensure_ascii=False) + "\n"
    for path in OUTPUT_FILES:
        path.write_text(text, encoding="utf-8")
        print("Saved", len(results), "cities to", path.relative_to(PROJECT))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
