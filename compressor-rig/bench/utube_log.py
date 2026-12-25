"""Time-stamp every line from the Nano for 100 s and save it as utube.csv."""
import time
import serial

with serial.Serial("COM9", 115200, timeout=1) as s, open("utube.csv", "w") as f:
    t0 = time.time()
    while time.time() - t0 < 100:
        line = s.readline().decode(errors="replace").strip()
        if line:
            f.write(f"{time.time() - t0:.3f},{line}\n")
print("done")
