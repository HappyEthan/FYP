"""Hardware-independent parsing, unloaded calibration, and gravity-referenced attitude.

Quaternion order is w,x,y,z; q maps IMU body coordinates to world coordinates.
Acceleration is never baseline-subtracted: it supplies the gravity reference.
"""
from dataclasses import dataclass
import math
import numpy as np

# PCB top view: +X across the width to the right, +Y USB -> pen tip,
# +Z out of the U1/top face. U3 is on layer 2. ST Fig.4 and U3 pad
# positions give X: pin1->11, Y: pin4->1, Z: out of the bottom face.
SENSOR_TO_BOARD = np.diag([1., -1., -1.])


@dataclass(frozen=True)
class Sample:
    seq: int
    t: float
    pen_ok: bool
    pen: np.ndarray
    board_ok: bool
    board: np.ndarray
    imu_ok: bool
    accel: np.ndarray
    gyro: np.ndarray
    errors: tuple[int, int, int]
    imu_t: float | None = None


def parse_sample(line: str) -> Sample | None:
    """Reject malformed frames; a sensor's NaN/failure invalidates only that sensor."""
    fields = line.strip().split(',')
    if len(fields) not in (20,21):
        return None
    try:
        v = np.array([float(x) for x in fields])
        for i in ((0, 1, 17, 18, 19, 20) if len(v)==21 else (0, 1, 17, 18, 19)):
            if not math.isfinite(v[i]) or v[i] < 0 or v[i] != int(v[i]):
                return None
        if any(v[i] not in (0, 1) for i in (2, 6, 10)):
            return None
        return Sample(int(v[0]), v[1] / 1e6,
                      bool(v[2]) and bool(np.isfinite(v[3:6]).all()), v[3:6],
                      bool(v[6]) and bool(np.isfinite(v[7:10]).all()), v[7:10],
                      bool(v[10]) and bool(np.isfinite(v[11:17]).all()),
                      v[11:14], v[14:17], tuple(int(x) for x in v[17:20]), v[20]/1e6 if len(v)==21 and math.isfinite(v[20]) else None)
    except (ValueError, OverflowError):
        return None


def multiply(a, b):
    w, x, y, z = a
    W, X, Y, Z = b
    return np.array([w*W-x*X-y*Y-z*Z, w*X+x*W+y*Z-z*Y,
                     w*Y-x*Z+y*W+z*X, w*Z+x*Y-y*X+z*W])


def rotation(q):
    w, x, y, z = q
    return np.array([[1-2*(y*y+z*z), 2*(x*y-z*w), 2*(x*z+y*w)],
                     [2*(x*y+z*w), 1-2*(x*x+z*z), 2*(y*z-x*w)],
                     [2*(x*z-y*w), 2*(y*z+x*w), 1-2*(x*x+y*y)]])


def gravity_quaternion(a):
    ax, ay, az = a
    roll = math.atan2(ay, az)
    pitch = math.atan2(-ax, math.hypot(ay, az))
    cr, sr = math.cos(roll/2), math.sin(roll/2)
    cp, sp = math.cos(pitch/2), math.sin(pitch/2)
    return np.array([cr*cp, sr*cp, cr*sp, -sr*sp])


