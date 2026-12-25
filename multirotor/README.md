# Quadcopter and hexacopter flight dynamics

A multirotor flies by changing nothing but the speed of its motors. I derived the equations of motion, built them in Simulink with a controller and a motor mixer, and then wrote the whole system a second time in Python to check it.

![Quadcopter flying to a point 3 m north and 2 m east](images/flight_to_a_point.gif)

*The improved controller flies to a point and stops there. The vehicle is drawn at twice its real size.*

## What the second version found

| | Simulink model | Python check |
|---|---:|---:|
| Motor speed in hover, quadcopter | 621 rad/s | 621 rad/s |
| Motor speed in hover, hexacopter | 507 rad/s | 507 rad/s |
| Overshoot in height, original gains | 25% | 25% |
| Sideways drift in 9 s at a tilt of 0.1 rad | 18 m | about 40 m |

The drift does not match, and that was the useful part. The Simulink model has two errors: the sideways motion leaves out the mass, and the yaw term of the quadcopter mixer is upside down. The [report](reports/multirotor-flight-dynamics-report.pdf) gives both corrections.

![Step response before and after the controller change](images/step_response.png)

The improved controller takes the derivative from the measured turn rate, not from the error. This removes the overshoot and keeps every motor below 1.8 N.

## Run it

```bash
cd python
python multirotor.py          # mixer matrices, step responses, motor speeds
python -m unittest -v         # six checks: mixer, hover, free fall, signs, both vehicles, position loop
python make_animation.py      # redraw the animation
```

`matlab/animate_quad.m` and `matlab/test_maneuvers.m` belong to the Simulink model.

## Limits

- The air is still, and drag on the body and the rotors is left out.
- The motors follow their commands at once.
- Euler angles are used, so the model fails near a pitch of 90°.
