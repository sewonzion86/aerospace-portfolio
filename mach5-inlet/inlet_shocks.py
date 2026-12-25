"""Oblique-shock hand calculation for a three-ramp inlet.

    python inlet_shocks.py            the inlet of the report: 7.6 + 7.0 + 9.4 degrees at Mach 5

Gives the flow behind each ramp, the ramp corners that make all three shocks meet at the cowl lip, and the area limits
that decide whether the inlet starts. Perfect gas with gamma = 1.4, no viscosity.
"""
import math

GAMMA = 1.4


def turn_angle(mach, beta):
    """Flow turn (rad) behind a shock at angle beta (rad) to the flow."""
    n = mach * math.sin(beta)
    return math.atan(2 / math.tan(beta) * (n * n - 1) / (mach * mach * (GAMMA + math.cos(2 * beta)) + 2))


def shock_angle(mach, theta):
    """Weak shock angle (rad) that turns the flow by theta (rad). Raises ValueError when the shock would detach."""
    low, high = math.asin(1 / mach), math.pi / 2
    # The turn grows from zero at the Mach angle to a maximum, then falls. Find the maximum, then bisect below it.
    a, b = low, high
    for _ in range(100):
        c, d = a + (b - a) / 3, b - (b - a) / 3
        a, b = (c, b) if turn_angle(mach, c) < turn_angle(mach, d) else (a, d)
    top = (a + b) / 2
    if theta > turn_angle(mach, top):
        raise ValueError(f"A turn of {math.degrees(theta):.1f} deg detaches the shock at Mach {mach:g}")
    a, b = low, top
    for _ in range(100):
        c = (a + b) / 2
        a, b = (c, b) if turn_angle(mach, c) < theta else (a, c)
    return (a + b) / 2


def total_pressure_ratio(n):
    """Total pressure behind / ahead of a shock with normal Mach number n."""
    g = GAMMA
    return ((g + 1) * n * n / ((g - 1) * n * n + 2)) ** (g / (g - 1)) * ((g + 1) / (2 * g * n * n - (g - 1))) ** (1 / (g - 1))


def oblique_shock(mach, theta):
    """Return shock angle (rad), Mach number behind, pressure ratio and total-pressure ratio."""
    g, beta = GAMMA, shock_angle(mach, theta)
    n = mach * math.sin(beta)
    behind = math.sqrt((1 + (g - 1) / 2 * n * n) / (g * n * n - (g - 1) / 2)) / math.sin(beta - theta)
    return beta, behind, 1 + 2 * g / (g + 1) * (n * n - 1), total_pressure_ratio(n)


def area_over_throat(mach):
    """A/A* of isentropic flow."""
    g = GAMMA
    return 1 / mach * (2 / (g + 1) * (1 + (g - 1) / 2 * mach * mach)) ** ((g + 1) / (2 * (g - 1)))


def kantrowitz_limit(mach):
    """Smallest throat area / entry area at which a normal shock can still be swallowed, so the inlet starts by itself."""
    return 1 / (total_pressure_ratio(mach) * area_over_throat(mach))


def isentropic_limit(mach):
    """Smallest throat area / entry area that supersonic flow can pass at all."""
    return 1 / area_over_throat(mach)


def ramps(mach, turns_deg):
    """Follow the flow over the ramps. Returns one dict per ramp."""
    out, p, p0, angle = [], 1.0, 1.0, 0.0
    for turn in turns_deg:
        beta, behind, rise, loss = oblique_shock(mach, math.radians(turn))
        p, p0 = p * rise, p0 * loss
        out.append(dict(turn=turn, shock=math.degrees(beta) + angle, mach=behind, pressure=p, total_pressure=p0))
        mach, angle = behind, angle + turn
    return out


def corners(mach, turns_deg, lip_x):
    """Corner points (x, y) of the ramps for which every shock passes through a cowl lip at distance lip_x."""
    flow = ramps(mach, turns_deg)
    lip = (lip_x, lip_x * math.tan(math.radians(flow[0]["shock"])))
    points, angle = [(0.0, 0.0)], 0.0
    for ramp, nxt in zip(flow, flow[1:]):
        angle += ramp["turn"]
        (x0, y0), wall, shock = points[-1], math.tan(math.radians(angle)), math.tan(math.radians(nxt["shock"]))
        x = (lip[1] - y0 + wall * x0 - shock * lip[0]) / (wall - shock)
        points.append((x, y0 + wall * (x - x0)))
    return points, lip


if __name__ == "__main__":
    MACH, TURNS = 5.0, (7.6, 7.0, 9.4)
    print(f"Mach {MACH:g}, ramps {' + '.join(map(str, TURNS))} deg\n")
    print("ramp   shock angle    Mach   pressure   total pressure")
    for i, r in enumerate(ramps(MACH, TURNS), 1):
        print(f"{i:4d} {r['shock']:10.1f} deg {r['mach']:7.2f} {r['pressure']:9.2f} {r['total_pressure']:12.3f}")
    points, lip = corners(MACH, TURNS, 0.869)
    print("\ncorners (m):", ", ".join(f"({x:.3f}, {y:.3f})" for x, y in points), f"  cowl lip ({lip[0]:.3f}, {lip[1]:.3f})")
    entry = ramps(MACH, TURNS)[-1]["mach"]
    print(f"\nAt the duct entry, Mach {entry:.2f}: starts by itself above {kantrowitz_limit(entry):.2f},"
          f" cannot run below {isentropic_limit(entry):.2f} (throat area / entry area)")
