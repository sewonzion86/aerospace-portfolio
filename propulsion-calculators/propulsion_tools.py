"""Propulsion and stress calculators for quick design checks.

Sewon Zion S, December 2026

Two small classes:
    JetEngineCalculator   thrust, blade root stress, safety factor, blade growth, creep
    EngineeringToolbox    hoop stress, constrained thermal stress, rotating blade stress

SI units everywhere: Pa, m, kg, s, K. Run the file for a worked example,
or with --menu for an interactive calculator.
"""
import math
import sys
from dataclasses import dataclass

GAS_CONSTANT = 8.314  # J/(mol K)


@dataclass(frozen=True)
class Material:
    """Properties at the working temperature."""
    name: str
    density: float         # kg/m3
    youngs_modulus: float  # Pa
    yield_strength: float  # Pa
    expansion: float       # 1/K


EXAMPLE_ALLOY = Material("example nickel alloy", 8200.0, 200e9, 800e6, 1.4e-5)


def _positive(**values):
    for name, value in values.items():
        if not value > 0:
            raise ValueError(f"{name} must be greater than zero, got {value}")


def blade_root_stress(density, rpm, r_mean, height, area_ratio=1.0):
    """Centrifugal stress at the root of a blade whose area falls linearly from hub to tip.

    area_ratio is tip area divided by root area. A value of 1 is a uniform blade,
    for which the result is density * omega**2 * r_mean * height.
    """
    _positive(density=density, rpm=rpm, r_mean=r_mean, height=height)
    if not 0 <= area_ratio <= 1:
        raise ValueError("area_ratio must lie between 0 and 1")
    omega = rpm * 2 * math.pi / 60
    lever = r_mean * (1 + area_ratio) / 2 - height * (1 - area_ratio) / 12
    return density * omega**2 * height * lever


class JetEngineCalculator:
    def __init__(self, material=EXAMPLE_ALLOY):
        self.material = material

    @staticmethod
    def thrust(mass_flow, v_exit, v_flight, p_exit=0.0, p_ambient=0.0, a_exit=0.0):
        """Net thrust: momentum change plus the pressure force on the nozzle exit."""
        _positive(mass_flow=mass_flow)
        return mass_flow * (v_exit - v_flight) + (p_exit - p_ambient) * a_exit

    def root_stress(self, rpm, r_mean, height, area_ratio=1.0):
        return blade_root_stress(self.material.density, rpm, r_mean, height, area_ratio)

    def safety_factor(self, stress):
        _positive(stress=stress)
        return self.material.yield_strength / stress

    def speed_limit(self, r_mean, height, area_ratio=1.0, safety_factor=2.0):
        """Highest speed in RPM that keeps the chosen safety factor against yield."""
        at_1000 = self.root_stress(1000, r_mean, height, area_ratio)
        return 1000 * math.sqrt(self.material.yield_strength / safety_factor / at_1000)

    def blade_growth(self, root_stress, height, delta_t):
        """Radial growth: elastic stretch at the mean stress (about half the root value) plus thermal."""
        stretch = 0.5 * root_stress / self.material.youngs_modulus * height
        return stretch, self.material.expansion * delta_t * height

    @staticmethod
    def norton_rate(stress, temperature, a, n, q):
        """Steady creep rate in 1/s. a, n and q must come from data for the alloy."""
        _positive(stress=stress, temperature=temperature)
        return a * stress**n * math.exp(-q / (GAS_CONSTANT * temperature))

    @staticmethod
    def larson_miller(temperature, hours, c=20.0):
        _positive(temperature=temperature, hours=hours)
        return temperature * (c + math.log10(hours))

    @classmethod
    def rupture_life(cls, temperature, test_temperature, test_hours, c=20.0):
        """Rupture life in hours at the same stress, scaled from one creep test."""
        return 10 ** (cls.larson_miller(test_temperature, test_hours, c) / temperature - c)


class EngineeringToolbox:
    @staticmethod
    def hoop_stress(pressure, radius, thickness):
        """Thin-walled cylinder, valid while radius/thickness is above about 10."""
        _positive(pressure=pressure, radius=radius, thickness=thickness)
        return pressure * radius / thickness

    @staticmethod
    def thermal_stress(youngs_modulus, expansion, delta_t):
        """Elastic stress in a bar that is held at both ends."""
        return youngs_modulus * expansion * delta_t

    rotating_stress = staticmethod(blade_root_stress)


def example():
    calc, box = JetEngineCalculator(), EngineeringToolbox()
    m, blade = calc.material, dict(r_mean=0.35, height=0.08)
    print(f"Material: {m.name}\n")
    print(f"Thrust, 50 kg/s from 250 to 800 m/s     {calc.thrust(50, 800, 250)/1e3:8.2f} kN")
    for name, ratio in (("uniform blade", 1.0), ("tip area half of root", 0.5), ("tip area 30% of root", 0.3)):
        s = calc.root_stress(15000, area_ratio=ratio, **blade)
        print(f"Root stress at 15,000 RPM, {name:22s}{s/1e6:7.1f} MPa   safety factor {calc.safety_factor(s):.2f}"
              f"   limit for 2.0: {calc.speed_limit(area_ratio=ratio, **blade):,.0f} RPM")
    s = calc.root_stress(15000, area_ratio=0.3, **blade)
    stretch, thermal = calc.blade_growth(s, 0.08, 500)
    print(f"Blade growth for +500 K                 {stretch*1e3:8.3f} mm elastic + {thermal*1e3:.3f} mm thermal")
    print(f"Creep life, 1,000 h at 1,123 K moved to 1,173 K {calc.rupture_life(1173, 1123, 1000):6.0f} h")
    print(f"Hoop stress, 5 MPa, r 0.3 m, t 15 mm    {box.hoop_stress(5e6, 0.3, 0.015)/1e6:8.1f} MPa")
    print(f"Thermal stress, held bar, +500 K        {box.thermal_stress(200e9, 1.4e-5, 500)/1e6:8.1f} MPa")


def menu():
    box = EngineeringToolbox()
    jobs = {
        "1": ("Hoop stress", box.hoop_stress, ("Pressure (Pa)", "Radius (m)", "Wall thickness (m)")),
        "2": ("Thermal stress, held bar", box.thermal_stress, ("Young's modulus (Pa)", "Expansion coefficient (1/K)", "Temperature change (K)")),
        "3": ("Blade root stress", box.rotating_stress, ("Density (kg/m3)", "Speed (RPM)", "Mean radius (m)", "Blade height (m)", "Tip area / root area (0 to 1)")),
    }
    while True:
        print("\n" + "\n".join(f"{k}. {v[0]}" for k, v in jobs.items()) + "\n0. Exit")
        choice = input("Choice: ").strip()
        if choice == "0":
            return
        if choice not in jobs:
            print("Please enter 0, 1, 2 or 3.")
            continue
        name, func, prompts = jobs[choice]
        try:
            print(f"{name}: {func(*(float(input(p + ': ')) for p in prompts))/1e6:.2f} MPa")
        except ValueError as error:
            print(f"Input not accepted: {error}")


if __name__ == "__main__":
    menu() if "--menu" in sys.argv else example()
