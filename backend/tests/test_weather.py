"""Tests for building weather requests and reading the replies (no internet)."""

import io
import json
import urllib.error
import urllib.parse
from datetime import date

import pytest

from core import weather

TODAY = date(2026, 12, 18)
POINTS = [{"lat": 28.6, "lon": 77.2}, {"lat": 32.2, "lon": 77.1}]


def reply_with(monkeypatch, answer):
    """Make the internet return this answer instead of calling Open-Meteo."""
    monkeypatch.setattr(weather.urllib.request, "urlopen",
                        lambda url, timeout: io.BytesIO(json.dumps(answer).encode()))


def place(elevation):
    """One place in an Open-Meteo reply."""
    return {"elevation": elevation, "hourly": {"time": []}, "other": "ignored"}


def test_one_extra_day_for_late_arrivals():
    assert weather.date_range(date(2026, 12, 20), 3, "live", TODAY) == (date(2026, 12, 20), date(2026, 12, 23))


def test_live_range_stops_at_the_forecast_limit():
    assert weather.date_range(date(2027, 1, 1), 5, "live", TODAY)[1] == date(2027, 1, 2)


def test_live_start_after_the_limit_is_an_error():
    with pytest.raises(ValueError, match="2027-01-02"):
        weather.date_range(date(2027, 1, 3), 1, "live", TODAY)


def test_replay_dates_are_not_limited():
    assert weather.date_range(date(2025, 12, 30), 2, "replay", TODAY) == (date(2025, 12, 30), date(2026, 1, 1))


@pytest.mark.parametrize("mode, host", [
    ("live", "api.open-meteo.com"), ("replay", "historical-forecast-api.open-meteo.com"),
])
def test_url_has_the_right_site_places_and_dates(mode, host):
    url = urllib.parse.urlparse(weather.build_url(POINTS, date(2026, 1, 1), date(2026, 1, 2), mode))
    query = urllib.parse.parse_qs(url.query)
    assert url.netloc == host
    assert query["latitude"] == ["28.6,32.2"] and query["longitude"] == ["77.2,77.1"]
    assert query["timezone"] == ["Asia/Kolkata"] and query["end_date"] == ["2026-01-02"]


def test_several_places_keep_their_order(monkeypatch):
    reply_with(monkeypatch, [place(218), place(1864)])
    result = weather.fetch_forecasts(POINTS, TODAY, TODAY, "live")
    assert result == [{"elevation": 218, "hourly": {"time": []}}, {"elevation": 1864, "hourly": {"time": []}}]


def test_single_place_comes_back_as_a_list(monkeypatch):
    reply_with(monkeypatch, place(218))
    assert len(weather.fetch_forecasts(POINTS[:1], TODAY, TODAY, "live")) == 1


def test_wrong_number_of_places_is_an_error(monkeypatch):
    reply_with(monkeypatch, [place(218)])
    with pytest.raises(RuntimeError, match="Asked for 2 places but got 1"):
        weather.fetch_forecasts(POINTS, TODAY, TODAY, "live")


def test_open_meteo_error_text_is_kept(monkeypatch):
    def fail(url, timeout):
        raise urllib.error.HTTPError(url, 429, "busy", {}, io.BytesIO(b"too many requests"))
    monkeypatch.setattr(weather.urllib.request, "urlopen", fail)
    with pytest.raises(RuntimeError, match="429: too many requests"):
        weather.fetch_forecasts(POINTS, TODAY, TODAY, "live")
