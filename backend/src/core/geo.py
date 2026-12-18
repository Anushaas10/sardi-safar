"""Distances on the map: turn a long road line into one point every 20 km."""

from math import asin, cos, radians, sin, sqrt

EARTH_RADIUS_KM = 6371.0
STEP_KM = 20


def haversine_km(lat1, lon1, lat2, lon2):
    """Measure the distance between two places on a round Earth.

    In: latitude and longitude of both places, in degrees.
    Out: the distance in kilometres.
    Why: we add up these small distances to know how far along the road we are.
    """
    lat1, lon1, lat2, lon2 = map(radians, (lat1, lon1, lat2, lon2))
    a = sin((lat2 - lat1) / 2) ** 2 + cos(lat1) * cos(lat2) * sin((lon2 - lon1) / 2) ** 2
    return 2 * EARTH_RADIUS_KM * asin(sqrt(a))


def make_point(km, lat, lon):
    """Build one sample point.

    In: distance from the start, and the place.
    Out: a small dictionary, rounded so it stays short when stored or sent.
    Why: every other file expects points in this one shape.
    """
    return {"km": round(km, 1), "lat": round(lat, 5), "lon": round(lon, 5)}


def sample_points(line, step_km=STEP_KM):
    """Walk along the route and keep the start, a point every 20 km, and the end.

    In: the route as a list of [longitude, latitude] pairs (the order AWS uses).
    Out: a list of points like {"km": 20.0, "lat": 28.8, "lon": 77.1}.
    Why: checking the weather at thousands of road points would be slow and wasteful.
    """
    if not line:
        raise ValueError("The route has no points")

    start_lon, start_lat = line[0]
    points = [make_point(0, start_lat, start_lon)]
    travelled = 0.0
    next_mark = step_km

    for (lon1, lat1), (lon2, lat2) in zip(line, line[1:]):
        piece = haversine_km(lat1, lon1, lat2, lon2)
        # One long straight piece of road can contain several 20 km marks.
        while piece > 0 and travelled + piece >= next_mark:
            part = (next_mark - travelled) / piece
            points.append(make_point(next_mark, lat1 + (lat2 - lat1) * part, lon1 + (lon2 - lon1) * part))
            next_mark += step_km
        travelled += piece

    # Add the end, unless the last 20 km mark is already there.
    if travelled - points[-1]["km"] > 0.1:
        end_lon, end_lat = line[-1]
        points.append(make_point(travelled, end_lat, end_lon))
    return points
