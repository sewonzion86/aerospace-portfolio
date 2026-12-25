"""Mean and scatter of the gauge pressure in 2 s bins, from a file written by utube_log.py."""
import numpy as np

t, g, ambient = [], [], None
for line in open("utube.csv"):
    p = line.strip().split(",")
    if len(p) != 3:
        continue
    if p[1] == "AMBIENT":
        ambient = float(p[2])
    elif p[1].isdigit():                                   # skips the PULSES,<n> lines
        t.append(float(p[0])); g.append(float(p[2]))
t, g = np.array(t), np.array(g)
print(f"ambient {ambient} Pa, {len(t)} samples, {t[0]:.1f}-{t[-1]:.1f} s")
for a in range(int(t[0]), int(t[-1]) + 1, 2):
    m = (t >= a) & (t < a + 2)
    if m.any():
        print(f"{a:3d} s   mean {g[m].mean():7.1f} Pa   std {g[m].std():5.1f} Pa")