class Attitude:
    """Gyro integration with proportional gravity correction (Mahony IMU form).

    No magnetic heading is used. Yaw is relative and may drift. Reject gaps and
    acceleration magnitudes far from gravity, not just malformed serial frames.
    """
    def __init__(self, sensor_to_body=None):
        self.sensor_to_body = np.eye(3) if sensor_to_body is None else np.asarray(sensor_to_body)
        self.q = np.array([1., 0., 0., 0.])
        self.bias = np.zeros(3)
        self.last_t = None
        self.initialized = False

    def update(self, sample):
        if not sample.imu_ok:
            self.last_t = None
            return False
        accel = self.sensor_to_body @ sample.accel
        norm = np.linalg.norm(accel)
        if not self.initialized:
            if not .75 < norm < 1.25:
                return False
            self.q = gravity_quaternion(accel)
            self.initialized = True
        imu_t = sample.imu_t if sample.imu_t is not None else sample.t
        if self.last_t is not None and imu_t <= self.last_t:
            return True
        dt = imu_t - self.last_t if self.last_t is not None else 0
        self.last_t = imu_t
        if not 0 < dt <= .2:
            return True
        omega = np.radians(self.sensor_to_body @ (sample.gyro - self.bias))
        if .85 < norm < 1.15:
            estimated = rotation(self.q).T @ np.array([0., 0., 1.])
            omega += 1.6 * np.cross(accel / norm, estimated)
        speed = np.linalg.norm(omega)
        if speed > 1e-12:
            half = speed * dt / 2
            dq = np.r_[math.cos(half), omega / speed * math.sin(half)]
            self.q = multiply(self.q, dq)
            self.q /= np.linalg.norm(self.q)
        return True

    def calibrate(self, bias, accel):
        self.bias = np.asarray(bias).copy()
        self.q = gravity_quaternion(self.sensor_to_body @ accel)
        self.initialized = True
        self.last_t = None

    @property
    def world_matrix(self):
        """Gravity-referenced roll/pitch, yaw relative to initialization/calibration."""
        return rotation(self.q)

    @property
    def matrix(self):
        return self.world_matrix

    @property
    def angles(self):
        return matrix_angles(self.matrix)


def brush_heading(pose):
    """Azimuth of the transverse brush frame after leveling the tip-down shaft.

    Board +Y points to the tip. The lateral pair (+X, +Z) spans a plane
    with normal -Y. Its closest in-plane rotation after horizontal projection
    has angle atan2(b-c, a+d), avoiding Euler yaw near steep writing angles.
    Leveling has no unique heading with the tip pointing straight up.
    """
    cosine = pose[0, 0] + pose[1, 2]
    sine = pose[1, 0] - pose[0, 2]
    if math.hypot(cosine, sine) < .004:  # within about 5 degrees of tip-up
        return None
    return math.degrees(math.atan2(sine, cosine))


def matrix_angles(r):
    return np.degrees([math.atan2(r[2, 1], r[2, 2]),
                       math.asin(float(np.clip(-r[2, 0], -1, 1))),
                       math.atan2(r[1, 0], r[0, 0])])


@dataclass
class Baseline:
    pen: np.ndarray
    sigma: np.ndarray
    gyro: np.ndarray
    accel: np.ndarray
    count: int
    warning: str = ""
    board: np.ndarray | None = None

    def as_dict(self):
        return {k: v.tolist() if isinstance(v, np.ndarray) else v
                for k, v in vars(self).items()}


class CalibrationError(ValueError):
    pass


class CalibrationMotionError(CalibrationError):
    pass


