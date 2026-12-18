"""Tests for the backtest scoring, with made-up weather and no internet."""

import importlib.util
from datetime import datetime, timedelta
from pathlib import Path

import pytest

PATH = Path(__file__).resolve().parents[2] / "backtest" / "run_backtest.py"
spec = importlib.util.spec_from_file_location("run_backtest", PATH)
backtest = importlib.util.module_from_spec(spec)
spec.loader.exec_module(backtest)


def row(hour="8", control="no", kind="fog"):
    return {"date": "2026-01-15", "hour": hour, "place": "Test", "type": kind, "observed": "x",
            "source_url": "u", "is_control": control}


def forecast(foggy_at):
    """Two days of clear weather, with dense fog at one moment."""
    times = [datetime(2026, 1, 14) + timedelta(hours=n) for n in range(48)]
    return {"elevation": 200, "hourly": {
        "time": [t.isoformat(timespec="minutes") for t in times],
        "visibility": [50 if t == foggy_at else 9000 for t in times],
        "temperature_2m": [15] * 48, "dew_point_2m": [5] * 48, "wind_speed_10m": [20] * 48,
        "snowfall": [0] * 48, "precipitation": [0] * 48}}


@pytest.mark.parametrize("hour, foggy_at, level", [
    ("8", datetime(2026, 1, 15, 8), 3),   # last hour of IMD's 24 hours
    ("8", datetime(2026, 1, 14, 9), 3),   # first hour
    ("8", datetime(2026, 1, 15, 9), 0),   # just after
    ("8", datetime(2026, 1, 14, 8), 0),   # just before
    ("", datetime(2026, 1, 15, 23), 3),   # a whole-day source
    ("", datetime(2026, 1, 14, 23), 0),   # the day before does not count
])
def test_only_the_hours_of_the_report_count(hour, foggy_at, level):
    assert backtest.highest_level(forecast(foggy_at), row(hour)) == level


def test_fog_does_not_count_as_snow():
    assert backtest.highest_level(forecast(datetime(2026, 1, 15, 8)), row(kind="snow")) == 0


def test_hits_and_false_alarms_are_counted_apart():
    scored = [(row(), 3), (row(), 2), (row(), 0), (row(control="yes"), 3), (row(control="yes"), 1)]
    result = backtest.summarise(scored)
    assert (result["events"], result["events_high"], result["events_warned"]) == (3, 1, 2)
    assert (result["clear_days"], result["clear_high"], result["clear_warned"]) == (2, 1, 1)


def test_only_checked_rows_are_read(tmp_path):
    path = tmp_path / "c.csv"
    path.write_text("place,checked_by\nA,Asha\nB,\nC, \nD,Claude Code\n", encoding="utf-8")
    assert [r["place"] for r in backtest.checked_rows(path)] == ["A", "D"]
