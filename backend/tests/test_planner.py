"""Tests for departure options, scoring and the final plan."""

from datetime import date, datetime, timedelta

import pytest

from core.planner import (
    arrival_hour, best_option, departure_options, drives_at_night, format_hours, hours_around, label_for, plan_trip,
)

DAY = date(2026, 12, 29)
POINTS = [{"km": km, "lat": 28 + km / 100, "lon": 77.0} for km in (0, 20, 40)]


def at(hour, minute=0, day=29):
    """Shortcut for a time on one December day."""
    return datetime(2026, 12, day, hour, minute)


def forecast(days=3, changes=None, elevation=200):
    """Make a clear forecast. changes = {"2026-12-29T06:00": {"visibility": 100}}."""
    clear = {"visibility": 20000, "temperature_2m": 15, "dew_point_2m": 2, "wind_speed_10m": 5,
             "snowfall": 0, "precipitation": 0}
    times = [(datetime(2026, 12, 29) + timedelta(hours=h)).strftime("%Y-%m-%dT%H:%M") for h in range(24 * days)]
    rows = [{**clear, **(changes or {}).get(t, {})} for t in times]
    return {"elevation": elevation, "hourly": {"time": times, **{name: [r[name] for r in rows] for name in clear}}}


def plan(forecasts, days=1, avoid_night=False, duration_h=2, **extra):
    """Run plan_trip with short defaults."""
    return plan_trip(POINTS, forecasts, duration_h, DAY, days, avoid_night, **extra)


def slots(result):
    """All departure hours shown in the grid, in order."""
    return [slot["hour"] for day in result["grid"] for slot in day["slots"]]


def test_departures_every_two_hours_on_each_day():
    options = departure_options(DAY, 2)
    assert [o.hour for o in options[:10]] == [4, 6, 8, 10, 12, 14, 16, 18, 20, 22]
    assert len(options) == 20 and options[10] == at(4, day=30)


@pytest.mark.parametrize("depart, arrive, expected", [
    (at(4), at(8), True),                 # starts before 05:00
    (at(5), at(22), False),               # exactly on both edges is allowed
    (at(6), at(22, 1), True),             # one minute too late
    (at(22), at(23), True),
    (at(6), at(6, day=30), True),         # drives through a whole night
])
def test_night_driving(depart, arrive, expected):
    assert drives_at_night(depart, arrive) == expected


def test_arrival_is_rounded_to_the_nearest_hour():
    assert arrival_hour(at(6), 0, 100, 5) == at(6)
    assert arrival_hour(at(6), 50, 100, 5) == at(9)    # 08:30 rounds up
    assert arrival_hour(at(6), 49, 100, 5) == at(8)    # 08:27 rounds down
    assert arrival_hour(at(22), 100, 100, 5) == at(3, day=30)


@pytest.mark.parametrize("levels, label", [([0, 1], "Safe"), ([1, 2], "Careful"), ([0, 3, 2], "Avoid")])
def test_labels(levels, label):
    assert label_for(levels) == label


def test_score_adds_weight_times_20_for_every_point():
    # Leaving at 06:00 for 2 hours reaches the points at 06:00, 07:00 and 08:00.
    result = plan([
        forecast(changes={"2026-12-29T06:00": {"visibility": 100}}),  # level 3: 10 x 20
        forecast(changes={"2026-12-29T07:00": {"visibility": 300}}),  # level 2: 3 x 20
        forecast(changes={"2026-12-29T08:00": {"visibility": 700}}),  # level 1: 1 x 20
    ])
    slot = next(s for s in result["grid"][0]["slots"] if s["hour"] == 6)
    assert slot == {"hour": 6, "label": "Avoid", "score": 280}


def test_tie_goes_to_the_earliest_departure():
    result = plan([forecast()] * 3, days=2)
    assert result["best"] == {"depart": "2026-12-29T04:00+05:30", "label": "Safe", "score": 0,
                              "high_km": 0, "medium_km": 0}


def test_best_avoids_morning_fog():
    foggy = {f"2026-12-29T{h:02d}:00": {"visibility": 80} for h in range(0, 10)}
    result = plan([forecast(changes=foggy)] * 3)
    assert result["best"]["depart"] == "2026-12-29T10:00+05:30"


def test_best_reports_risky_km():
    always = {f"2026-12-29T{h:02d}:00": {"visibility": 300} for h in range(24)}
    result = plan([forecast(days=1, changes=always), forecast(days=1), forecast(days=1)])
    assert (result["best"]["label"], result["best"]["medium_km"], result["best"]["high_km"]) == ("Careful", 20, 0)


