# Desktop compressor test rig

A small mixed-flow compressor that fits on a desk and costs about ₹10,600 to build. Its job is to measure a real compressor speed line, including the approach to surge.

![Section through the rig: bellmouth, impeller, stator with motor pod, clear duct and throttle](images/cad_section.jpg)

*Air enters through the bellmouth on the left, passes the 72 mm impeller and the stator, and leaves through the throttle cone on the right.*

> **Status:** designed, analysed and ready to build. The compressor has not been run yet, so every performance figure is a prediction. Only the instruments have been tested on the bench.

## Main numbers at 12,000 RPM

| | Predicted value |
|---|---:|
| Total-pressure rise at the Pitot rake | 341 Pa at 41.6 L/s |
| Shaft power | 33 W |
| Efficiency, total to total | 43% |
| Growth of the blade tips | up to 0.63 mm in a 1.5 mm gap |
| Distance from the first blade resonance to the nearest disturbance | 7.8% |

The printed ABS impeller is fine at 12,000 RPM. It is not safe at 18,000 RPM or above.

## What the analysis changed

The first stator **lost** 154 Pa, because the flow separated behind the impeller hub. A wider motor pod, nine twisted vanes and a tail cone fix this in the simulation. The simple one-dimensional calculation I started from was about three times too optimistic.

![Total pressure along the rig for the first and the new stator](images/pressure_along_rig.png)

![Pressure rise, shaft power and efficiency along the 12,000 RPM speed line](images/speed_line.png)

![Flow in five cross-sections of the rig](images/cfd_cross_sections.png)

*Total pressure, axial velocity and swirl velocity in five sections, from the middle of the impeller to the Pitot rake.*

## Instruments

An Arduino Nano reads a BMP280 pressure sensor and an infrared speed sensor 50 times a second. The Python logger turns the readings into a pressure ratio and flags possible surge from the short-term scatter of the pressure.

```bash
cd logger
python compressor_rig.py                 # simulated throttle sweep, no hardware needed
python compressor_rig.py --serial COM9   # real data from the Nano
```

On the bench the pressure channel had a scatter of 2.4 Pa. The tests also found five faults, among them a speed input that picked up noise and counted pulses that were not there. The firmware now ignores short glitches on that line.

## Files

| Path | Content |
|---|---|
| `firmware/rig_logger/rig_logger.ino` | Arduino sketch: pressure, speed, glitch filter |
| `logger/compressor_rig.py` | Logger, pressure ratio, surge flag, plots |
| `bench/` | Scripts for the drift test and the water-manometer test |
| `reports/1-final-report.pdf` | Design, flow, strength and vibration, test plan |
| `reports/2-detailed-design-rev-A.pdf` | The design before the analysis |
| `reports/3-instrumentation-and-bench-tests.pdf` | Sensors, logger and bench tests |

## Next steps

1. Finish the comparison of the pressure sensor with a water manometer. The first attempt failed because the bottle leaked.
2. Prove that the speed sensor counts one pulse per turn.
3. Print the parts, balance the impeller and spin it up behind a shield.
4. Measure the 12,000 RPM speed line and compare it with the prediction.
