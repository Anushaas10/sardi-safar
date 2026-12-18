"""Tests for place names, using a fake map service."""

import place_names

POINT = {"lat": 30.4, "lon": 76.8}


class FakePlaces:
    def __init__(self, address=None):
        self.address = address

    def reverse_geocode(self, **request):
        if self.address is None:
            raise RuntimeError("service is down")
        return {"ResultItems": [{"Address": self.address}]}


def name(monkeypatch, address):
    monkeypatch.setattr(place_names, "places_client", FakePlaces(address))
    return place_names.name_places([POINT])


def test_district_first_then_town(monkeypatch):
    assert name(monkeypatch, {"SubRegion": {"Name": "Ambala"}, "Locality": "Mullana"}) == ["Ambala"]
    assert name(monkeypatch, {"Locality": "Mullana"}) == ["Mullana"]


def test_long_official_name_becomes_the_common_one(monkeypatch):
    assert name(monkeypatch, {"SubRegion": {"Name": "Sahibzada Ajit Singh Nagar"}}) == ["Mohali"]


def test_failed_lookup_never_stops_the_trip(monkeypatch):
    assert name(monkeypatch, None) == [None]
