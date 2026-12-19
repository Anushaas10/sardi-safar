"""Tests for the pre-written summaries."""

import json
from pathlib import Path

import pytest

from core import fallback
from core.fallback import fallback_summary, hindi_hour

WORST = {"place": "Ambala", "kind": "fog", "level": 3, "date": "2025-12-30", "hours": "6–10 AM",
         "hour_from": 6, "hour_to": 10}


def facts(label="Safe", worst=(WORST,), **best):
    """Facts for a Delhi to Manali trip leaving on 30 December at 10 AM."""
    return {"trip": {"origin": "Delhi", "destination": "Manali"}, "worst": list(worst), "checklist": [],
            "best": {"depart": "2025-12-30T10:00+05:30", "label": label, "high_km": 0, "medium_km": 0, **best}}


def test_both_languages_give_the_time_and_the_danger():
    summary = fallback_summary(facts())
    assert summary["source"] == "fallback"
    assert "Best time to leave Delhi for Manali: Tue 30 Dec, 10 AM." in summary["en"]
    assert "dense fog near Ambala, Tue 30 Dec, 6–10 AM" in summary["en"]
    assert "दिल्ली से मनाली" in summary["hi"] and "मंगलवार 30 दिसंबर, सुबह 10 बजे" in summary["hi"]
    assert "अंबाला के पास घना कोहरा" in summary["hi"]


@pytest.mark.parametrize("label, km", [("Careful", {"medium_km": 40}), ("Avoid", {"high_km": 40})])
def test_risky_trips_say_how_many_km(label, km):
    summary = fallback_summary(facts(label, **km))
    assert "40 km" in summary["en"] and "40 किमी" in summary["hi"]


def test_missing_place_name_and_no_worst_stretch():
    assert "near" not in fallback_summary(facts(worst=[{**WORST, "place": None}]))["en"]
    assert "Riskiest" not in fallback_summary(facts(worst=[]))["en"]


def test_no_possible_departure():
    summary = fallback_summary({**facts(), "best": None})
    assert "No departure time" in summary["en"] and summary["hi"]


@pytest.mark.parametrize("hour, text", [
    (4, "सुबह 4 बजे"), (12, "दोपहर 12 बजे"), (18, "शाम 6 बजे"), (22, "रात 10 बजे"), (0, "रात 12 बजे"),
])
def test_hindi_time_of_day(hour, text):
    assert hindi_hour(hour) == text


def test_every_preset_city_has_a_hindi_name():
    cities = json.loads((Path(fallback.__file__).parent / "cities.json").read_text(encoding="utf-8"))
    assert {city["name"] for city in cities} <= set(fallback.HINDI_CITIES)


def test_page_and_summary_know_the_same_hindi_places():
    page = (Path(__file__).parents[2] / "frontend/strings.js").read_text(encoding="utf-8")
    assert [name for name, hindi in fallback.HINDI_CITIES.items() if f'"{name}": "{hindi}"' not in page] == []


def test_a_risky_time_is_never_called_the_best_time():
    summary = fallback_summary(facts("Avoid", high_km=20))
    assert summary["en"].startswith("Least risky time to leave Delhi") and "Best time" not in summary["en"]
    assert "सबसे कम जोखिम वाला समय" in summary["hi"] and "सबसे अच्छा" not in summary["hi"]
