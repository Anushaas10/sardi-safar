"""Tests for distances and route sampling."""

import pytest

from core.geo import haversine_km, outline, sample_points

KM_PER_DEGREE = haversine_km(0, 0, 1, 0)  # going straight north


def road(*kms):
    """Make a straight road north with a bend point at each of these distances."""
    return [[77.0, km / KM_PER_DEGREE] for km in kms]


def test_one_degree_north_is_about_111_km():
    assert haversine_km(0, 0, 1, 0) == pytest.approx(111.2, abs=0.1)


def test_same_place_is_zero_km():
    assert haversine_km(28.6, 77.2, 28.6, 77.2) == 0


def test_keeps_start_every_20_km_and_end():
    points = sample_points(road(0, 5, 18, 33, 50))
    assert [p["km"] for p in points] == [0, 20, 40, 50]


def test_one_long_piece_still_gets_every_mark():
    points = sample_points(road(0, 90))
    assert [p["km"] for p in points] == [0, 20, 40, 60, 80, 90]


def test_end_on_a_mark_is_not_repeated():
    points = sample_points(road(0, 40.01))
    assert [p["km"] for p in points] == [0, 20, 40]


def test_short_trip_has_start_and_end():
    assert [p["km"] for p in sample_points(road(0, 7))] == [0, 7]


def test_aws_order_longitude_first_is_understood():
    first = sample_points([[77.2, 28.6], [77.2, 28.7]])[0]
    assert (first["lat"], first["lon"]) == (28.6, 77.2)


def test_repeated_road_points_do_not_crash():
    assert [p["km"] for p in sample_points(road(0, 0, 25, 25))] == [0, 20, 25]


def test_empty_route_is_an_error():
    with pytest.raises(ValueError):
        sample_points([])


def test_outline_keeps_both_ends_and_the_order():
    line = road(*range(0, 2001))
    short = outline(line, max_points=500)
    assert len(short) == 500
    assert short[0] == [77.0, 0, 0] and short[-1][2] == pytest.approx(2000, abs=0.1)
    assert [p[2] for p in short] == sorted(p[2] for p in short)


@pytest.mark.parametrize("count", [1, 2, 5])
def test_outline_of_a_short_road_keeps_every_point(count):
    assert len(outline(road(*range(count)))) == count
