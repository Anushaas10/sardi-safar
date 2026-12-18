"""Tests for checking what the web page sends."""

from datetime import date

import pytest

from core.trip_request import check_trip

TODAY = date(2026, 12, 18)
LIVE = {"origin": "delhi", "destination": "manali", "start_date": "2026-12-20", "days": 3}
REPLAY = {"origin": "delhi", "destination": "manali", "replay_date": "2025-12-30", "mode": "replay"}


def test_defaults_are_filled_in():
    assert check_trip(LIVE, TODAY) == {**LIVE, "avoid_night": True, "lang": "en", "mode": "live"}


def test_replay_uses_the_past_day_as_start():
    trip = check_trip(REPLAY, TODAY)
    assert (trip["start_date"], trip["days"], trip["mode"]) == ("2025-12-30", 1, "replay")


@pytest.mark.parametrize("start", ["2026-12-18", "2027-01-02"])
def test_first_and_last_live_days_are_allowed(start):
    assert check_trip({**LIVE, "start_date": start}, TODAY)["start_date"] == start


@pytest.mark.parametrize("change, message", [
    ({"origin": "atlantis"}, "from the list"),
    ({"origin": None}, "from the list"),
    ({"origin": ["delhi"]}, "from the list"),
    ({"destination": "delhi"}, "different cities"),
    ({"days": 0}, "days"), ({"days": 6}, "days"), ({"days": "3"}, "days"), ({"days": True}, "days"),
    ({"avoid_night": "yes"}, "avoid_night"),
    ({"lang": "fr"}, "lang"),
    ({"mode": "magic"}, "mode"),
    ({"start_date": "2026-12-17"}, "start date"),
    ({"start_date": "2027-01-03"}, "start date"),
    ({"start_date": "tomorrow"}, "must be a date"),
    ({"start_date": None}, "must be a date"),
])
def test_wrong_input_gets_a_clear_message(change, message):
    with pytest.raises(ValueError, match=message):
        check_trip({**LIVE, **change}, TODAY)


@pytest.mark.parametrize("day, allowed", [
    ("2025-10-31", False), ("2025-11-01", True), ("2026-12-16", True), ("2026-12-17", False),
])
def test_replay_limits(day, allowed):
    if allowed:
        assert check_trip({**REPLAY, "replay_date": day}, TODAY)["start_date"] == day
    else:
        with pytest.raises(ValueError, match="replay date"):
            check_trip({**REPLAY, "replay_date": day}, TODAY)


@pytest.mark.parametrize("body", [None, [], "trip", 5])
def test_body_must_be_an_object(body):
    with pytest.raises(ValueError, match="JSON"):
        check_trip(body, TODAY)
