"""Checks for propulsion_tools.py. Run with: python -m unittest -v"""
import math
import unittest

from propulsion_tools import EngineeringToolbox, JetEngineCalculator, blade_root_stress

calc, box = JetEngineCalculator(), EngineeringToolbox()


class Thrust(unittest.TestCase):
    def test_momentum(self):
        self.assertAlmostEqual(calc.thrust(50, 800, 250), 27500)

    def test_pressure_term(self):
        self.assertAlmostEqual(calc.thrust(50, 800, 250, 120e3, 100e3, 0.1), 29500)


class BladeStress(unittest.TestCase):
    def test_uniform_blade_matches_exact_integral(self):
        omega, hub, tip = 15000 * 2 * math.pi / 60, 0.31, 0.39
        self.assertAlmostEqual(blade_root_stress(8200, 15000, 0.35, 0.08) / (8200 * omega**2 * (tip**2 - hub**2) / 2), 1, 12)

    def test_taper_matches_numerical_integral(self):
        omega, n, ratio = 15000 * 2 * math.pi / 60, 20000, 0.3
        total = sum((1 - (1 - ratio) * (i + .5) / n) * (0.31 + 0.08 * (i + .5) / n) for i in range(n)) * 0.08 / n
        self.assertAlmostEqual(blade_root_stress(8200, 15000, 0.35, 0.08, ratio) / (8200 * omega**2 * total), 1, 8)

    def test_stress_grows_with_speed_squared(self):
        self.assertAlmostEqual(calc.root_stress(20000, 0.35, 0.08) / calc.root_stress(10000, 0.35, 0.08), 4)

    def test_speed_limit_gives_the_requested_margin(self):
        rpm = calc.speed_limit(0.35, 0.08, 0.3, 2.0)
        self.assertAlmostEqual(calc.safety_factor(calc.root_stress(rpm, 0.35, 0.08, 0.3)), 2.0)


class Creep(unittest.TestCase):
    def test_life_at_test_temperature_is_the_test_life(self):
        self.assertAlmostEqual(calc.rupture_life(1123, 1123, 1000), 1000, 6)

    def test_hotter_means_shorter(self):
        self.assertLess(calc.rupture_life(1173, 1123, 1000), 1000)

    def test_norton_exponent(self):
        r = [calc.norton_rate(s, 1100, 1e-40, 5, 3e5) for s in (100e6, 200e6)]
        self.assertAlmostEqual(r[1] / r[0], 32)


class Toolbox(unittest.TestCase):
    def test_hoop(self):
        self.assertAlmostEqual(box.hoop_stress(5e6, 0.3, 0.015), 100e6)

    def test_thermal(self):
        self.assertAlmostEqual(box.thermal_stress(200e9, 1.4e-5, 500), 1400e6)

    def test_bad_input_is_refused(self):
        with self.assertRaises(ValueError):
            box.hoop_stress(5e6, 0.3, 0)
        with self.assertRaises(ValueError):
            blade_root_stress(8200, 15000, 0.35, 0.08, 1.4)


if __name__ == "__main__":
    unittest.main()
