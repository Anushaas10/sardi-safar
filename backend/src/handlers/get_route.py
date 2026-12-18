"""Workflow step 1: get the driving route and cut it into 20 km points."""

import os

import boto3
from botocore.config import Config

from core.cities import find_city
from core.geo import outline, sample_points

BATCH_SIZE = 10

# Created once, outside the handler, so later calls can reuse the connection.
routes_client = boto3.client(
    "geo-routes",
    region_name=os.environ.get("AWS_REGION", "ap-south-1"),
    config=Config(connect_timeout=5, read_timeout=15, retries={"total_max_attempts": 2}),
)


def fetch_route(origin, destination):
    """Ask Amazon Location Service for the road between two cities.

    In: two city dictionaries.
    Out: (line, distance in km, duration in hours). The line is [lon, lat] pairs.
    Why: the real road matters; a straight line would miss the foggy highway.
    """
    response = routes_client.calculate_routes(
        Origin=[origin["lon"], origin["lat"]],  # AWS wants longitude first
        Destination=[destination["lon"], destination["lat"]],
        TravelMode="Car",
        LegGeometryFormat="Simple",
    )
    if not response["Routes"]:
        raise ValueError(f"No driving route found from {origin['name']} to {destination['name']}")

    route = response["Routes"][0]
    line = [point for leg in route["Legs"] for point in leg["Geometry"]["LineString"]]
    return line, route["Summary"]["Distance"] / 1000, route["Summary"]["Duration"] / 3600


def split_into_batches(items, size=BATCH_SIZE):
    """Cut a list into groups.

    In: a list and the group size.
    Out: a list of smaller lists.
    Why: the workflow fetches the weather for several groups at the same time.
    """
    return [items[i:i + size] for i in range(0, len(items), size)]


def handler(event, context):
    """Build the route part of a trip.

    In: {"origin": "delhi", "destination": "manali", ...}.
    Out: city names, distance, duration, the points in batches of 10, and the
         road line for the map.
    Why: every later step needs to know where the road goes.
    """
    origin, destination = find_city(event["origin"]), find_city(event["destination"])
    if origin is None or destination is None:
        raise ValueError("Unknown origin or destination city")

    line, distance_km, duration_h = fetch_route(origin, destination)
    points = sample_points(line)
    print(f"{origin['name']} to {destination['name']}: {distance_km:.0f} km, {len(points)} points")

    return {
        "origin_name": origin["name"],
        "destination_name": destination["name"],
        "distance_km": round(distance_km),
        "duration_h": round(duration_h, 1),
        "batches": split_into_batches(points),
        "road": outline(line),  # only used to draw the map
    }
