"""Log the pressure channel for 110 s and save it as alti.csv (drift and altimeter test)."""
import csv, time
import serial

PORT, DURATION = "COM9", 110
rows, ambient, t0 = [], None, None
with serial.Serial(PORT, 115200, timeout=1) as s:          # opening the port resets the Nano
    while t0 is None or time.time() - t0 < DURATION:
        parts = s.readline().decode(errors="ignore").strip().split(",")
        if len(parts) != 2:
            continue
        if parts[0] == "AMBIENT":
            ambient, t0 = float(parts[1]), time.time()
        elif t0 is not None and parts[0].isdigit():        # data lines start with the RPM; skips PULSES,<n>
            rows.append((time.time() - t0, float(parts[1])))
with open("alti.csv", "w", newline="") as f:
    csv.writer(f).writerows([("ambient_pa", ambient), ("t_s", "gauge_pa"), *rows])
print(len(rows), "samples written to alti.csv")
