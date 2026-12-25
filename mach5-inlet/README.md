# Three-ramp inlet at Mach 5

An engine that flies at five times the speed of sound has to slow and compress its air with shock waves. This project rebuilds a published two-dimensional inlet, calculates the flow in OpenFOAM, and finds out when the inlet stops working.

![Mach number in the started inlet](images/mach_started.png)

## Rebuilding the shape

The paper gives the three ramp angles (7.6°, 7.0° and 9.4°) but not the ramp lengths or the position of the cowl. One condition fixes them all: the three shocks have to meet at the cowl lip.

![Shape of the inlet with the three shocks meeting at the cowl lip](images/shape.png)

`inlet_shocks.py` does this calculation:

```text
ramp   shock angle    Mach   pressure   total pressure
   1       17.2 deg    4.24      2.39        0.936
   2       26.4 deg    3.69      4.80        0.904
   3       37.5 deg    3.09     10.80        0.857
```

| At the duct entry | Hand calculation | Published design | CFD with viscosity |
|---|---:|---:|---:|
| Mach number | 3.09 | 3.09 | 2.99 |
| Pressure ratio | 10.8 | about 11 | 11.0 |

The CFD inlet captures 94% of the ideal air flow.

## When does it unstart?

Closing the exit by 20% changes nothing upstream. Closing it by 40% pushes a shock out in front of the cowl, and the air spills over. A simple limit published by Kantrowitz and Donaldson in 1945 predicts both results.

| Mach number after unstart | Starting limit |
|---|---|
| ![Mach number in the unstarted inlet](images/mach_unstarted.png) | ![Throat area against Mach number with the starting limits](images/starting_limit.png) |

## Run it

```bash
python inlet_shocks.py                 # table above, ramp corners and starting limits
python -m pytest -q                    # compares with NACA Report 1135 and the published design
```

## Limits

- Two-dimensional flow on one mesh. The runs are short, so the motion after the unstart is not resolved.
- The code covers the hand calculation. The OpenFOAM set-up is described in the [report](reports/mach5-inlet-cfd-report.pdf).
