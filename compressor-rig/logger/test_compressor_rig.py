"""Checks of the logger's surge flag, without hardware."""
import numpy as np

import compressor_rig as rig


def test_a_steady_pressure_has_no_scatter():
    t = np.arange(0, 5, 0.02)
    assert np.allclose(rig.rolling_std(t, np.full_like(t, 1200.0), 0.5), 0)


def test_scatter_of_a_sine_wave():
    t = np.arange(0, 5, 0.02)
    sd = rig.rolling_std(t, 600 * np.sin(2 * np.pi * 6 * t), 0.5)
    assert abs(sd[100:].mean() - 600 / np.sqrt(2)) < 15


def test_simulated_surge_is_flagged_after_22_seconds_and_not_before():
    _, t, _, gauge = rig.simulate()
    flag = rig.rolling_std(t, gauge, rig.WINDOW_S) > rig.THRESHOLD_PA
    assert not flag[t < 22].any()
    assert 22.0 < t[flag.argmax()] < 22.3
