# Boundary-layer-ingesting S-duct inlet

An engine that takes in the slow air close to the aircraft skin can save fuel, but its inlet has to live with that air. This study follows it through a flush opening, 60 mm high, and an S-shaped duct down to the engine face.

![Air speed through the inlet](images/speed.png)

![Total pressure through the inlet](images/total_pressure.png)

## Results at 50 m/s

| | Fine mesh |
|---|---:|
| Total pressure that reaches the engine face | 79 to 80% of the free stream |
| Share of the oncoming air that is captured | 58 to 91% |
| Change in mass flow between the two meshes | below 1.6% |

Most of the loss is already in the boundary layer when it enters. The rest grows with the square of the duct speed, as wall friction does.

![Pressure recovery and distortion against mass flow](images/recovery.png)

## Method

- OpenFOAM, two-dimensional and incompressible, with meshes of 33,200 and 71,190 cells.
- k-ω SST for three back-pressures, Spalart–Allmaras as a second opinion, and one run in time.

![Shape of the duct](images/shape.png)

## Limits

- A real S-duct is three-dimensional. Its bends create swirl that this model cannot show.
- The run in time gives a recovery of 0.88. That leaves almost no room for friction, so I report it but do not use it.
- The next step is a three-dimensional, compressible calculation.

Full report: [s-duct-inlet-cfd-report.pdf](reports/s-duct-inlet-cfd-report.pdf)
