"""Turn map coordinates into place names with Amazon Location Service."""

import os
from concurrent.futures import ThreadPoolExecutor

import boto3
from botocore.config import Config

# Official names that few travellers use -> the name on road signs.
COMMON_NAMES = {"Sahibzada Ajit Singh Nagar": "Mohali"}

places_client = boto3.client(
    "geo-places",
    region_name=os.environ.get("AWS_REGION", "ap-south-1"),
    config=Config(connect_timeout=3, read_timeout=5, retries={"total_max_attempts": 2}),
)


def name_place(point):
    """Find the district or town at one point.

    In: a dictionary with lat and lon.
    Out: a name such as "Ambala", or None if the lookup fails.
    Why: "near Ambala" helps a driver; coordinates do not. A missing name must
         never stop the whole trip, so errors only give None.
    """
    try:
        items = places_client.reverse_geocode(
            QueryPosition=[point["lon"], point["lat"]],
            MaxResults=1,
            IntendedUse="Storage",  # AWS requires this when we save the result
        )["ResultItems"]
        address = items[0]["Address"]
        name = address.get("SubRegion", {}).get("Name") or address.get("Locality")
        return COMMON_NAMES.get(name, name)
    except Exception as error:
        print("Place name lookup failed:", error)
        return None


def name_places(points):
    """Find the names for several points at the same time.

    In: a list of points. Out: a list of names in the same order.
    Why: asking one by one would make the traveller wait longer.
    """
    with ThreadPoolExecutor(max_workers=6) as pool:
        return list(pool.map(name_place, points))
