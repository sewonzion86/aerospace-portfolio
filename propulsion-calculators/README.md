# Propulsion and stress calculators

The same questions come up early in every design. How much thrust does this flow give? How fast can this blade turn? How thick must this wall be? This module answers them in one line each, in SI units, and refuses inputs that make no sense.

![Highest safe speed of a blade against its taper](images/blade_speed_limit.png)

*A blade 80 mm tall at a mean radius of 0.35 m may turn at 12,600 RPM with a safety factor of 2. Tapering it to 30% of the root area raises the limit to 15,800 RPM.*

```python
from propulsion_tools import JetEngineCalculator

calc = JetEngineCalculator()
calc.thrust(mass_flow=50, v_exit=800, v_flight=250)                       # 27,500 N
calc.speed_limit(r_mean=0.35, height=0.08, area_ratio=0.3)                # 15,800 RPM
calc.rupture_life(temperature=1173, test_temperature=1123, test_hours=1000)
```

| Function | What it gives |
|---|---|
| `thrust` | Momentum thrust plus the pressure force on the nozzle exit |
| `root_stress`, `speed_limit` | Centrifugal stress in a straight or tapered blade, and the speed it allows |
| `blade_growth` | Elastic and thermal growth |
| `norton_rate`, `rupture_life` | Creep rate, and creep life from one test (Larson–Miller) |
| `hoop_stress`, `thermal_stress` | Thin-walled cylinder, and a bar held at both ends |

## Run it

```bash
python propulsion_tools.py            # worked example
python propulsion_tools.py --menu     # interactive
python -m unittest -v                 # twelve checks against exact solutions
```

The material in the example is a made-up nickel alloy. For real work, use data for your own alloy at its working temperature. The formulas and their limits are in the [report](reports/propulsion-calculators-report.pdf).
