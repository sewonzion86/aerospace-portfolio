"""Compressor rig logger / plotter.

Usage:
    python compressor_rig.py                      # simulated 12,000 RPM throttle sweep
    python compressor_rig.py --serial COM9        # real data from the Nano (Ctrl+C to stop)
    python compressor_rig.py --serial COM9 --duration 30

Serial contract (115200 baud):
    AMBIENT,<absolute_pa>     first line after reset -> sets P_ATM
    <rpm>,<gauge_pressure_pa> 50 Hz data lines; anything non-numeric is skipped

Outputs: rig_log.csv and rig_plot.png in the current folder.
PR = (P_atm + P_gauge) / P_atm.  Surge flag = rolling std of gauge pressure over
WINDOW_S seconds above THRESHOLD_PA (both placeholders: tune on the real rig).
"""
import argparse
import csv
import sys
import time

import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

P_ATM_DEFAULT = 96800.0   # Coimbatore (~411 m) rough value; replaced by the AMBIENT line
WINDOW_S = 0.5
THRESHOLD_PA = 150.0      # placeholder: set to ~4x the open-throttle baseline std


def simulate(rate_hz=50, duration=30.0, seed=1):
    """12,000 RPM, throttle closing slowly; surge (large oscillation) after ~22 s."""
    rng = np.random.default_rng(seed)
    t = np.arange(0, duration, 1 / rate_hz)
    rpm = 12000 + rng.normal(0, 40, t.size)
    gauge = 1200 + 1300 * (t / duration) + rng.normal(0, 12, t.size)
    surge = t > 22
    gauge[surge] += 600 * np.sin(2 * np.pi * 6 * t[surge]) + rng.normal(0, 80, surge.sum())
    return P_ATM_DEFAULT, t, rpm, gauge


def read_serial(port, baud, duration):
    import serial  # pyserial
    p_atm = None
    ts, rpms, gauges = [], [], []
    with serial.Serial(port, baud, timeout=1) as s:      # opening the port resets the Nano
        print(f"listening on {port} @ {baud} (rig OFF until the ambient line arrives)")
        t0 = None
        try:
            while True:
                line = s.readline().decode(errors="replace").strip()
                if not line:
                    continue
                if line.startswith("AMBIENT,"):
                    try:
                        p_atm = float(line.split(",")[1])
                        print(f"ambient reference: {p_atm:.1f} Pa")
                    except ValueError:
                        pass
                    continue
                if line.startswith("ERROR"):
                    print("sketch reports:", line)
                    continue
                parts = line.split(",")
                if len(parts) != 2:
                    continue
                try:
                    r, g = float(parts[0]), float(parts[1])
                except ValueError:
                    continue
                now = time.time()
                if t0 is None:
                    t0 = now
                ts.append(now - t0); rpms.append(r); gauges.append(g)
                if duration and now - t0 >= duration:
                    break
        except KeyboardInterrupt:
            print("stopped by user")
    if p_atm is None:
        print(f"WARNING: no AMBIENT line seen; using default {P_ATM_DEFAULT:.0f} Pa")
        p_atm = P_ATM_DEFAULT
    return p_atm, np.array(ts), np.array(rpms), np.array(gauges)


def rolling_std(t, x, window_s):
    out = np.zeros_like(x)
    j = 0
    for i in range(len(x)):
        while t[i] - t[j] > window_s:
            j += 1
        out[i] = np.std(x[j:i + 1])
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--serial", help="COM port, e.g. COM9 (omit for a simulated run)")
    ap.add_argument("--baud", type=int, default=115200)
    ap.add_argument("--duration", type=float, default=0, help="seconds to log (0 = until Ctrl+C)")
    ap.add_argument("--window", type=float, default=WINDOW_S)
    ap.add_argument("--threshold", type=float, default=THRESHOLD_PA)
    a = ap.parse_args()

    if a.serial:
        p_atm, t, rpm, gauge = read_serial(a.serial, a.baud, a.duration)
    else:
        p_atm, t, rpm, gauge = simulate()
        print(f"simulated run; ambient reference: {p_atm:.1f} Pa")
    if len(t) < 2:
        sys.exit("not enough data lines received")

    pr = (p_atm + gauge) / p_atm
    sd = rolling_std(t, gauge, a.window)
    surge = sd > a.threshold
    onset = t[np.argmax(surge)] if surge.any() else None

    with open("rig_log.csv", "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["t_s", "rpm", "gauge_pa", "pr", "roll_std_pa", "surge"])
        for row in zip(t, rpm, gauge, pr, sd, surge):
            w.writerow([f"{row[0]:.3f}", f"{row[1]:.0f}", f"{row[2]:.1f}",
                        f"{row[3]:.5f}", f"{row[4]:.1f}", int(row[5])])

    fig, ax = plt.subplots(3, 1, figsize=(9, 8), sharex=True)
    ax[0].plot(t, pr, lw=0.8); ax[0].set_ylabel("PR")
    ax[0].set_title(f"Speed line log  (P_atm = {p_atm:.0f} Pa)")
    ax[1].plot(t, sd, lw=0.8); ax[1].axhline(a.threshold, color="r", ls="--", label="threshold")
    ax[1].set_ylabel(f"gauge std, {a.window:g} s [Pa]"); ax[1].legend()
    ax[2].plot(t, rpm, lw=0.8); ax[2].set_ylabel("RPM"); ax[2].set_xlabel("time [s]")
    if onset is not None:
        for x in ax:
            x.axvline(onset, color="k", ls=":")
    fig.tight_layout(); fig.savefig("rig_plot.png", dpi=120)

    rate = (len(t) - 1) / (t[-1] - t[0])
    print(f"{len(t)} samples, {rate:.1f} Hz, PR {pr.min():.4f}..{pr.max():.4f}, "
          f"mean RPM {rpm.mean():.0f}")
    print("surge onset:", f"{onset:.2f} s" if onset is not None else "none detected")
    print("wrote rig_log.csv, rig_plot.png")


if __name__ == "__main__":
    main()
