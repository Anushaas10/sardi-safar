"""Spike: can Amazon Location Service give us the driving route Delhi to Manali?

Run from the project folder:  python spikes/check_route.py
"""

import boto3
from botocore.config import Config

REGION = "ap-south-1"
FAST_FAIL = Config(connect_timeout=5, read_timeout=30, retries={"total_max_attempts": 2})


def find_place(client, text):
    """Turn a place name into coordinates.

    In: a geo-places client and a place name.
    Out: [longitude, latitude]. Note the order: AWS puts longitude first.
    Why: we never type coordinates from memory.
    """
    response = client.geocode(QueryText=text, MaxResults=1, Filter={"IncludeCountries": ["IND"]})
    return response["ResultItems"][0]["Position"]


def main():
    """Ask for the route and print its distance, duration and number of points."""
    places = boto3.client("geo-places", region_name=REGION, config=FAST_FAIL)
    routes = boto3.client("geo-routes", region_name=REGION, config=FAST_FAIL)

    response = routes.calculate_routes(
        Origin=find_place(places, "Delhi, India"),
        Destination=find_place(places, "Manali, Himachal Pradesh, India"),
        TravelMode="Car",
        LegGeometryFormat="Simple",
    )
    route = response["Routes"][0]

    # A route can have several legs, so we join all their points together.
    points = []
    for leg in route["Legs"]:
        points.extend(leg["Geometry"]["LineString"])

    print("Distance:", round(route["Summary"]["Distance"] / 1000, 1), "km")
    print("Duration:", round(route["Summary"]["Duration"] / 3600, 1), "hours")
    print("Legs:", len(route["Legs"]), " Points on the line:", len(points))
    print("First point [lon, lat]:", points[0], " Last point:", points[-1])


if __name__ == "__main__":
    main()
