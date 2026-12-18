"""Tests for the fog and snow rules, including the exact edges of each range."""

import pytest

from core.risk import fog_level, point_risk, snow_level

DRY = {"temperature": 20, "dew_point": 5, "wind_speed": 5, "hour": 6}


@pytest.mark.parametrize("visibility, expected", [
    (0, 3), (49, 3), (50, 3), (199, 3),
    (200, 2), (499, 2),
    (500, 1), (999, 1),
    (1000, 0), (24140, 0),
    (None, 0),
])
def test_visibility_ranges(visibility, expected):
    assert fog_level(visibility, **DRY) == expected


@pytest.mark.parametrize("temperature, dew_point, wind, hour, expected", [
    (8.0, 7.5, 5, 6, 2),      # damp, calm, early morning
    (9.3, 8.3, 10, 6, 2),     # exactly 1.0 degree apart, exactly 10 km/h
    (8.0, 6.9, 5, 6, 0),      # 1.1 degrees apart: too dry
    (8.0, 7.5, 10.1, 6, 0),   # too windy
    (8.0, 7.5, 5, 21, 2),     # 21:00 counts
    (8.0, 7.5, 5, 20, 0),     # 20:00 does not
    (8.0, 7.5, 5, 10, 2),     # 10:00 counts
    (8.0, 7.5, 5, 11, 0),     # 11:00 does not
    (None, 7.5, 5, 6, 0),     # missing values give no signal
    (8.0, None, 5, 6, 0),
    (8.0, 7.5, None, 6, 0),
])
def test_backup_fog_signal(temperature, dew_point, wind, hour, expected):
    assert fog_level(5000, temperature, dew_point, wind, hour) == expected


def test_backup_signal_works_when_visibility_is_missing():
    assert fog_level(None, 8, 8, 2, 6) == 2


def test_backup_signal_never_lowers_dense_fog():
    assert fog_level(40, 8, 8, 2, 6) == 3


@pytest.mark.parametrize("snowfall, temperature, precipitation, elevation, expected", [
    (0.5, 1, 1, 2000, 3),
    (0.49, 1, 1, 2000, 2),
    (0.01, 1, 0, 100, 2),
    (0, 0, 0.1, 100, 2),       # freezing and wet
    (0, 0.1, 0.1, 2000, 0),    # wet but not freezing
    (0, 0, 0, 1500, 1),        # freezing and dry, high up
    (0, 0, 0, 1499, 0),        # freezing and dry, lower down
    (None, None, None, None, 0),
    (None, -2, None, 2000, 1),
])
def test_snow_rules(snowfall, temperature, precipitation, elevation, expected):
    assert snow_level(snowfall, temperature, precipitation, elevation) == expected


def weather(**changes):
    """Clear, dry weather, with any values replaced."""
    return {"visibility": 20000, "temperature_2m": 15, "dew_point_2m": 2, "wind_speed_10m": 5,
            "snowfall": 0, "precipitation": 0, **changes}


def test_clear_weather_has_no_risk():
    assert point_risk(weather(), 200, 12) == {"level": 0, "kind": "none", "fog": 0, "snow": 0}


def test_bigger_danger_wins():
    risk = point_risk(weather(visibility=300, snowfall=1), 2000, 12)
    assert (risk["level"], risk["kind"]) == (3, "snow")


def test_fog_wins_ties():
    risk = point_risk(weather(visibility=100, snowfall=1), 2000, 12)
    assert (risk["level"], risk["kind"]) == (3, "fog")
