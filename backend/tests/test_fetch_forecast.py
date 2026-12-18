"""Tests for the forecast cache and its Lambda, using a fake database and weather."""

import time

import pytest

import forecast_cache
from handlers import fetch_forecast

EVENT = {"points": [{"lat": 28.6, "lon": 77.2}, {"lat": 32.2, "lon": 77.1}],
         "start_date": "2025-12-30", "days": 2, "mode": "replay"}


class FakeDynamoDB:
    """A tiny in-memory stand-in for DynamoDB."""

    def __init__(self):
        self.items = {}
        self.busy_replies = 0  # how many times to leave one key unanswered

    def batch_get_item(self, RequestItems):
        (table, request), = RequestItems.items()
        keys = [key["pk"] for key in request["Keys"]]
        assert len(keys) == len(set(keys)) <= 100, "DynamoDB rejects repeated or too many keys"
        skipped = []
        if self.busy_replies:
            self.busy_replies -= 1
            skipped = [keys.pop()]
        reply = {"Responses": {table: [self.items[k] for k in keys if k in self.items]}, "UnprocessedKeys": {}}
        if skipped:
            reply["UnprocessedKeys"] = {table: {"Keys": [{"pk": k} for k in skipped]}}
        return reply

    def Table(self, name):
        return self

    def batch_writer(self):
        return self

    def __enter__(self):
        return self

    def __exit__(self, *error):
        return False

    def put_item(self, Item):
        self.items[Item["pk"]] = Item


@pytest.fixture
def db(monkeypatch):
    """Use the fake database, and do not really wait between tries."""
    fake = FakeDynamoDB()
    monkeypatch.setenv("FORECAST_TABLE", "test-table")
    monkeypatch.setattr(forecast_cache, "dynamodb", fake)
    monkeypatch.setattr(forecast_cache.time, "sleep", lambda seconds: None)
    return fake


@pytest.fixture
def asked(monkeypatch):
    """Use fake weather, and record which points were requested."""
    calls = []

    def fake_fetch(points, first, last, mode):
        calls.append(points)
        return [{"elevation": p["lat"], "hourly": {"time": []}} for p in points]

    monkeypatch.setattr(fetch_forecast, "fetch_forecasts", fake_fetch)
    return calls


def test_first_run_fetches_and_second_run_reuses(db, asked):
    first = fetch_forecast.handler(EVENT, None)
    second = fetch_forecast.handler(EVENT, None)
    assert first["keys"] == second["keys"] == [
        "replay#28.60,77.20#2025-12-30#2026-01-01", "replay#32.20,77.10#2025-12-30#2026-01-01"]
    assert (first["from_cache"], second["from_cache"]) == (0, 2)
    assert len(asked) == 1


def test_each_key_holds_its_own_place(db, asked):
    keys = fetch_forecast.handler(EVENT, None)["keys"]
    saved = forecast_cache.read_forecasts(keys)
    assert [saved[key]["elevation"] for key in keys] == [28.6, 32.2]


def test_only_missing_points_are_fetched(db, asked):
    fetch_forecast.handler({**EVENT, "points": EVENT["points"][:1]}, None)
    fetch_forecast.handler(EVENT, None)
    assert asked[1] == EVENT["points"][1:]


def test_expired_items_are_fetched_again(db, asked):
    fetch_forecast.handler(EVENT, None)
    for item in db.items.values():
        item["expires_at"] = int(time.time()) - 1
    assert fetch_forecast.handler(EVENT, None)["from_cache"] == 0


def test_points_with_the_same_key_are_fetched_once(db, asked):
    twins = [{"lat": 28.601, "lon": 77.2}, {"lat": 28.602, "lon": 77.2}]
    result = fetch_forecast.handler({**EVENT, "points": twins}, None)
    assert len(result["keys"]) == 2 and len(asked[0]) == 1


def test_busy_database_is_asked_again(db, asked):
    keys = fetch_forecast.handler(EVENT, None)["keys"]
    db.busy_replies = 1
    assert set(forecast_cache.read_forecasts(keys)) == set(keys)


def test_database_that_stays_busy_is_an_error(db):
    db.busy_replies = 99
    with pytest.raises(RuntimeError, match="busy"):
        forecast_cache.read_forecasts(["a"])


def test_more_than_100_keys_are_split(db):
    assert forecast_cache.read_forecasts([str(n) for n in range(150)]) == {}


@pytest.mark.parametrize("mode, seconds", [("live", 3600), ("replay", 30 * 86400)])
def test_how_long_items_are_kept(db, mode, seconds):
    forecast_cache.save_forecasts({"k": {"elevation": 1.5}}, mode)
    assert db.items["k"]["expires_at"] == pytest.approx(time.time() + seconds, abs=5)
