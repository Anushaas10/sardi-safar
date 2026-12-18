"""Tests for the route function, using a fake map service (no AWS calls)."""

import pytest

from handlers import get_route


class FakeRoutes:
    """Stands in for Amazon Location Service and remembers what it was asked."""

    def __init__(self, routes):
        self.routes = routes
        self.asked = None

    def calculate_routes(self, **request):
        self.asked = request
        return {"Routes": self.routes}


# About 333 km straight north, split over two legs, taking 5.5 hours.
ROUTE = {
    "Legs": [
        {"Geometry": {"LineString": [[77.0, 28.0], [77.0, 29.0]]}},
        {"Geometry": {"LineString": [[77.0, 29.0], [77.0, 31.0]]}},
    ],
    "Summary": {"Distance": 333600, "Duration": 19800},
}


def test_route_is_cut_into_batches_of_ten(monkeypatch):
    monkeypatch.setattr(get_route, "routes_client", FakeRoutes([ROUTE]))
    result = get_route.handler({"origin": "delhi", "destination": "manali"}, None)

    assert (result["origin_name"], result["destination_name"]) == ("Delhi", "Manali")
    assert (result["distance_km"], result["duration_h"]) == (334, 5.5)
    assert [len(batch) for batch in result["batches"]] == [10, 8]
    assert result["road"][0][:2] == [77.0, 28.0] and result["road"][-1][:2] == [77.0, 31.0]
    km = [point["km"] for batch in result["batches"] for point in batch]
    assert km[0] == 0 and km == sorted(km)  # nothing lost or out of order


def test_longitude_is_sent_first(monkeypatch):
    fake = FakeRoutes([ROUTE])
    monkeypatch.setattr(get_route, "routes_client", fake)
    get_route.handler({"origin": "delhi", "destination": "manali"}, None)
    lon, lat = fake.asked["Origin"]
    assert 77 < lon < 78 and 28 < lat < 29


def test_no_route_gives_a_clear_error(monkeypatch):
    monkeypatch.setattr(get_route, "routes_client", FakeRoutes([]))
    with pytest.raises(ValueError, match="No driving route found from Delhi to Manali"):
        get_route.handler({"origin": "delhi", "destination": "manali"}, None)


def test_unknown_city_is_an_error():
    with pytest.raises(ValueError, match="Unknown"):
        get_route.handler({"origin": "delhi", "destination": "atlantis"}, None)
