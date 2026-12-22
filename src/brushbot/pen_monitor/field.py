"""Three unloaded poses determine one twist about the installed tip's Z axis."""
from dataclasses import dataclass
from functools import cached_property
from hashlib import sha256
import json
import math
import os
from pathlib import Path
from tempfile import NamedTemporaryFile

import numpy as np

from .core import Baseline, CalibrationError, Calibrator


# Board MLX raw XYZ -> nominal tip XYZ, using column vectors in microteslas.
BOARD_TO_NOMINAL_TIP = np.array([[0., 1., 0.], [0., 0., -1.], [-1., 0., 0.]])
FORMAT = 'penscope/board-y-negz-negx/tip-z/v1'


def tip_matrix(degrees):
    angle = math.radians(degrees)
    c, s = math.cos(angle), math.sin(angle)
    return np.array([[c, -s, 0.], [s, c, 0.], [0., 0., 1.]]) @ BOARD_TO_NOMINAL_TIP


@dataclass
class Pose:
    pen: np.ndarray
    board: np.ndarray
    centers: tuple[np.ndarray, np.ndarray]



class PoseCapture(Calibrator):
    def __init__(self, host_time):
        super().__init__(host_time, mode='pen')

    def feed(self, sample, now):
        if not sample.board_ok:
            raise CalibrationError('板载霍尔数据中断，请重采当前姿态')
        if super().feed(sample, now) is None:
            return None
        # The board is sampled at up to 50 Hz, even in a 333 Hz USB stream.
        # Give successive 50 ms intervals equal weight in each pose.
        groups = {}
        for frame in self.samples:
            index = int((frame.t - self.samples[0].t + 1e-7) / .05)
            groups.setdefault(index, []).append(frame)
        pen = np.array([np.mean([s.pen for s in group], axis=0) for group in groups.values()])
        board = np.array([np.mean([s.board for s in group], axis=0) for group in groups.values()])
        if len(pen) < 30:
            raise CalibrationError('采样不足，请重采当前姿态')
        gyros = [np.linalg.norm(s.gyro) for s in self.samples if s.imu_ok]
        if gyros and np.percentile(gyros, 90) > 10:
            raise CalibrationError('检测到转笔，请停稳后重采当前姿态')
        for rows in (board, pen):
            if np.max(rows.std(0)) > 8 or np.linalg.norm(rows[-10:].mean(0)-rows[:10].mean(0)) > 6:
                raise CalibrationError('磁场仍在变化，请保持空载、停稳后重采')
        return Pose(np.asarray([s.pen for s in self.samples]), np.asarray([s.board for s in self.samples]),
                    (pen.mean(0), board.mean(0)))


def pose_difference(first, other):
    p0, h0 = first.centers
    p1, h1 = other.centers
    q = BOARD_TO_NOMINAL_TIP @ (h1 - h0)
    p = p1 - p0
    if min(np.linalg.norm(q[:2]), np.linalg.norm(p[:2])) < 12:
        raise CalibrationError('姿态变化不足，请把笔明显转开或倾斜后重采')
    return q, p


def estimate_angle(first, second):
    q, p = pose_difference(first, second)
    degrees = math.degrees(math.atan2(q[0]*p[1]-q[1]*p[0], q[:2] @ p[:2]))
    return degrees


def check_prediction(a, b, matrix):
    q, p = pose_difference(a, b)
    prediction = matrix @ (b.centers[1] - a.centers[1])
    error = np.linalg.norm(p - prediction)
    # The residual must be substantially smaller than the unloaded signal
    # being removed. Check axial agreement as well as the estimated XY twist.
    if error > min(.40 * np.linalg.norm(p), max(4., .32 * np.linalg.norm(q[:2]))):
        raise CalibrationError('两颗霍尔的变化不匹配，请保持笔头悬空，远离磁性物体后重采')
    return float(error)


@dataclass
class FieldProfile:
    angle: float
    pen: np.ndarray
    board: np.ndarray
    sigma: np.ndarray
    count: int
    validation_error: float

    @cached_property
    def matrix(self):
        return tip_matrix(self.angle)

    def baseline(self):
        return Baseline(self.pen.copy(), self.sigma.copy(), np.zeros(3), np.zeros(3),
                        self.count, board=self.board.copy())

    def as_dict(self):
        return dict(angle_deg=self.angle, pen=self.pen.tolist(), board=self.board.tolist(),
                    sigma=self.sigma.tolist(), count=self.count, validation_uT=self.validation_error)

    @classmethod
    def fit(cls, first, second, third):
        angle = estimate_angle(first, second)
        matrix = tip_matrix(angle)
        check_prediction(first, second, matrix)
        q, _ = pose_difference(first, second)
        v, _ = pose_difference(first, third)
        area = abs(q[0]*v[1]-q[1]*v[0])
        if area < .22 * np.linalg.norm(q[:2]) * np.linalg.norm(v[:2]):
            raise CalibrationError('第三姿态方向太接近前两个，请换个方向或倾斜笔杆')
        error = max(check_prediction(first, third, matrix), check_prediction(second, third, matrix))
        poses = (first, second, third)
        p0, h0 = np.mean([pose.centers for pose in poses], axis=0)
        residuals = [p.pen - p.board @ matrix.T for p in poses]
        # Preserve the noise of the actual raw USB measurements for the contact threshold.
        # PoseCapture's time-bin averages serve only the fit, not this estimate.
        sigma = np.sqrt(np.mean([np.var(r, axis=0) for r in residuals], axis=0))
        return cls(angle, p0, h0, sigma, sum(len(r) for r in residuals), error)


def device_key(port, devices):
    for item in devices:
        if item.device.replace('/dev/tty.', '/dev/cu.') == port.replace('/dev/tty.', '/dev/cu.'):
            if item.serial_number and item.vid is not None and item.pid is not None:
                return f'usb:{item.vid:04x}:{item.pid:04x}:{item.serial_number}'
    # No serial number: the port cannot reliably identify a different assembly.
    return None


def profile_path(directory, key):
    return Path(directory) / (sha256(key.encode()).hexdigest() + '.json')


def save_profile(directory, key, profile):
    path = profile_path(directory, key)
    path.parent.mkdir(parents=True, exist_ok=True)
    payload = dict(format=FORMAT, device=key, **profile.as_dict())
    tmp = None
    try:
        with NamedTemporaryFile('w', dir=path.parent, delete=False, encoding='utf-8') as f:
            tmp = Path(f.name)
            json.dump(payload, f, indent=2, allow_nan=False)
            f.flush()
            os.fsync(f.fileno())
        os.replace(tmp, path)
    finally:
        if tmp is not None:
            tmp.unlink(missing_ok=True)


def load_profile(directory, key):
    try:
        data = json.loads(profile_path(directory, key).read_text(encoding='utf-8'))
    except FileNotFoundError:
        return None
    if not isinstance(data, dict) or data.get('format') != FORMAT or data.get('device') != key:
        raise ValueError('标定文件与本设备或坐标系不匹配')
    try:
        vectors = [np.asarray(data[k], dtype=float) for k in ('pen', 'board', 'sigma')]
        angle, error = float(data['angle_deg']), float(data['validation_uT'])
        count = data['count']
        if (any(v.shape != (3,) or not np.isfinite(v).all() for v in vectors)
                or np.any(vectors[2] < 0) or not -180 <= angle <= 180
                or not 0 <= error < math.inf or type(count) is not int or count < 3):
            raise ValueError
    except (KeyError, TypeError, ValueError, OverflowError) as exc:
        raise ValueError('标定文件内容无效') from exc
    return FieldProfile(angle, *vectors, count, error)
