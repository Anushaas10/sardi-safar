"""Tests for the packing and safety checklist."""

import pytest

from core.checklist import build_checklist

ALWAYS = "Check police / NHAI advisories before leaving"


@pytest.mark.parametrize("temperature, warm, ice", [
    (5, False, False), (4.9, True, False), (0, True, False), (-0.1, True, True), (None, False, False),
])
def test_temperature_advice(temperature, warm, ice):
    text = " ".join(build_checklist(temperature, 0, 0))
    assert ("Warm layers" in text, "ice" in text.split()) == (warm, ice)


@pytest.mark.parametrize("level, expected", [(1, False), (2, True), (3, True)])
def test_snow_and_fog_advice_start_at_level_2(level, expected):
    assert ("Snow chains" in " ".join(build_checklist(20, 0, level))) == expected
    assert ("fog lamps" in " ".join(build_checklist(20, level, 0))) == expected


def test_advisory_line_is_always_there():
    assert build_checklist(20, 0, 0) == [ALWAYS]
    assert build_checklist(-5, 3, 3)[-1] == ALWAYS