def test_avoid_night_drops_options():
    assert slots(plan([forecast()] * 3, avoid_night=True)) == [6, 8, 10, 12, 14, 16, 18, 20]
    assert slots(plan([forecast()] * 3, avoid_night=False)) == [4, 6, 8, 10, 12, 14, 16, 18, 20, 22]


def test_options_past_the_forecast_are_dropped():
    # One day of data ends at 23:00, so leaving at 22:00 for 2 hours does not fit.
    assert slots(plan([forecast(days=1)] * 3))[-1] == 20


def test_empty_forecast_hours_are_not_called_safe():
    gap = {"2026-12-29T07:00": {"temperature_2m": None, "visibility": None}}
    assert 6 not in slots(plan([forecast(changes=gap)] * 3))


def test_past_departures_are_not_offered():
    assert slots(plan([forecast()] * 3, not_before=at(15)))[0] == 16


def test_no_option_left_gives_no_best():
    result = plan([forecast()] * 3, avoid_night=True, duration_h=20)
    assert result["best"] is None and result["grid"] == []


def test_best_of_nothing_is_none():
    assert best_option([]) is None


def test_strip_follows_the_best_trip():
    strip = plan([forecast()] * 3)["strip"]
    assert [(s["km"], s["eta"], s["level"]) for s in strip] == [(0, "04:00", 0), (20, "05:00", 0), (40, "06:00", 0)]


def test_strip_has_what_the_map_needs():
    first = plan([forecast()] * 3)["strip"][0]
    assert (first["lat"], first["lon"], first["temp"]) == (28.0, 77.0, 15)


def test_worst_stretch_joins_neighbours_and_skips_repeats_on_other_days():
    foggy = {f"2026-12-{d}T{h:02d}:00": {"visibility": 80} for d in (29, 30) for h in range(5, 9)}
    snowy = {"2026-12-29T12:00": {"snowfall": 0.2}}
    worst = plan([forecast(changes=foggy), forecast(changes=foggy), forecast(changes=snowy)], days=2)["worst"]
    assert [(w["kind"], w["level"], w["km_from"], w["km_to"]) for w in worst] == [("fog", 3, 0, 20), ("snow", 2, 40, 40)]
    assert (worst[0]["date"], worst[0]["hours"]) == ("2026-12-29", "5–8 AM")


def test_two_foggy_spells_are_not_joined_into_one():
    hours = [5, 6, 7, 8, 20, 22]
    foggy = {f"2026-12-29T{h:02d}:00": {"visibility": 80} for h in hours}
    worst = plan([forecast(changes=foggy), forecast(), forecast()])["worst"]
    assert worst[0]["hours"] == "6–8 AM"  # departures at 6 and 8 AM meet the morning fog


@pytest.mark.parametrize("hour, risky, expected", [
    (6, {4, 6, 8, 20, 22}, (4, 8)),
    (20, {4, 6, 8, 20, 22}, (20, 22)),
    (6, {6}, (6, 6)),
    (6, {5, 6, 7, 10}, (5, 7)),
])
def test_hours_around(hour, risky, expected):
    assert hours_around(hour, risky) == expected


def test_separate_risky_points_are_separate_stretches():
    foggy = {"2026-12-29T12:00": {"visibility": 80}, "2026-12-29T14:00": {"visibility": 80}}
    worst = plan([forecast(changes=foggy), forecast(), forecast(changes=foggy)])["worst"]
    assert [(w["km_from"], w["km_to"]) for w in worst] == [(0, 0), (40, 40)]


@pytest.mark.parametrize("first, last, text", [
    (5, 8, "5–8 AM"), (11, 14, "11 AM–2 PM"), (6, 6, "6 AM"), (0, 0, "12 AM"), (12, 13, "12–1 PM"), (0, 10, "12 AM–10 AM"),
])
def test_hours_read_naturally(first, last, text):
    assert format_hours(first, last) == text


def test_checklist_uses_the_best_trip():
    cold = {f"2026-12-29T{h:02d}:00": {"temperature_2m": -3, "dew_point_2m": -15} for h in range(24)}
    assert "Check for ice on the road" in plan([forecast(days=1, changes=cold)] * 3)["checklist"]


def test_points_and_forecasts_must_match():
    with pytest.raises(ValueError):
        plan([forecast()])


def test_careful_beats_avoid_even_with_a_higher_score():
    short_dense_fog = {"depart": 8, "label": "Avoid", "score": 200}
    long_moderate_fog = {"depart": 10, "label": "Careful", "score": 240}
    milder_avoid = {"depart": 12, "label": "Avoid", "score": 220}
    assert best_option([short_dense_fog, long_moderate_fog]) is long_moderate_fog
    assert best_option([milder_avoid, short_dense_fog]) is short_dense_fog