class Calibrator:
    """Two seconds of live samples; pen uses mean, IMU requires stillness."""
    duration = 2.0

    def __init__(self, host_time, mode='both'):
        if mode not in ('pen','imu','both'):
            raise ValueError(mode)
        self.mode = mode
        self.started = host_time
        self.samples = []
        self.arrivals = []

    @property
    def progress(self):
        if len(self.samples) < 2:
            return 0.
        return min(1., (self.samples[-1].t-self.samples[0].t)/self.duration)

    def feed(self, s, now):
        if (self.mode != 'imu' and not s.pen_ok) or (self.mode != 'pen' and not s.imu_ok):
            raise CalibrationError('传感器读数无效，请检查连接后重试')
        if self.samples:
            prev = self.samples[-1]
            dt, dh = s.t-prev.t, now-self.arrivals[-1]
            if s.seq != prev.seq + 1 or not 0 < dt <= .15 or dh > .3:
                raise CalibrationError('采样中断，未更改原基线')
        self.samples.append(s)
        self.arrivals.append(now)
        if self.progress < 1:
            return None
        device_span = s.t-self.samples[0].t
        host_span = now-self.arrivals[0]
        if len(self.samples) < 35 or abs(host_span-device_span) > .25:
            raise CalibrationError('数据积压或有效样本不足，请重试')
        p = np.array([x.pen for x in self.samples])
        a = np.array([x.accel for x in self.samples])
        g = np.array([x.gyro for x in self.samples])
        drift = np.linalg.norm(p[-10:].mean(0)-p[:10].mean(0))
        warning = ''
        if self.mode != 'pen':
            accel_spread = float(np.max(a.std(0)))
            gyro_spread = float(np.max(g.std(0)))
            gyro_mean = float(np.linalg.norm(g.mean(0)))
            if (accel_spread > .08 or gyro_spread > 3 or gyro_mean > 8
                    or np.max(np.linalg.norm(g, axis=1)) > 12
                    or not .85 < np.linalg.norm(a.mean(0)) < 1.15):
                raise CalibrationMotionError('IMU 未校准：检测到明显运动，请放下板子')
            if accel_spread > .025 or gyro_spread > .8 or gyro_mean > 8:
                warning = '采样有轻微运动；已按均值校准，如静止后仍漂移请重新校准'
        if self.mode != 'imu':
            # Pen-only zero uses the measured mean, matching the exhibition monitor.
            # Variability is advisory; never automatically track the baseline afterward.
            sigma = p.std(0)
            noise_limit = min(40., max(15., .005*np.linalg.norm(p.mean(0))))
            drift_limit = max(12., 3*np.linalg.norm(sigma)/math.sqrt(10))
            if np.max(sigma) > noise_limit or drift > drift_limit:
                warning = f'采样波动 {np.max(sigma):.1f} µT，首尾差 {drift:.1f} µT；如未空载请重新归零'
                if self.mode == 'both':
                    raise CalibrationError('笔头未归零：'+warning)
        reference = [x.board for x in self.samples if x.board_ok]
        board = np.mean(reference, axis=0) if len(reference) >= 35 and self.mode != 'imu' else None
        return Baseline(p.mean(0), p.std(0), g.mean(0), a.mean(0), len(p), warning, board)


class SettledImuCalibrator(Calibrator):
    """Average a fresh 2s window; tolerate small movements, retry obvious motion."""
    timeout = 15.

    def __init__(self, host_time):
        super().__init__(host_time, mode='imu')
        self.waiting_for_still = False

    def feed(self, s, now):
        if now-self.started > self.timeout:
            raise CalibrationError('IMU 未校准：15 秒内未获得连续静止数据')
        # Clicking or setting down the board can disturb the first few samples.
        if now-self.started < .35:
            return None
        try:
            return super().feed(s, now)
        except CalibrationMotionError:
            self.waiting_for_still = True
            self.samples.pop(0)
            self.arrivals.pop(0)
            return None


class DirectionFilter:
    """Short time-constant display smoothing; never changes baseline or raw curves."""
    def __init__(self):
        self.value = None
        self.t = None

    def reset(self, value=None, t=None):
        self.value = None if value is None else np.asarray(value).copy()
        self.t = t

    def update(self, value, t):
        dt = t-self.t if self.t is not None else 0
        if self.value is not None and self.t is not None and dt == 0:
            return self.value
        if self.value is None or not 0 < dt < .25:
            self.value = np.asarray(value).copy()
        else:
            alpha = 1-math.exp(-dt/.10)
            self.value += alpha*(value-self.value)
        self.t = t
        return self.value


def expanded_scale(current, magnitude, deadzone):
    """Only expand, in 1/2/5 steps. No shrinking or altering measured values."""
    target = max(current, 1.2*magnitude, 5*deadzone)
    decade = 10**math.floor(math.log10(max(1.,target)))
    for n in (1,2,5,10):
        if n*decade >= target:
            return min(50000.,float(n*decade))


def direction(delta, sigma, axes=(0, 1), invert_x=False, invert_y=False, angle=0, snap_to_zero=True):
    v = np.asarray(delta)[list(axes)].copy()
    v *= [-1 if invert_x else 1, -1 if invert_y else 1]
    theta = math.radians(angle)
    v = np.array([[math.cos(theta), -math.sin(theta)],
                  [math.sin(theta), math.cos(theta)]]) @ v
    threshold = max(1., 3*np.linalg.norm(np.asarray(sigma)[list(axes)]))
    magnitude = float(np.linalg.norm(v))
    # Curves retain all corrected measurements; only the indicator has a dead zone.
    if snap_to_zero and magnitude <= threshold:
        return np.zeros(2), None, magnitude, threshold
    return v, math.degrees(math.atan2(v[1], v[0])) % 360, magnitude, threshold
