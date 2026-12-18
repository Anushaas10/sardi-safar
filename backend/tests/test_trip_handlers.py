"""Tests for the trip Lambdas, with AWS replaced by simple fakes."""

import json
import time
from datetime import datetime, timedelta

import pytest

from core.weather import IST
from handlers import get_trip, score_trip, start_trip

TOMORROW = (datetime.now(IST).date() + timedelta(days=1)).isoformat()


def body_of(reply):
    return json.loads(reply["body"])


# --- start_trip ---

@pytest.fixture
def started(monkeypatch):
    """Record what start_trip saves and starts."""
    log = []

    class FakeWorkflow:
        def start_execution(self, **request):
            log.append(("start", request))

    monkeypatch.setenv("STATE_MACHINE_ARN", "arn:test")
    monkeypatch.setattr(start_trip, "create_trip", lambda trip_id, trip: log.append(("save", trip_id)))
    monkeypatch.setattr(start_trip, "workflow_client", FakeWorkflow())
    return log


def test_good_request_is_saved_first_then_started(started):
    reply = start_trip.handler({"body": json.dumps(
        {"origin": "delhi", "destination": "manali", "start_date": TOMORROW, "days": 2})}, None)
    trip_id = body_of(reply)["trip_id"]
    assert reply["statusCode"] == 202
    assert started[0] == ("save", trip_id)
    assert started[1][1]["name"] == trip_id
    assert json.loads(started[1][1]["input"])["trip_id"] == trip_id


@pytest.mark.parametrize("body", [None, "", "not json", "[]", '{"origin": "delhi"}'])
def test_bad_request_starts_nothing(started, body):
    reply = start_trip.handler({"body": body}, None)
    assert reply["statusCode"] == 400 and body_of(reply)["error"]
    assert started == []


# --- get_trip ---

def ask(monkeypatch, item):
    """Call get_trip as if this item were in the database."""
    monkeypatch.setattr(get_trip, "load_trip", lambda trip_id: item)
    return get_trip.handler({"pathParameters": {"id": "t_1"}}, None)


def test_unknown_trip_is_404(monkeypatch):
    assert ask(monkeypatch, None)["statusCode"] == 404


def test_running_trip_has_no_result_yet(monkeypatch):
    item = {"status": "RUNNING", "created_at": time.time()}
    assert body_of(ask(monkeypatch, item)) == {"status": "RUNNING", "result": None, "error": None}


def test_stuck_trip_is_reported_as_failed(monkeypatch):
    item = {"status": "RUNNING", "created_at": time.time() - 600}
    assert body_of(ask(monkeypatch, item))["status"] == "FAILED"


def test_done_trip_includes_the_summary(monkeypatch):
    item = {"status": "DONE", "created_at": 1, "result": '{"best": null}', "summary": {"en": "Hi"}}
    assert body_of(ask(monkeypatch, item))["result"] == {"best": None, "summary": {"en": "Hi"}}


@pytest.mark.parametrize("cause, shown", [
    ('{"errorType": "ValueError", "errorMessage": "No driving route found"}', "No driving route found"),
    ('{"errorType": "ClientError", "errorMessage": "secret detail"}', get_trip.GENERAL_ERROR),
    ("plain text", get_trip.GENERAL_ERROR),
    (None, get_trip.GENERAL_ERROR),
])
def test_technical_errors_stay_private(monkeypatch, cause, shown):
    assert body_of(ask(monkeypatch, {"status": "FAILED", "created_at": 1, "error_cause": cause}))["error"] == shown


# --- score_trip ---

def scoring_event(count, mode="replay"):
    """A trip with this many points, split into batches of 10."""
    points = [{"km": n * 20, "lat": 28 + n / 10, "lon": 77.0} for n in range(count)]
    batches = [points[i:i + 10] for i in range(0, count, 10)]
    return {
        "trip_id": "t_1", "start_date": "2025-12-30", "days": 1, "avoid_night": False, "mode": mode,
        "route": {"origin_name": "Delhi", "destination_name": "Manali", "distance_km": 200,
                  "duration_h": 2, "batches": batches, "road": [[77.0, 28.0, 0]]},
        "forecasts": [{"keys": [f"k{p['km']}" for p in batch]} for batch in batches],
    }


@pytest.fixture
def scoring(monkeypatch):
    """Fake weather (fog at km 0 until 9 AM), fake names and a fake save."""
    saved = {}
    times = [f"2025-12-{day}T{hour:02d}:00" for day in (30, 31) for hour in range(24)]

    def forecast(key):
        foggy = [80 if key == "k0" and t < "2025-12-30T09" else 20000 for t in times]
        same = {name: [value] * 48 for name, value in
                {"temperature_2m": 15, "dew_point_2m": 2, "wind_speed_10m": 5, "snowfall": 0, "precipitation": 0}.items()}
        return {"elevation": 200, "hourly": {"time": times, "visibility": foggy, **same}}

    monkeypatch.setattr(score_trip, "read_forecasts", lambda keys, only_fresh: {k: forecast(k) for k in keys})
    monkeypatch.setattr(score_trip, "name_places", lambda points: [f"near {p['lat']:.1f}" for p in points])
    monkeypatch.setattr(score_trip, "save_result", lambda trip_id, result: saved.update(result))
    return saved


def test_score_trip_saves_everything_and_returns_only_facts(scoring):
    facts = score_trip.handler(scoring_event(12), None)
    assert facts["best"]["depart"] == "2025-12-30T10:00+05:30"
    assert set(facts) == {"trip", "best", "worst", "checklist"}
    assert set(scoring) == {"trip", "best", "grid", "strip", "worst", "checklist", "generated_at", "road"}


def test_names_go_to_the_right_places(scoring):
    score_trip.handler(scoring_event(12), None)
    assert {s["km"]: s["place"] for s in scoring["strip"] if s["place"]} == {
        0: "Delhi", 60: "near 28.3", 120: "near 28.6", 180: "near 28.9", 220: "Manali"}
    assert scoring["worst"][0]["place"] == "near 28.0"


def test_short_trip_names_only_the_two_cities(scoring):
    score_trip.handler(scoring_event(2), None)
    assert [s["place"] for s in scoring["strip"]] == ["Delhi", "Manali"]


def test_live_trip_in_the_past_has_no_best_time(scoring):
    assert score_trip.handler(scoring_event(2, mode="live"), None)["best"] is None


def test_missing_weather_is_an_error(scoring, monkeypatch):
    monkeypatch.setattr(score_trip, "read_forecasts", lambda keys, only_fresh: {})
    with pytest.raises(RuntimeError, match="missing"):
        score_trip.handler(scoring_event(2), None)
