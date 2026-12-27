"""Deterministic strip-board simulator. It never enumerates or opens a port."""

from functools import lru_cache
from math import sin, cos, pi
import numpy as np
from .core import parse_sample
from .field import FieldProfile

HZ = 100
PERIOD = 16
MOTIONS = ("连续运笔", "垂直提按", "悬空转笔")
P0 = np.array([-86.0, 42.0, 1164.0])
H0 = np.array([18.0, -9.0, 36.0])
PROFILE = FieldProfile(12.0, P0, H0, np.array([0.65, 0.76, 0.84]), 600, 0.0)
# Start with a moving, loaded stroke. Times before zero fill the history.
STROKES = (
    (-0.72, 2.08, 253.0, 0.12, 1.26),
    (2.56, 4.03, 162.0, 2.31, 0.97),
    (4.46, 7.44, 292.0, -1.31, 2.36),
    (7.84, 9.02, 215.0, 0.74, 1.58),
    (9.42, 12.25, 279.0, 2.94, -2.2),
    (12.68, 14.65, 192.0, -2.6, 1.12),
)


def orientation(t, mode):
    """Roll, pitch and yaw of the board in the gravity frame (radians)."""
    u = t * 2 * pi / PERIOD
    if mode == 1:
        angles = (-79 + 2 * sin(4 * u), 6 + 2 * sin(3 * u), 3 * sin(2 * u))
    elif mode == 2:
        angles = (-62 + 15 * sin(2 * u), 19 * cos(2 * u), 74 * sin(2 * u))
    else:
        angles = (
            -62 + 8 * cos(3 * u) - 7 * sin(2 * u) + 2.2 * sin(7 * u),
            9 + 13 * sin(3 * u + 0.35) - 6 * sin(5 * u),
            17 * sin(2 * u) + 9 * sin(5 * u),
        )
    return np.radians(angles)


def _field(t, mode):
    r, p, y = orientation(t, mode)
    cr, sr, cp, sp, cy, sy = cos(r), sin(r), cos(p), sin(p), cos(y), sin(y)
    # Constant ambient field in world coordinates, seen by the rotating board.
    north, east = 19 * cy + 7 * sy, -19 * sy + 7 * cy
    return np.array(
        [
            cp * north - 37 * sp,
            sr * sp * north + cr * east + 37 * sr * cp,
            cr * sp * north - sr * east + 37 * cr * cp,
        ]
    )


def _load(t, mode):
    if mode == 1:
        a = ((1 - cos(pi * (t + 0.6))) / 2) ** 1.6
        return np.array([a * 23, -a * 15, a * 352])
    if mode == 0:
        t = (t + 0.72) % PERIOD - 0.72
        for start, end, peak, direction, sweep in STROKES:
            if start < t < end:
                u = (t - start) / (end - start)
                force = peak * sin(pi * u) ** 1.45 * (1 + 0.055 * sin(6 * pi * u))
                az = direction + sweep * (u - 0.2) + 0.11 * sin(2 * pi * u)
                return force * np.array([cos(az), sin(az), 0.60 + 0.18 * cos(pi * u)])
    return np.zeros(3)


def hover_height(t, mode):
    """Illustrative approach/release clearance, never inferred from real hardware."""
    if mode == 2:
        return 6.0
    if mode == 1:
        distance = max(0.0, abs((t + 0.6 + 1.0) % 2.0 - 1.0) - 0.72)
    else:
        t = (t + 0.72) % PERIOD - 0.72
        distance = min(max(start - t, t - end, 0.0) for start, end, *_ in STROKES)
    x = min(1.0, distance / 0.17)
    return 6.0 * x * x * (3.0 - 2.0 * x)


@lru_cache(maxsize=4)
def period_samples(mode=0):
    """Simulate raw signals at 100 Hz, holding each board reading for two frames."""
    cache = []
    for i in range(PERIOD * HZ):
        t = i / HZ
        r, p, _ = orientation(t, mode)
        dr, dp, dy = np.degrees((orientation(t + 0.005, mode) - orientation(t - 0.005, mode)) * HZ)
        # Sensor is fitted to the reverse of the PCB, Y and Z are inverted.
        accel = np.array([-sin(p), -sin(r) * cos(p), -cos(r) * cos(p)])
        gyro = np.array(
            [dr - dy * sin(p), -dp * cos(r) - dy * sin(r) * cos(p), dp * sin(r) - dy * cos(r) * cos(p)]
        )
        if i % 2 == 0:
            board = _field(t, mode) + 0.085 * np.sin(np.array([23.0, 47.0, 51.0]) * t)
        tip = P0 + PROFILE.matrix @ (board - H0) + _load(t, mode)
        tip += 0.57 * np.sin(np.array([129.0, 99.0, 79.0]) * t)
        cache.append((tip, board, accel, gyro))
    return cache


def snapshot(index, mode=0):
    """A regular firmware snapshot, including the IMU's independent timestamp."""
    tip, board, accel, gyro = period_samples(mode)[index % (PERIOD * HZ)]
    seq = index + PERIOD * HZ
    us = (seq + 1) * 10000
    fields = [seq, us, 1, *tip, 1, *board, 1, *accel, *gyro, 0, 0, 0, us - 540]
    return ",".join(str(v) if isinstance(v, int) else f"{v:.6f}" for v in fields)


def sample(index, mode=0):
    return parse_sample(snapshot(index, mode))
