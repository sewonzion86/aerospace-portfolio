"""Six-degree-of-freedom model of a quadcopter and a hexacopter.

Sewon Zion S, December 2026

An independent check of the Simulink models. The rigid body is fully nonlinear and
the control loop is closed through the motors: controller -> mixer -> motor limits
-> thrust and moments -> body. SI units; earth axes north, east, down.
"""
import numpy as np

G = 9.81
M, ARM = 0.468, 0.225                                # kg, m
INERTIA = np.array([4.856e-3, 4.856e-3, 8.801e-3])   # kg m2
KT, KQ = 2.98e-6, 1.14e-7                            # thrust and reaction torque per speed squared
T_MAX = 3.0                                          # N per motor, assumed limit


def allocation(n):
    """Matrix from motor thrusts to [T, Mx, My, Mz] for n evenly spaced motors, first one in front."""
    a = 2 * np.pi * np.arange(n) / n                 # clockwise from the front, seen from above
    spin = -(-1.0) ** np.arange(n)
    return np.array([np.ones(n), -ARM * np.sin(a), ARM * np.cos(a), spin * KQ / KT])


def rotation(phi, theta, psi):
    cf, sf, ct, st, cp, sp = np.cos(phi), np.sin(phi), np.cos(theta), np.sin(theta), np.cos(psi), np.sin(psi)
    return np.array([[ct * cp, sf * st * cp - cf * sp, cf * st * cp + sf * sp],
                     [ct * sp, sf * st * sp + cf * cp, cf * st * sp - sf * cp],
                     [-st, sf * ct, cf * ct]])


def derivatives(x, thrust, moments):
    """State: position (3), Euler angles (3), body velocity (3), body rates (3)."""
    phi, theta, psi = x[3:6]
    v, w = x[6:9], x[9:12]
    R = rotation(phi, theta, psi)
    acc = np.array([0, 0, -thrust]) / M + R.T @ np.array([0, 0, G]) - np.cross(w, v)
    rate = (moments - np.cross(w, INERTIA * w)) / INERTIA
    euler = np.array([w[0] + (w[1] * np.sin(phi) + w[2] * np.cos(phi)) * np.tan(theta),
                      w[1] * np.cos(phi) - w[2] * np.sin(phi),
                      (w[1] * np.sin(phi) + w[2] * np.cos(phi)) / np.cos(theta)])
    return np.concatenate([R @ v, euler, acc, rate])


# proportional and derivative gains of the improved controller: height, roll, pitch, yaw
GAINS = np.array([[4.5, 2.6], [1.10, 0.115], [1.10, 0.115], [0.30, 0.090]])


def simulate(n_motors=4, command=(1.0, 0.1, 0.1, 0.2), t_step=1.0, t_end=10.0, dt=0.002, smooth=0.12, goto=None):
    """Step in height (m, up), roll, pitch and yaw (rad). Returns time, states and motor thrusts.

    smooth  time constant of the command filter (s)
    goto    (x, y) in m: an outer position loop sets roll and pitch and flies there
    """
    B = allocation(n_motors)
    B_inv = np.linalg.pinv(B)                        # least-norm mixer
    x, ref = np.zeros(12), np.zeros(4)
    T, X, F = np.arange(0, t_end, dt), [], []
    for t in T:
        target = np.array(command) * (t >= t_step)
        if goto is not None:                         # position error -> wanted acceleration -> tilt
            ve = rotation(*x[3:6]) @ x[6:9]
            aim = np.array(goto) * (t >= t_step)
            ax, ay = 1.0 * (aim - x[:2]) - 1.8 * ve[:2]
            c, s = np.cos(x[5]), np.sin(x[5])
            target[1:3] = np.clip([(-s * ax + c * ay) / G, -(c * ax + s * ay) / G], -0.25, 0.25)
        ref += (target - ref) * dt / smooth
        height, climb = -x[2], -(rotation(*x[3:6]) @ x[6:9])[2]
        y, rate = np.array([height, *x[3:6]]), np.array([climb, *x[9:12]])
        u = GAINS[:, 0] * (ref - y) - GAINS[:, 1] * rate   # derivative acts on the measurement
        u[0] = (u[0] + M * G) / (np.cos(x[3]) * np.cos(x[4]))
        f = np.clip(B_inv @ u, 0, T_MAX)
        out = B @ f
        X.append(x.copy())
        F.append(f)
        k1 = derivatives(x, out[0], out[1:])
        k2 = derivatives(x + dt / 2 * k1, out[0], out[1:])
        k3 = derivatives(x + dt / 2 * k2, out[0], out[1:])
        k4 = derivatives(x + dt * k3, out[0], out[1:])
        x = x + dt / 6 * (k1 + 2 * k2 + 2 * k3 + k4)
    return T, np.array(X), np.array(F)


def hover_speed(n):
    return np.sqrt(M * G / (n * KT))


if __name__ == "__main__":
    np.set_printoptions(precision=4, suppress=True)
    for n in (4, 6):
        B = allocation(n)
        print(f"{n} motors: hover {hover_speed(n):.1f} rad/s, mixer times allocation = identity: {np.allclose(B @ np.linalg.pinv(B), np.eye(4))}")
        print(np.linalg.pinv(B))
        t, x, f = simulate(n)
        for name, i, sign, goal in (("height", 2, -1, 1.0), ("roll", 3, 1, 0.1), ("pitch", 4, 1, 0.1), ("yaw", 5, 1, 0.2)):
            y = sign * x[:, i] / goal
            late = np.nonzero(np.abs(y - 1) > 0.02)[0][-1]
            print(f"  {name:7s} overshoot {max(0, y.max() - 1) * 100:5.1f} %   settled after {t[late] - 1:.2f} s")
        print(f"  final position x {x[-1, 0]:.1f} m, y {x[-1, 1]:.1f} m, motor thrust {f.min():.2f} to {f.max():.2f} N, final speed {np.sqrt(f[-1] / KT).round(1)}")
