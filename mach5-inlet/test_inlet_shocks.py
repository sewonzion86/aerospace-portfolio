"""Checks against published tables (NACA Report 1135) and the published inlet."""
import math

import pytest

import inlet_shocks as s


def test_oblique_shock_at_mach_2_and_10_degrees():
    beta, mach, p, p0 = s.oblique_shock(2.0, math.radians(10))
    assert math.degrees(beta) == pytest.approx(39.31, abs=0.02)
    assert mach == pytest.approx(1.641, abs=0.002)
    assert p == pytest.approx(1.707, abs=0.002)
    assert p0 == pytest.approx(0.985, abs=0.001)


def test_normal_shock_and_area_tables_at_mach_2():
    assert s.total_pressure_ratio(2.0) == pytest.approx(0.7209, abs=1e-4)
    assert s.area_over_throat(2.0) == pytest.approx(1.6875, abs=1e-4)
    assert s.kantrowitz_limit(2.0) == pytest.approx(1 / (0.7209 * 1.6875), abs=1e-3)


def test_a_turn_that_is_too_large_is_refused():
    with pytest.raises(ValueError):
        s.shock_angle(2.0, math.radians(25))


def test_published_inlet():
    last = s.ramps(5.0, (7.6, 7.0, 9.4))[-1]
    assert last["mach"] == pytest.approx(3.09, abs=0.01)           # design value in the paper
    assert last["pressure"] == pytest.approx(10.8, abs=0.1)        # the paper says about 11


def test_all_three_shocks_pass_through_the_lip():
    turns = (7.6, 7.0, 9.4)
    points, lip = s.corners(5.0, turns, 0.869)
    for (x, y), ramp in zip(points, s.ramps(5.0, turns)):
        assert math.degrees(math.atan2(lip[1] - y, lip[0] - x)) == pytest.approx(ramp["shock"], abs=1e-6)
