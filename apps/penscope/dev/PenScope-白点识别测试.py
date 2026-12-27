#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""PenScope 独立白点识别测试。双击运行，所有检测逻辑均位于此文件。

默认读取 PenScope 已有相机偏好（只读），自身设置保存至 configs/白点识别测试设置.json。
ROI 在原图坐标下保存，旋转只影响预览。检测结果为原图像素 XY。
先打开相机，拖框选定工作区域。移开毛笔后点击「记录空桌面」，然后放回毛笔。
默认启用自适应阈值和局部跟踪，用户阈值为全局搜索的起始值。
相机曝光、增益为驱动原始数值，具体单位和可用范围取决于相机与后端。
--probe 10 可离线于界面运行真实相机 10 秒，只输出性能和设备参数，不保存图像。
--video 文件路径可回放本地历史录像；--list 仅枚举相机。
"""

from __future__ import annotations

import argparse
import json
import math
import multiprocessing as mp
import os
import queue
import sys
import time
from collections import deque
from dataclasses import dataclass
from hashlib import sha256
from pathlib import Path
from threading import Condition, Thread

ROOT = Path(__file__).resolve().parent
PROJECT = ROOT.parent
PREF_PATH = ROOT / "configs" / "白点识别测试设置.json"
OLD_PREF_PATH = ROOT / "configs" / "PenScope-设备设置.json"
LOCAL_PYTHON = PROJECT / ".venv-pen-monitor" / "Scripts" / "python.exe"
VISION_RUNTIME = Path(r"D:\毛笔视觉系统\runtime")


def use_project_python():
    if os.name == "nt" and sys.prefix == sys.base_prefix and LOCAL_PYTHON.is_file():
        if LOCAL_PYTHON.resolve() != Path(sys.executable).resolve():
            import subprocess

            raise SystemExit(
                subprocess.call([str(LOCAL_PYTHON), "-B", str(Path(__file__).resolve()), *sys.argv[1:]])
            )


if __name__ == "__main__":
    use_project_python()

os.environ.setdefault("OPENCV_VIDEOIO_MSMF_ENABLE_HW_TRANSFORMS", "0")
import numpy as np

try:
    import cv2
except ModuleNotFoundError as exc:
    if exc.name != "cv2" or not (VISION_RUNTIME / "cv2").is_dir():
        raise
    sys.path.append(str(VISION_RUNTIME))
    try:
        import cv2
    finally:
        sys.path.remove(str(VISION_RUNTIME))
cv2.setNumThreads(4)

DEFAULT_THRESHOLD = 165
DEFAULT_CONTRAST = 40
DEFAULT_MIN_DIAMETER = 6
DEFAULT_MAX_DIAMETER = 120
DEFAULT_ROI = (0.0, 0.0, 1.0, 1.0)
PREVIEW_MAX = 840
CIRCLE = np.column_stack(
    (
        np.cos(np.linspace(0, 2 * np.pi, 24, endpoint=False)),
        np.sin(np.linspace(0, 2 * np.pi, 24, endpoint=False)),
    )
)


def valid_roi(value):
    if isinstance(value, (list, tuple)) and len(value) == 4:
        try:
            x, y, r, b = map(float, value)
            if 0 <= x < r <= 1 and 0 <= y < b <= 1 and r - x >= 0.015 and b - y >= 0.015:
                return x, y, r, b
        except (ValueError, TypeError):
            pass
    return DEFAULT_ROI


def roi_pixels(roi, width, height):
    x, y, r, b = valid_roi(roi)
    return (
        max(0, math.floor(x * width)),
        max(0, math.floor(y * height)),
        min(width, math.ceil(r * width)),
        min(height, math.ceil(b * height)),
    )


def read_dict(path):
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
        return data if isinstance(data, dict) else {}
    except (OSError, ValueError):
        return {}


def load_preferences():
    old = read_dict(OLD_PREF_PATH)
    own = read_dict(PREF_PATH)
    key = own.get("camera_key", old.get("camera", ""))
    default_roi = (
        old.get("crops", {}).get(key, DEFAULT_ROI) if isinstance(old.get("crops"), dict) else DEFAULT_ROI
    )
    p = dict(
        camera_key=key,
        index=0,
        backend="MSMF",
        size=old.get("size", [1920, 1080]),
        fps=old.get("fps", 30),
        rotation=old.get("rotation", 0),
        mirror=old.get("mirror", False),
        roi=default_roi,
        threshold=DEFAULT_THRESHOLD,
        contrast=DEFAULT_CONTRAST,
        min_diameter=DEFAULT_MIN_DIAMETER,
        max_diameter=DEFAULT_MAX_DIAMETER,
        fallback=True,
        background=True,
        mask=False,
        crop_only=False,
    )
    p.update(own)
    p["roi"] = valid_roi(p["roi"])
    p["digital_gain"] = (
        float(np.clip(p.get("digital_gain", 1.0), 0.5, 3.0))
        if isinstance(p.get("digital_gain", 1.0), (int, float))
        and math.isfinite(p.get("digital_gain", 1.0))
        else 1.0
    )
    return p


@dataclass(frozen=True)
class Dot:
    x: float
    y: float
    diameter: float
    contrast: float
    bright: float = 0.0
    dark: float = 0.0


@dataclass(frozen=True)
class Detection:
    dot: Dot | None
    state: str
    candidates: int
    threshold: int
    work_ms: float
    binary: np.ndarray | None = None
    mask_bounds: tuple | None = None
    method: str = "全局搜索"


class CentroidDetector:
    """逐帧测量亮斑质心，短期运动预测仅用来选择搜索窗口。"""

    def __init__(self):
        self.background = None
        self.reset_tracking()

    def reset_tracking(self):
        self.last = None
        self.last_stamp = None
        self.velocity = np.zeros(2, dtype=float)
        self.level = None
        self.geometry = None

    def remember_background(self, frame):
        self.background = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
        self.reset_tracking()

    def clear_background(self):
        self.background = None
        self.reset_tracking()

    @staticmethod
    def _unique_levels(levels):
        seen = set()
        for value in levels:
            value = int(np.clip(round(value), 25, 250))
            if value not in seen:
                seen.add(value)
                yield value

    @staticmethod
    def _adaptive_levels(gray, diameter, expected):
        """利用白点与较大邻域的亮度差估计当前帧阈值。"""
        side = max(3, int(round(diameter * 0.30)) | 1)
        surround = max(side + 2, int(round(diameter * 1.65)) | 1)
        core = cv2.blur(gray, (side, side))
        broad = cv2.blur(gray, (surround, surround))
        response = cv2.subtract(core, broad)
        # 允许目标偏离预测位置。距离只用于对多个亮斑排序。
        levels = []
        for _ in range(3):
            _, peak_value, _, peak = cv2.minMaxLoc(response)
            if peak_value < 12:
                break
            x, y = peak
            radius = max(5, round(diameter * 0.85))
            patch = gray[
                max(0, y - radius) : min(gray.shape[0], y + radius + 1),
                max(0, x - radius) : min(gray.shape[1], x + radius + 1),
            ]
            if patch.size:
                bright = float(core[y, x])
                dark = float(np.percentile(patch, 25))
                if bright - dark >= 24:
                    distance = math.hypot(x - expected[0], y - expected[1])
                    levels.append((peak_value - 0.14 * distance, dark + 0.57 * (bright - dark)))
            cv2.circle(response, peak, max(6, round(diameter * 0.65)), 0, -1)
        return [level for _, level in sorted(levels, reverse=True)]

    def detect(self, frame, settings, stamp=None):
        tick = time.perf_counter()
        stamp = tick if stamp is None else float(stamp)
        h, w = frame.shape[:2]
        selected = roi_pixels(settings["roi"], w, h)
        l, t, r, b = selected
        minimum = float(settings["min_diameter"])
        maximum = max(minimum, float(settings["max_diameter"]))
        gain = float(settings.get("digital_gain", 1.0))
        adaptive = bool(settings.get("fallback", True))
        geometry = (w, h, selected, minimum, maximum, gain, adaptive, bool(settings["background"]))
        if self.geometry != geometry:
            self.reset_tracking()
            self.geometry = geometry
        if self.last_stamp is not None and (stamp < self.last_stamp or stamp - self.last_stamp > 0.32):
            self.last = self.last_stamp = self.level = None
            self.velocity.fill(0)
        pad = int(0.75 * maximum) + 4
        x0, y0, x1, y1 = max(0, l - pad), max(0, t - pad), min(w, r + pad), min(h, b + pad)
        gray = cv2.cvtColor(frame[y0:y1, x0:x1], cv2.COLOR_BGR2GRAY)
        previous = None
        if settings["background"] and self.background is not None and self.background.shape == (h, w):
            previous = self.background[y0:y1, x0:x1]
        if gain != 1.0:
            gray = cv2.convertScaleAbs(gray, alpha=gain)
            if previous is not None:
                previous = cv2.convertScaleAbs(previous, alpha=gain)

        manual = int(settings["threshold"])
        dot = None
        state = "未识别"
        count = 0
        used = manual
        method = "全局搜索"
        bounds = (0, 0, gray.shape[1], gray.shape[0])

        def patch_bounds(center, radius):
            cx, cy = center - np.array([x0, y0])
            return (
                max(0, math.floor(cx - radius)),
                max(0, math.floor(cy - radius)),
                min(gray.shape[1], math.ceil(cx + radius)),
                min(gray.shape[0], math.ceil(cy + radius)),
            )

        def search(level, region, expected=None, reference=None, radius=None, *, reentry=False):
            a, c, d, e = region
            if d - a < 6 or e - c < 6:
                return None, "未识别", 0
            patch = gray[c:e, a:d]
            bg = previous[c:e, a:d] if previous is not None else None
            hit, phase, number = self._search(
                patch,
                bg,
                level,
                settings,
                selected,
                (x0 + a, y0 + c),
                minimum,
                maximum,
                expected=expected,
                reference=reference,
                radius=radius,
            )
            # 短暂丢点时，远处且反差较弱的亮物容易造成跳线。强白点仍可立即跨区重捕。
            if reentry and adaptive and hit is not None and self.last is not None:
                elapsed = stamp - self.last_stamp
                prediction = np.array([self.last.x, self.last.y]) + np.clip(
                    self.velocity * min(elapsed, 0.12), -150.0, 150.0
                )
                jump = math.hypot(hit.x - prediction[0], hit.y - prediction[1])
                if (
                    elapsed <= 0.26
                    and jump > max(90.0, 3.0 * self.last.diameter + 24.0)
                    and hit.dark > 105
                    and hit.contrast < max(65.0, settings["contrast"] + 15)
                ):
                    return None, "未识别", number
            return hit, phase, number

        # 锁定后，先在预测区域用上一帧由实际亮、暗像素估计的阈值。
        # 速度仅帮助选区，任何时刻的输出仍必须来自本帧像素。
        if adaptive and self.last is not None:
            dt = max(0.0, stamp - self.last_stamp)
            center = np.array([self.last.x, self.last.y])
            shift = np.clip(self.velocity * min(dt, 0.12), -150.0, 150.0)
            expected = center + shift
            radius = max(58.0, 2.2 * self.last.diameter + 24.0, math.hypot(*shift) + 44.0)
            radius = min(210.0, radius)
            region = patch_bounds(expected, radius + min(65.0, self.last.diameter))
            tried = set()
            for level in self._unique_levels([self.level if self.level is not None else manual]):
                tried.add(level)
                dot, state, count = search(level, region, expected, self.last.diameter, radius)
                used = level
            if dot is None:
                a, c, d, e = region
                patch = gray[c:e, a:d]
                if patch.size:
                    local = expected - np.array([x0 + a, y0 + c])
                    levels = self._adaptive_levels(patch, self.last.diameter, local)
                    levels += [manual, self.level - 28 if self.level is not None else manual - 30]
                    for level in self._unique_levels(levels):
                        if level in tried or any(abs(level - tested) < 7 for tested in tried):
                            continue
                        if len(tried) >= 3:
                            break
                        tried.add(level)
                        dot, state, count = search(level, region, expected, self.last.diameter, radius)
                        used = level
                        if dot is not None:
                            break
            if dot is not None:
                method = "局部自适应"
        if dot is None:
            # 局部失败首先在原图进行一轮搜索。进一步低阈值重搜先在半分辨率筛选，
            # 找到候选后再到原始像素局部精确测量，减少空场/丢点时的全区重复计算。
            # 重捕时优先验证最亮的候选，再按用户起始门槛做原图搜索。
            # 避免落在非目标的偏暗亮斑上。
            primary = max(manual, 205) if adaptive else manual
            used = int(np.clip(primary, 0, 255))
            tried_global = {used}
            dot, state, count = search(used, bounds, reentry=True)
            if dot is None and adaptive and state != "候选冲突":
                second = manual if manual < 205 else max(165, manual - 30)
                if abs(second - used) >= 7:
                    used = second
                    tried_global.add(used)
                    dot, state, count = search(used, bounds, reentry=True)
            if dot is None and adaptive and state != "候选冲突":
                levels = list(
                    self._unique_levels(
                        [manual, manual - 30, manual - 60, manual - 95, max(65, min(90, manual - 125))]
                    )
                )
                levels = [n for n in levels if all(abs(n - tested) >= 7 for tested in tried_global)]
                sh, sw = gray.shape[0] // 2, gray.shape[1] // 2
                if sh >= 30 and sw >= 30:
                    small = cv2.resize(gray, (sw, sh), interpolation=cv2.INTER_AREA)
                    bgsmall = (
                        cv2.resize(previous, (sw, sh), interpolation=cv2.INTER_AREA)
                        if previous is not None
                        else None
                    )
                    sx, sy = gray.shape[1] / sw, gray.shape[0] / sh
                    small_selected = ((l - x0) / sx, (t - y0) / sy, (r - x0) / sx, (b - y0) / sy)
                    quick = {**settings, "contrast": max(23.0, settings["contrast"] * 0.65)}
                    for level in levels:
                        coarse, phase, n = self._search(
                            small,
                            bgsmall,
                            level,
                            quick,
                            small_selected,
                            (0, 0),
                            max(3.0, minimum / 2.0),
                            maximum / 2.0,
                        )
                        if phase == "候选冲突":
                            state = phase
                            break
                        if coarse is None:
                            continue
                        center = np.array(
                            [x0 + (coarse.x + 0.5) * sx - 0.5, y0 + (coarse.y + 0.5) * sy - 0.5]
                        )
                        diameter = coarse.diameter * (sx + sy) * 0.5
                        region = patch_bounds(center, max(20.0, diameter * 1.7 + 12))
                        dot, state, count = search(
                            level,
                            region,
                            center,
                            max(4.0, diameter),
                            max(8.0, diameter * 0.65),
                            reentry=True,
                        )
                        used = level
                        if dot is not None:
                            break
                # 很小的斑点缩小后可能只有几个像素；保留一次原图低阈值补检。
                if dot is None and state != "候选冲突" and levels:
                    level = levels[min(1, len(levels) - 1)] if self.last is not None else levels[-1]
                    dot, state, count = search(level, bounds, reentry=True)
                    used = level
            if dot is not None:
                method = "全局重捕" if self.last is not None else "全局捕获"
        if dot is not None and adaptive:
            # 用本帧圆心和暗边的中间亮度重新计算局部质心，降低高阈值截断带来的跳动。
            target = int(np.clip(round((dot.bright + dot.dark) * 0.5), 25, 250))
            if abs(target - used) >= 14:
                center = np.array([dot.x, dot.y])
                region = patch_bounds(center, max(24.0, 1.65 * dot.diameter + 10))
                refined, _, _ = search(
                    target, region, center, dot.diameter, max(8.0, dot.diameter * 0.38)
                )
                if refined is not None and 0.55 <= refined.diameter / dot.diameter <= 1.8:
                    dot = refined
                    used = target
            self.level = int(np.clip(round((dot.bright + dot.dark) * 0.5), 25, 250))
        if dot is not None:
            measured = np.array([dot.x, dot.y])
            if self.last is not None and self.last_stamp is not None:
                elapsed = stamp - self.last_stamp
                if 0.008 <= elapsed <= 0.20 and method == "局部自适应":
                    v = (measured - np.array([self.last.x, self.last.y])) / elapsed
                    self.velocity = 0.35 * self.velocity + 0.65 * np.clip(v, -4500, 4500)
                else:
                    self.velocity.fill(0)
            self.last = dot
            self.last_stamp = stamp
        mask = None
        if settings["mask"]:
            _, mask = cv2.threshold(gray, used, 255, cv2.THRESH_BINARY)
        return Detection(
            dot, state, count, used, (time.perf_counter() - tick) * 1000, mask, (x0, y0, x1, y1), method
        )

    @staticmethod
    def _search(
        gray,
        background,
        threshold,
        settings,
        selected,
        origin,
        minimum,
        maximum,
        *,
        expected=None,
        reference=None,
        radius=None,
    ):
        _, mask = cv2.threshold(gray, threshold, 255, cv2.THRESH_BINARY)
        if gray.size > 120_000 and minimum >= 4:
            # 去除大区域中零碎亮噪点；局部精定位使用原像素。
            mask = cv2.medianBlur(mask, 3)
        contours, hierarchy = cv2.findContours(mask, cv2.RETR_CCOMP, cv2.CHAIN_APPROX_SIMPLE)
        options = []
        h, w = gray.shape
        ox, oy = origin
        left, top, right, bottom = selected
        # 只分析白色连通区域，而不把它们内部的暗孔当作白点候选。
        indices = np.flatnonzero(hierarchy[0, :, 3] < 0) if hierarchy is not None else ()
        for i in indices:
            contour = contours[i]
            x, y, bw, bh = cv2.boundingRect(contour)
            if min(bw, bh) < max(3, minimum * 0.45) or not minimum <= max(bw, bh) <= maximum:
                continue
            if min(bw, bh) < 0.24 * max(bw, bh):
                continue
            area = cv2.contourArea(contour)
            if area < max(8, minimum**2 * 0.19) or area / (bw * bh) < 0.38:
                continue
            moments = cv2.moments(contour)
            if moments["m00"] <= 0:
                continue
            cx = moments["m10"] / moments["m00"]
            cy = moments["m01"] / moments["m00"]
            if not (left <= cx + ox < right and top <= cy + oy < bottom):
                continue
            center = np.array([cx, cy])
            size = float(2 * math.sqrt(area / math.pi))
            distance = 0.0
            if expected is not None:
                distance = math.hypot(cx + ox - expected[0], cy + oy - expected[1])
                if distance > radius or not 0.45 <= size / reference <= 2.35:
                    continue
            offsets = CIRCLE * np.array([bw, bh]) * 0.5
            core = np.rint(center + 0.50 * offsets).astype(int)
            ring = np.rint(center + 1.39 * offsets).astype(int)
            if np.any(ring < 0) or np.any(ring >= np.array([w, h])):
                continue
            inside = gray[core[:, 1], core[:, 0]].astype(float)
            outside = gray[ring[:, 1], ring[:, 0]].astype(float)
            bright, dark = float(np.median(inside)), float(np.median(outside))
            contrast = bright - dark
            if (
                bright < threshold
                or contrast < settings["contrast"]
                or np.mean(inside - outside > 23) < 0.55
            ):
                continue
            if background is not None:
                old_core = background[core[:, 1], core[:, 0]].astype(float)
                old_ring = background[ring[:, 1], ring[:, 0]].astype(float)
                old_contrast = float(np.median(old_core) - np.median(old_ring))
                # 参考中原有亮斑即使整体曝光变化，也不会被当作新目标。
                if (
                    old_contrast >= max(24.0, 0.64 * contrast)
                    and np.mean(old_core - old_ring > 23) >= 0.50
                ):
                    continue
                changed = max(
                    np.mean(np.abs(inside - old_core) > 24), np.mean(np.abs(outside - old_ring) > 24)
                )
                if changed < 0.35 and contrast - old_contrast < 22:
                    continue
            score = contrast + 0.25 * bright + 0.15 * min(bw, bh) - 10 * (1 - min(bw, bh) / max(bw, bh))
            if expected is not None:
                score += 54 * (1 - distance / max(1.0, radius)) - 32 * abs(math.log(size / reference))
            dot = Dot(float(cx + ox), float(cy + oy), size, contrast, bright, dark)
            options.append((score, dot))
        if not options:
            return None, "未识别", 0
        options.sort(key=lambda item: item[0], reverse=True)
        best_score, best = options[0]
        for score, other in options[1:]:
            if best_score - score >= 12:
                break
            if math.hypot(other.x - best.x, other.y - best.y) > max(8, best.diameter * 0.45):
                return None, "候选冲突", len(options)
        return best, "已识别", len(options)


@dataclass(frozen=True)
class CameraDevice:
    index: int
    name: str
    key: str


def camera_list():
    """直接使用与 OpenCV MSMF 相同的 Media Foundation 枚举顺序，无须额外安装库。"""
    if os.name != "nt":
        raise OSError("请按编号选择相机")
    import ctypes as ct
    from uuid import UUID

    ole = ct.WinDLL("ole32")
    mf = ct.WinDLL("mf")
    platform = ct.WinDLL("mfplat")
    ptr, u32 = ct.c_void_p, ct.c_uint32

    def api(dll, name, result, *args):
        fn = getattr(dll, name)
        fn.restype, fn.argtypes = result, args
        return fn

    def guid(value):
        return (ct.c_ubyte * 16).from_buffer_copy(UUID(value).bytes_le)

    def method(obj, slot, result, *args):
        # IUnknown / IMFAttributes 在 Windows SDK 中的方法顺序。
        table = ct.cast(obj, ct.POINTER(ct.POINTER(ptr))).contents
        return ct.WINFUNCTYPE(result, ptr, *args)(table[slot])

    def check(hr):
        if hr < 0:
            raise OSError(f"Windows 相机枚举失败 (0x{hr & 0xFFFFFFFF:08X})")

    def release(obj):
        if obj:
            method(obj, 2, u32)(obj)

    free = api(ole, "CoTaskMemFree", None, ptr)

    def get_text(obj, key):
        data, size = ptr(), u32()
        read = method(obj, 13, ct.c_long, ptr, ct.POINTER(ptr), ct.POINTER(u32))
        try:
            if read(obj, key, ct.byref(data), ct.byref(size)) >= 0 and data:
                return ct.wstring_at(data, size.value)
            return ""
        finally:
            if data:
                free(data)

    # 仅在后台线程中创建 MTA。与视频流自身的启动/释放次数配对。
    initialize = api(ole, "CoInitializeEx", ct.c_long, ptr, u32)
    uninitialize = api(ole, "CoUninitialize", None)
    startup = api(platform, "MFStartup", ct.c_long, u32, u32)
    shutdown = api(platform, "MFShutdown", ct.c_long)
    create = api(platform, "MFCreateAttributes", ct.c_long, ct.POINTER(ptr), u32)
    enum = api(mf, "MFEnumDeviceSources", ct.c_long, ptr, ct.POINTER(ct.POINTER(ptr)), ct.POINTER(u32))
    source_type = guid("c60ac5fe-252a-478f-a0ef-bc8fa5f7cad3")
    video = guid("8ac3587a-4ae7-42d8-99e0-0a6013eef90f")
    friendly = guid("60d0e559-52f8-4fa2-bbce-acdb34a8ec01")
    symbolic = guid("58f0aad8-22bf-4f8a-bb3d-d2c4978c6e2f")
    attributes, array, count = ptr(), ct.POINTER(ptr)(), u32()
    check(initialize(None, 0))
    started = False
    try:
        check(startup(0x00020070, 0))
        started = True
        check(create(ct.byref(attributes), 1))
        check(method(attributes, 24, ct.c_long, ptr, ptr)(attributes, source_type, video))
        check(enum(attributes, ct.byref(array), ct.byref(count)))
        result = []
        for i in range(count.value):
            device = array[i]
            name = get_text(device, friendly).strip() or f"相机 {i}"
            identity = get_text(device, symbolic).casefold() or f"{name}@{i}"
            result.append(CameraDevice(i, name, sha256(identity.encode("utf-8")).hexdigest()))
        return result
    finally:
        if array:
            for i in range(count.value):
                release(array[i])
            free(array)
        release(attributes)
        if started:
            shutdown()
        uninitialize()


def open_camera(index, backend, size, fps, movie=None):
    if movie is not None:
        cap = cv2.VideoCapture(str(movie))
    else:
        api = {"MSMF": cv2.CAP_MSMF, "DSHOW": cv2.CAP_DSHOW}.get(backend, cv2.CAP_ANY)
        cap = cv2.VideoCapture(int(index), api)
    if not cap.isOpened():
        cap.release()
        raise RuntimeError("无法打开相机，请检查是否被其他程序占用或切换后端")
    if movie is None:
        try:
            w, h = map(int, size)
            if w and h:
                cap.set(cv2.CAP_PROP_FRAME_WIDTH, w)
                cap.set(cv2.CAP_PROP_FRAME_HEIGHT, h)
                if round(cap.get(cv2.CAP_PROP_FRAME_WIDTH)) != w:
                    cap.set(cv2.CAP_PROP_FRAME_WIDTH, w)
                if round(cap.get(cv2.CAP_PROP_FRAME_HEIGHT)) != h:
                    cap.set(cv2.CAP_PROP_FRAME_HEIGHT, h)
            if fps:
                cap.set(cv2.CAP_PROP_FPS, int(fps))
        except BaseException:
            cap.release()
            raise
    return cap


PROPERTIES = {
    "exposure": cv2.CAP_PROP_EXPOSURE,
    "gain": cv2.CAP_PROP_GAIN,
    "auto": cv2.CAP_PROP_AUTO_EXPOSURE,
}


def properties(cap):
    result = {}
    for name, key in PROPERTIES.items():
        try:
            value = float(cap.get(key))
            result[name] = value if math.isfinite(value) else None
        except Exception:
            result[name] = None
    return result


def apply_property(cap, name, value):
    prop = PROPERTIES[name]
    try:
        ok = bool(cap.set(prop, float(value)))
        readback = float(cap.get(prop))
        return {
            "name": name,
            "request": float(value),
            "accepted": ok,
            "readback": readback if math.isfinite(readback) else None,
        }
    except Exception as exc:
        return {
            "name": name,
            "request": float(value),
            "accepted": False,
            "readback": None,
            "error": type(exc).__name__,
        }


def percentiles(values):
    if not values:
        return [0.0, 0.0, 0.0]
    return [round(float(v), 3) for v in np.percentile(values, [50, 95, 99])]


def rate(stamps):
    return (
        (len(stamps) - 1) / (stamps[-1] - stamps[0])
        if len(stamps) > 1 and stamps[-1] > stamps[0]
        else 0.0
    )


def drain(q):
    while True:
        try:
            yield q.get_nowait()
        except queue.Empty:
            return


def packet_put(q, packet):
    try:
        q.put_nowait(packet)
    except queue.Full:
        pass


def publish_latest(q, packet):
    """预览排队时移除最旧一项，优先把当前检测结果送到界面。"""
    try:
        q.put_nowait(packet)
        return
    except queue.Full:
        pass
    try:
        q.get_nowait()
    except queue.Empty:
        pass
    try:
        q.put_nowait(packet)
    except queue.Full:
        pass


def preview_bgr(image, result, settings):
    h, w = image.shape[:2]
    if result.binary is not None:
        l, t, r, b = result.mask_bounds
        full = np.zeros((h, w), np.uint8)
        full[t:b, l:r] = result.binary
        display = cv2.cvtColor(full, cv2.COLOR_GRAY2BGR)
    else:
        gain = float(settings.get("digital_gain", 1.0))
        display = image if gain == 1.0 else cv2.convertScaleAbs(image, alpha=gain)
    ratio = min(1.0, PREVIEW_MAX / max(w, h))
    if ratio < 1.0:
        display = cv2.resize(
            display, (max(1, round(w * ratio)), max(1, round(h * ratio))), interpolation=cv2.INTER_AREA
        )
    return display


def camera_worker(config, commands, event_queue, results, stop):
    """隔离相机驱动。采集独立于识别，始终覆盖旧的未处理帧。"""
    detector = CentroidDetector()
    shared = Condition()
    active = {
        "frame": None,
        "sequence": 0,
        "stamp": 0.0,
        "settings": dict(config),
        "epoch": 0,
        "background_request": False,
        "capture_rate": 0.0,
    }
    cap = None
    stamps = deque(maxlen=61)
    movie = config.get("movie")
    failure = None
    worker = None

    def process_frames():
        sequence = 0
        detected = deque(maxlen=61)
        times = deque(maxlen=300)
        ages = deque(maxlen=300)
        analyzed = hits = skipped = 0
        last_epoch = -1
        while not stop.is_set():
            with shared:
                shared.wait_for(lambda: stop.is_set() or active["sequence"] > sequence, timeout=0.1)
                if stop.is_set():
                    break
                if active["sequence"] <= sequence:
                    continue
                frame = active["frame"]
                stamp, num = active["stamp"], active["sequence"]
                settings = dict(active["settings"])
                capture_rate = active["capture_rate"]
                epoch = active["epoch"]
                remember = active["background_request"]
                if remember:
                    active["background_request"] = False
            skipped += max(0, num - sequence - 1)
            sequence = num
            if epoch != last_epoch:
                detector.clear_background()
                last_epoch = epoch
            if remember:
                detector.remember_background(frame)
                packet_put(
                    event_queue, {"type": "background", "ready": True, "text": "空桌面参考已记录"}
                )
            start = time.perf_counter()
            try:
                result = detector.detect(frame, settings, stamp)
            except Exception as exc:
                packet_put(
                    event_queue, {"type": "error", "text": f"检测异常：{type(exc).__name__}: {exc}"}
                )
                continue
            end = time.perf_counter()
            times.append(result.work_ms)
            ages.append((end - stamp) * 1000)
            detected.append(end)
            analyzed += 1
            hits += int(result.dot is not None)
            meta = dict(
                sequence=num,
                stamp=stamp,
                completed=end,
                state=result.state,
                xy=None if result.dot is None else (result.dot.x, result.dot.y),
                diameter=None if result.dot is None else result.dot.diameter,
                contrast=None if result.dot is None else result.dot.contrast,
                candidates=result.candidates,
                used_threshold=result.threshold,
                method=result.method,
                roi=settings["roi"],
                size=frame.shape[1::-1],
                capture_fps=capture_rate,
                detector_fps=rate(detected),
                analyzed=analyzed,
                hits=hits,
                skipped=skipped,
                work_ms=result.work_ms,
                pcts=percentiles(times),
                age_pcts=percentiles(ages),
                background=detector.background is not None,
                mask=settings["mask"],
                settings_id=settings.get("settings_id", 0),
            )
            # 图像和测量以同一个消息发布，预览慢时允许跳过预览帧。
            display = None if config.get("headless") else preview_bgr(frame, result, settings)
            publish_latest(results, (meta, display))

    try:
        cap = open_camera(config["index"], config["backend"], config["size"], config["fps"], movie)
        packet_put(
            event_queue,
            {
                "type": "opened",
                "backend": cap.getBackendName(),
                "properties": None if movie else properties(cap),
                "reported_fps": cap.get(cv2.CAP_PROP_FPS),
            },
        )
        worker = Thread(target=process_frames, daemon=True)
        worker.start()
        failures = 0
        due = time.perf_counter()
        period = 1 / max(1.0, cap.get(cv2.CAP_PROP_FPS) or 30.0) if movie else 0
        while not stop.is_set():
            for cmd, data in drain(commands):
                if cmd == "settings":
                    with shared:
                        active["settings"].update(data)
                elif cmd == "background":
                    with shared:
                        active["background_request"] = True
                elif cmd == "clear_background":
                    with shared:
                        active["epoch"] += 1
                        active["background_request"] = False
                elif cmd == "property" and not movie:
                    info = apply_property(cap, *data)
                    packet_put(
                        event_queue, {"type": "property", "info": info, "properties": properties(cap)}
                    )
                    if info["accepted"]:
                        with shared:
                            active["epoch"] += 1
                            active["background_request"] = False
                elif cmd == "read_properties" and not movie:
                    packet_put(event_queue, {"type": "properties", "properties": properties(cap)})
                elif cmd == "driver_settings" and not movie:
                    ok = cap.set(cv2.CAP_PROP_SETTINGS, 1)
                    packet_put(
                        event_queue,
                        {"type": "note", "text": "驱动设置已返回" if ok else "驱动未提供设置面板"},
                    )
                    with shared:
                        active["epoch"] += 1
            if movie:
                if stop.wait(max(0.0, due - time.perf_counter())):
                    break
            ok, image = cap.read()
            stamp = time.perf_counter()
            if not ok or image is None:
                if movie:
                    packet_put(event_queue, {"type": "note", "text": "录像播放结束"})
                    break
                failures += 1
                if failures >= 10:
                    raise RuntimeError("相机连续返回空帧")
                stop.wait(0.03)
                continue
            failures = 0
            if image.ndim != 3 or image.shape[2] != 3:
                image = cv2.cvtColor(image, cv2.COLOR_GRAY2BGR)
            if movie:
                due = max(due + period, stamp)
            stamps.append(stamp)
            with shared:
                active["sequence"] += 1
                active["stamp"] = stamp
                active["frame"] = image
                active["capture_rate"] = rate(stamps)
                shared.notify()
    except Exception as exc:
        failure = str(exc)
        packet_put(event_queue, {"type": "error", "text": failure})
    finally:
        stop.set()
        with shared:
            shared.notify_all()
        if worker:
            worker.join(0.5)
        if cap is not None:
            cap.release()
        packet_put(event_queue, {"type": "closed", "text": failure or "相机已关闭"})


class CameraSession:
    def __init__(self, config):
        ctx = mp.get_context("spawn")
        self.commands = ctx.Queue()
        self.events = ctx.Queue(maxsize=64)
        self.results = ctx.Queue(maxsize=2)
        self.stop = ctx.Event()
        self.process = ctx.Process(
            target=camera_worker,
            args=(config, self.commands, self.events, self.results, self.stop),
            name="PenScope.DotCamera",
            daemon=True,
        )
        self.process.start()

    def command(self, name, data=None):
        if self.process.is_alive():
            self.commands.put((name, data))

    def close(self):
        self.stop.set()
        # Drain pending preview messages while the child flushes its feeder thread.
        end = time.perf_counter() + 0.65
        while self.process.is_alive() and time.perf_counter() < end:
            list(drain(self.results))
            self.process.join(0.03)
        if self.process.is_alive():
            self.process.terminate()
            self.process.join(0.6)
        if self.process.is_alive():
            self.process.kill()
            self.process.join(0.4)
        for q in (self.commands, self.events, self.results):
            q.cancel_join_thread()
            q.close()
        if not self.process.is_alive():
            self.process.close()


def probe(config, seconds, check_controls=False, check_background=False):
    """实机诊断使用同一采集、检测进程；只统计数据，不传输或保存画面。"""
    config = {**config, "headless": True, "mask": False}
    session = CameraSession(config)
    started = time.perf_counter()
    first = None
    last = None
    opened = None
    reports = []
    errors = []
    pending = deque()
    action_sent = None
    actions_started = False
    timing = []
    background_before = None
    try:
        while True:
            now = time.perf_counter()
            if first is None and now - started > 12:
                errors.append("12 秒内未收到检测结果")
                break
            if first is not None and now - first >= seconds and not pending and action_sent is None:
                break
            if now - started > seconds + 25:
                break
            for event in drain(session.events):
                if event["type"] == "opened":
                    opened = event
                    print("相机已打开", event, flush=True)
                elif event["type"] == "error":
                    errors.append(event["text"])
                    print(event["text"], flush=True)
                elif event["type"] == "property":
                    reports.append(event["info"])
                    action_sent = None
                    print("驱动参数测试", event["info"], flush=True)
            for meta, _ in drain(session.results):
                if first is None:
                    first = now
                last = meta
                timing.append(meta["work_ms"])
            if (
                check_controls
                and first is not None
                and now - first > 1.0
                and opened
                and not actions_started
                and not config.get("movie")
            ):
                actions_started = True
                props = opened["properties"]
                e, g, auto = props.get("exposure"), props.get("gain"), props.get("auto")
                # 仅小幅试调，然后立即恢复原始读数及自动曝光模式。
                if e is not None and e != 0 and -10000 < e < 100000 and auto in (0.0, 1.0):
                    trial = e - 1 if e < 0 else max(1.0, round(e * 0.9))
                    pending.extend([("exposure", trial), ("exposure", e), ("auto", auto)])
                if g is not None and 0 <= g < 10000:
                    pending.extend([("gain", g + 1), ("gain", g)])
            if (
                check_background
                and first is not None
                and now - first > min(3.0, seconds / 3)
                and background_before is None
                and last is not None
            ):
                background_before = dict(analyzed=last["analyzed"], hits=last["hits"])
                session.command("background")
            if pending and action_sent is None:
                action = pending.popleft()
                session.command("property", action)
                action_sent = now
            if action_sent is not None and now - action_sent > 3.0:
                errors.append("参数设置超时")
                action_sent = None
            if session.stop.is_set() and not session.process.is_alive():
                break
            time.sleep(0.008)
    finally:
        session.close()
    summary = dict(
        opened=opened,
        first_result_s=None if first is None else round(first - started, 3),
        final=last,
        property_tests=reports,
        errors=errors,
        seconds=seconds,
        background_before=background_before,
        note="仅统计真实相机画面上的检测输出，未标注实际白点，不作为正确率。",
    )
    print(json.dumps(summary, ensure_ascii=False, default=str), flush=True)
    return 0 if last is not None else 2


def oriented_point(x, y, rotation, mirror=False):
    for _ in range((rotation // 90) % 4):
        x, y = 1 - y, x
    if mirror:
        x = 1 - x
    return x, y


def original_point(x, y, rotation, mirror=False):
    if mirror:
        x = 1 - x
    for _ in range((rotation // 90) % 4):
        x, y = y, 1 - x
    return x, y


def oriented_roi(roi, rotation, mirror=False):
    a = oriented_point(roi[0], roi[1], rotation, mirror)
    b = oriented_point(roi[2], roi[3], rotation, mirror)
    return min(a[0], b[0]), min(a[1], b[1]), max(a[0], b[0]), max(a[1], b[1])


# %% Windows 可编辑界面
from PySide6.QtCore import Qt, QTimer, QRectF, QPointF, Signal
from PySide6.QtGui import QColor, QImage, QPainter, QPen, QFont
from PySide6.QtWidgets import (
    QApplication,
    QMainWindow,
    QWidget,
    QVBoxLayout,
    QHBoxLayout,
    QFormLayout,
    QLabel,
    QPushButton,
    QComboBox,
    QSpinBox,
    QDoubleSpinBox,
    QCheckBox,
    QFrame,
    QScrollArea,
    QSizePolicy,
    QFileDialog,
    QTabWidget,
)

STYLE = """
QWidget { background:#101b29; color:#e8eff7; font-family:'Microsoft YaHei UI','Segoe UI'; font-size:13px; }
QFrame#card { background:#172536; border:1px solid #30465a; border-radius:10px; }
QLabel { background:transparent; }
QTabWidget::pane { border:1px solid #30465a; border-radius:6px; }
QTabBar::tab { background:#203246; padding:7px 13px; color:#aac0ce; }
QTabBar::tab:selected { background:#294953; color:#8df5e3; }
QLabel#heading { font-size:17px; font-weight:600; color:#f1f6fb; }
QLabel#muted { color:#9eb2c5; }
QLabel#metric { color:#82ead8; font-size:18px; font-weight:600; }
QPushButton,QComboBox,QSpinBox,QDoubleSpinBox {
 background:#203246; border:1px solid #3b5369; border-radius:6px; padding:6px 9px; min-height:25px;
}
QPushButton:hover { background:#2b4658; border-color:#6ca69e; }
QPushButton#primary { background:#42dac1; color:#082922; font-weight:600; border-color:#42dac1; }
QPushButton:disabled { color:#7a8999; background:#172637; border-color:#293c50; }
QCheckBox { spacing:7px; padding:3px; }
QScrollArea { border:0; }
"""


def label(text="", kind=None):
    value = QLabel(text)
    if kind:
        value.setObjectName(kind)
    return value


def button(text, func, primary=False):
    b = QPushButton(text)
    if primary:
        b.setObjectName("primary")
    b.clicked.connect(func)
    return b


def form_card(title):
    card = QFrame()
    card.setObjectName("card")
    layout = QVBoxLayout(card)
    layout.setContentsMargins(12, 12, 12, 12)
    layout.setSpacing(7)
    layout.addWidget(label(title, "heading"))
    return card, layout


class Preview(QWidget):
    roi_changed = Signal(object)

    def __init__(self):
        super().__init__()
        self.setMinimumSize(440, 320)
        self.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Expanding)
        self.image = None
        self.meta = None
        self.roi = DEFAULT_ROI
        self.rotation = 0
        self.mirror = False
        self.crop_only = False
        self.drag_start = self.drag_end = None
        self.setMouseTracking(True)

    def receive(self, meta, bgr):
        self.meta = meta
        image = np.rot90(bgr, -self.rotation // 90) if self.rotation else bgr
        if self.mirror:
            image = image[:, ::-1]
        rgb = np.ascontiguousarray(image[:, :, ::-1])
        h, w = rgb.shape[:2]
        self.image = QImage(rgb.data, w, h, rgb.strides[0], QImage.Format_RGB888).copy()
        self.update()

    def mapping(self):
        inner = QRectF(self.rect()).adjusted(10, 10, -10, -10)
        if not self.image:
            return inner, QRectF(0, 0, 1, 1)
        region = oriented_roi(self.roi, self.rotation, self.mirror) if self.crop_only else DEFAULT_ROI
        src = QRectF(
            region[0] * self.image.width(),
            region[1] * self.image.height(),
            (region[2] - region[0]) * self.image.width(),
            (region[3] - region[1]) * self.image.height(),
        )
        scale = min(inner.width() / max(1, src.width()), inner.height() / max(1, src.height()))
        dest = QRectF(0, 0, src.width() * scale, src.height() * scale)
        dest.moveCenter(inner.center())
        return dest, src

    def to_view(self, x, y):
        dest, src = self.mapping()
        u, v = oriented_point(x, y, self.rotation, self.mirror)
        return QPointF(
            dest.left() + (u * self.image.width() - src.left()) * dest.width() / src.width(),
            dest.top() + (v * self.image.height() - src.top()) * dest.height() / src.height(),
        )

    def from_view(self, point):
        dest, src = self.mapping()
        u = (
            src.left() + np.clip((point.x() - dest.left()) / dest.width(), 0, 1) * src.width()
        ) / self.image.width()
        v = (
            src.top() + np.clip((point.y() - dest.top()) / dest.height(), 0, 1) * src.height()
        ) / self.image.height()
        return original_point(float(u), float(v), self.rotation, self.mirror)

    def paintEvent(self, event):
        p = QPainter(self)
        p.fillRect(self.rect(), QColor("#0a121d"))
        p.setRenderHint(QPainter.Antialiasing)
        if self.image is None:
            p.setPen(QColor("#9ab0c5"))
            p.drawText(self.rect(), Qt.AlignCenter, "打开摄像头或本地录像")
            p.end()
            return
        dest, src = self.mapping()
        p.setRenderHint(QPainter.SmoothPixmapTransform)
        p.drawImage(dest, self.image, src)
        p.setClipRect(dest)
        if not self.crop_only:
            a = self.to_view(self.roi[0], self.roi[1])
            b = self.to_view(self.roi[2], self.roi[3])
            box = QRectF(a, b).normalized()
            p.setPen(QPen(QColor("#67e9d1"), 2, Qt.DashLine))
            p.drawRect(box.adjusted(1, 1, -1, -1))
        if self.meta and self.meta["xy"] is not None:
            w, h = self.meta["size"]
            x, y = self.meta["xy"]
            dot = self.to_view(x / w, y / h)
            p.setPen(QPen(QColor("#08171c"), 3.5))
            p.drawEllipse(dot, 10, 10)
            p.setPen(QPen(QColor("#69f5d7"), 1.7))
            p.drawEllipse(dot, 10, 10)
            p.drawLine(QPointF(dot.x() - 15, dot.y()), QPointF(dot.x() - 4, dot.y()))
            p.drawLine(QPointF(dot.x() + 4, dot.y()), QPointF(dot.x() + 15, dot.y()))
            p.drawLine(QPointF(dot.x(), dot.y() - 15), QPointF(dot.x(), dot.y() - 4))
            p.drawLine(QPointF(dot.x(), dot.y() + 4), QPointF(dot.x(), dot.y() + 15))
        if self.drag_start is not None:
            rect = QRectF(self.drag_start, self.drag_end).normalized()
            p.fillRect(rect, QColor(66, 218, 193, 35))
            p.setPen(QPen(QColor("#ffd785"), 2))
            p.drawRect(rect)
        p.end()

    def mousePressEvent(self, event):
        if (
            event.button() == Qt.LeftButton
            and self.image
            and not self.crop_only
            and self.mapping()[0].contains(event.position())
        ):
            self.drag_start = self.drag_end = event.position()
            self.update()

    def mouseMoveEvent(self, event):
        if self.drag_start is not None:
            self.drag_end = event.position()
            self.update()

    def mouseReleaseEvent(self, event):
        if self.drag_start is None:
            return
        if self.image and not self.crop_only:
            a, b = self.from_view(self.drag_start), self.from_view(event.position())
            roi = (min(a[0], b[0]), min(a[1], b[1]), max(a[0], b[0]), max(a[1], b[1]))
            if roi[2] - roi[0] >= 0.015 and roi[3] - roi[1] >= 0.015:
                self.roi_changed.emit(roi)
        self.drag_start = self.drag_end = None
        self.update()


class Window(QMainWindow):
    def __init__(self, prefs, initial_movie=None):
        super().__init__()
        self.prefs = dict(prefs)
        self.session = None
        self.scan_results = queue.SimpleQueue()
        self.scanning = False
        self.last_packet = None
        self.settings_id = 0
        self.opened_at = 0.0
        self.property_fill = False
        self.movie = initial_movie
        self.setWindowTitle("PenScope · 独立白点识别测试")
        self.resize(1320, 860)
        self.setMinimumSize(960, 680)
        self.setStyleSheet(STYLE)
        root = QWidget()
        self.setCentralWidget(root)
        layout = QVBoxLayout(root)
        layout.setContentsMargins(16, 14, 16, 14)
        layout.setSpacing(10)
        title = QHBoxLayout()
        title.addWidget(label("PenScope   /   白点识别", "heading"))
        title.addStretch()
        self.status = label("正在扫描相机…", "metric")
        title.addWidget(self.status)
        layout.addLayout(title)
        camera_bar = QHBoxLayout()
        self.camera = QComboBox()
        self.camera.setMinimumWidth(155)
        self.camera.addItem("设备编号 0", (0, ""))
        self.camera.currentIndexChanged.connect(self.camera_changed)
        self.rescan = button("扫描", self.scan)
        self.backend = QComboBox()
        self.backend.addItems(["MSMF", "DSHOW"])
        self.backend.setCurrentText(str(self.prefs["backend"]))
        self.backend.setToolTip("MSMF 按设备名称选择；DSHOW 使用编号，两种后端的编号可能不同。")
        self.res = QComboBox()
        for w, h in [
            (640, 480),
            (800, 600),
            (1024, 768),
            (1280, 720),
            (1280, 960),
            (1920, 1080),
            (2048, 1536),
            (2592, 1944),
        ]:
            self.res.addItem(f"{w} × {h}", (w, h))
        requested = tuple(self.prefs["size"])
        i = next((k for k in range(self.res.count()) if tuple(self.res.itemData(k)) == requested), None)
        if i is None:
            i = next(k for k in range(self.res.count()) if tuple(self.res.itemData(k)) == (1920, 1080))
        self.res.setCurrentIndex(i)
        self.fps = QComboBox()
        for hz in [5, 15, 30, 60, 120]:
            self.fps.addItem(f"{hz} fps", hz)
        self.fps.setCurrentIndex(max(0, self.fps.findData(self.prefs["fps"])))
        self.open_button = button("打开相机", self.toggle_camera, True)
        self.video_button = button("本地录像", self.open_video)
        self.actual = label("等待取流", "muted")
        for item in (
            self.camera,
            self.rescan,
            self.backend,
            self.res,
            self.fps,
            self.open_button,
            self.video_button,
            self.actual,
        ):
            camera_bar.addWidget(item)
        camera_bar.addStretch()
        layout.addLayout(camera_bar)
        body = QHBoxLayout()
        layout.addLayout(body, 1)
        image_card, image_layout = form_card("实时画面")
        top = QHBoxLayout()
        top.addWidget(label("拖动选区边界，绿色圆环表示当前识别结果", "muted"), 1)
        self.rotation = QComboBox()
        for n in (0, 90, 180, 270):
            self.rotation.addItem(f"{n}°", n)
        self.rotation.setCurrentIndex(max(0, self.rotation.findData(self.prefs["rotation"])))
        self.mirror = QCheckBox("镜像")
        self.mirror.setChecked(bool(self.prefs["mirror"]))
        top.addWidget(self.rotation)
        top.addWidget(self.mirror)
        image_layout.addLayout(top)
        self.preview = Preview()
        self.preview.roi = self.prefs["roi"]
        self.preview.rotation = self.rotation.currentData()
        self.preview.mirror = self.mirror.isChecked()
        self.preview.crop_only = bool(self.prefs["crop_only"])
        self.preview.roi_changed.connect(self.set_roi)
        self.rotation.currentIndexChanged.connect(self.orientation_changed)
        self.mirror.toggled.connect(self.orientation_changed)
        image_layout.addWidget(self.preview, 1)
        view_row = QHBoxLayout()
        self.crop_toggle = QCheckBox("仅显示选区")
        self.crop_toggle.setChecked(bool(self.prefs["crop_only"]))
        self.crop_toggle.toggled.connect(self.crop_changed)
        self.mask = QCheckBox("二值化预览")
        self.mask.setChecked(bool(self.prefs["mask"]))
        self.mask.toggled.connect(self.send_settings)
        self.roi_label = label("搜索区域", "muted")
        for item in (
            button("框选工作区", self.select_roi),
            button("恢复全图", lambda: self.set_roi(DEFAULT_ROI)),
            self.crop_toggle,
            self.mask,
            self.roi_label,
        ):
            view_row.addWidget(item)
        view_row.addStretch()
        image_layout.addLayout(view_row)
        body.addWidget(image_card, 1)

        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setFixedWidth(335)
        right = QWidget()
        column = QVBoxLayout(right)
        column.setContentsMargins(0, 0, 4, 0)
        column.setSpacing(9)
        scroll.setWidget(right)
        body.addWidget(scroll)
        stats, stat_layout = form_card("识别结果")
        self.xy = label("X —     Y —", "metric")
        self.detection_state = label("等待图像", "muted")
        self.rates = label("相机 — fps    检测 — fps")
        self.work_ms = label("处理 — ms    P95 — ms")
        self.age = label("读帧→界面 — ms")
        self.count = label("检测 0 帧 / 输出 0 / 跳过 0", "muted")
        for item in (self.xy, self.detection_state, self.rates, self.work_ms, self.age, self.count):
            stat_layout.addWidget(item)
        column.addWidget(stats)
        self.tabs = QTabWidget()
        column.addWidget(self.tabs)

        detect, detect_layout = form_card("识别设置")
        form = QFormLayout()
        self.threshold = self.integer(0, 255, int(self.prefs["threshold"]), 5)
        self.contrast = self.integer(0, 255, int(self.prefs["contrast"]), 5)
        self.minimum = self.integer(3, 500, int(self.prefs["min_diameter"]), 1)
        self.maximum = self.integer(4, 700, int(self.prefs["max_diameter"]), 5)
        self.digital_gain = self.decimal(0.5, 3.0, float(self.prefs.get("digital_gain", 1.0)))
        self.digital_gain.setSingleStep(0.1)
        self.digital_gain.setSuffix(" ×")
        self.digital_gain.setToolTip(
            "软件像素增亮，同时用于检测与预览。默认 1×。不能改变传感器曝光或减少运动拖影。"
        )
        self.threshold.setToolTip(
            "全局捕获的起始阈值。启用自适应时，按白点当前亮度和暗边自动调整实际阈值；关闭后使用固定阈值。"
        )
        for caption, widget in [
            ("亮度阈值", self.threshold),
            ("最小反差", self.contrast),
            ("最小尺寸 / px", self.minimum),
            ("最大尺寸 / px", self.maximum),
            ("数字增亮", self.digital_gain),
        ]:
            widget.valueChanged.connect(self.send_settings)
            form.addRow(caption, widget)
        detect_layout.addLayout(form)
        self.fallback = QCheckBox("自适应阈值 + 快速跟踪")
        self.fallback.setChecked(bool(self.prefs["fallback"]))
        self.fallback.toggled.connect(self.send_settings)
        self.background = QCheckBox("启用静态背景排除")
        self.background.setChecked(bool(self.prefs["background"]))
        self.background.toggled.connect(self.send_settings)
        detect_layout.addWidget(self.fallback)
        detect_layout.addWidget(self.background)
        self.bg_state = label("背景未记录 · 当前直接检测", "muted")
        self.take_background = button("记录空桌面", self.capture_background, True)
        self.clear_bg = button("清除背景", self.clear_background)
        bg_row = QHBoxLayout()
        bg_row.addWidget(self.take_background)
        bg_row.addWidget(self.clear_bg)
        detect_layout.addLayout(bg_row)
        detect_layout.addWidget(self.bg_state)
        self.tabs.addTab(detect, "识别参数")

        controls, cam_layout = form_card("相机曝光与增益")
        mode_row = QHBoxLayout()
        self.auto_exposure = QComboBox()
        self.auto_exposure.addItem("自动曝光", 1)
        self.auto_exposure.addItem("手动曝光", 0)
        self.apply_mode = button(
            "应用", lambda: self.property_command("auto", self.auto_exposure.currentData())
        )
        mode_row.addWidget(self.auto_exposure, 1)
        mode_row.addWidget(self.apply_mode)
        cam_layout.addLayout(mode_row)
        self.exposure = self.decimal(-10000, 100000, -6)
        self.gain = self.decimal(-10000, 100000, 0)
        exp_row = QHBoxLayout()
        exp_row.addWidget(label("曝光"))
        exp_row.addWidget(self.exposure, 1)
        self.apply_exposure = button(
            "应用", lambda: self.property_command("exposure", self.exposure.value())
        )
        exp_row.addWidget(self.apply_exposure)
        cam_layout.addLayout(exp_row)
        gain_row = QHBoxLayout()
        gain_row.addWidget(label("增益"))
        gain_row.addWidget(self.gain, 1)
        self.apply_gain = button("应用", lambda: self.property_command("gain", self.gain.value()))
        gain_row.addWidget(self.apply_gain)
        cam_layout.addLayout(gain_row)
        self.properties_label = label("驱动原始单位，等待连接", "muted")
        self.properties_label.setWordWrap(True)
        cam_layout.addWidget(self.properties_label)
        self.property_status = label("修改曝光或增益后请重新记录空桌面。", "muted")
        self.property_status.setWordWrap(True)
        cam_layout.addWidget(self.property_status)
        row = QHBoxLayout()
        self.read_properties_btn = button(
            "读取参数", lambda: self.session.command("read_properties") if self.session else None
        )
        self.driver_dialog = button(
            "驱动设置", lambda: self.session.command("driver_settings") if self.session else None
        )
        row.addWidget(self.read_properties_btn)
        row.addWidget(self.driver_dialog)
        cam_layout.addLayout(row)
        self.tabs.addTab(controls, "相机参数")
        column.addStretch()
        footer = QHBoxLayout()
        self.message = label("先打开相机，再移开笔记录空桌面。", "muted")
        self.message.setWordWrap(True)
        footer.addWidget(self.message, 1)
        footer.addWidget(button("保存识别设置", self.save_preferences))
        layout.addLayout(footer)
        self.roi_status()
        self.enable_controls(False)
        self.timer = QTimer(self)
        self.timer.setTimerType(Qt.PreciseTimer)
        self.timer.timeout.connect(self.poll)
        self.timer.start(8)
        self.scan()
        if initial_movie:
            QTimer.singleShot(100, lambda: self.start(initial_movie))

    @staticmethod
    def integer(lo, hi, value, step):
        spin = QSpinBox()
        spin.setRange(lo, hi)
        spin.setSingleStep(step)
        spin.setValue(value)
        spin.setKeyboardTracking(False)
        return spin

    @staticmethod
    def decimal(lo, hi, value):
        spin = QDoubleSpinBox()
        spin.setRange(lo, hi)
        spin.setDecimals(2)
        spin.setSingleStep(1.0)
        spin.setValue(value)
        spin.setKeyboardTracking(False)
        return spin

    def scan(self):
        if self.scanning:
            return
        self.scanning = True
        self.rescan.setEnabled(False)

        def task():
            try:
                self.scan_results.put((camera_list(), ""))
            except Exception as exc:
                self.scan_results.put(([], str(exc)))

        Thread(target=task, daemon=True).start()

    def camera_changed(self):
        if self.camera.currentData():
            self.prefs["index"], self.prefs["camera_key"] = self.camera.currentData()

    def collect_scan(self):
        try:
            devices, error = self.scan_results.get_nowait()
        except queue.Empty:
            return
        self.scanning = False
        self.rescan.setEnabled(not self.session)
        wanted = self.prefs["camera_key"]
        previous = self.prefs["index"]
        self.camera.blockSignals(True)
        self.camera.clear()
        for dev in devices:
            self.camera.addItem(f"{dev.index} · {dev.name}", (dev.index, dev.key))
        if not devices:
            for i in range(6):
                self.camera.addItem(f"设备编号 {i}", (i, ""))
        found = next(
            (i for i in range(self.camera.count()) if wanted and self.camera.itemData(i)[1] == wanted),
            None,
        )
        if found is None:
            found = next(
                (i for i in range(self.camera.count()) if self.camera.itemData(i)[0] == previous), 0
            )
        self.camera.setCurrentIndex(found)
        self.camera.blockSignals(False)
        self.camera_changed()
        if not self.session:
            self.status.setText(f"已扫描 {len(devices)} 台相机" if devices else "可按编号尝试")
        if error:
            self.message.setText("设备名称枚举未成功，可按编号打开。")

    def current_settings(self):
        minimum = self.minimum.value()
        maximum = max(minimum, self.maximum.value())
        return dict(
            roi=self.preview.roi,
            threshold=self.threshold.value(),
            contrast=self.contrast.value(),
            min_diameter=minimum,
            max_diameter=maximum,
            fallback=self.fallback.isChecked(),
            background=self.background.isChecked(),
            mask=self.mask.isChecked(),
            digital_gain=self.digital_gain.value(),
            settings_id=self.settings_id,
        )

    def send_settings(self, *args):
        self.settings_id += 1
        if self.session:
            self.session.command("settings", self.current_settings())

    def set_roi(self, roi):
        self.preview.roi = valid_roi(roi)
        self.preview.meta = None
        self.preview.update()
        self.roi_status()
        self.send_settings()

    def roi_status(self):
        w, h = self.last_packet[0]["size"] if self.last_packet else self.res.currentData()
        x, y, r, b = roi_pixels(self.preview.roi, w, h)
        self.roi_label.setText(f"ROI {r - x} × {b - y} px")

    def select_roi(self):
        self.crop_toggle.setChecked(False)
        self.message.setText("在完整画面中按住鼠标左键拖出工作区域。")

    def crop_changed(self, checked):
        self.preview.crop_only = checked
        self.preview.update()

    def orientation_changed(self, *args):
        self.preview.rotation = self.rotation.currentData()
        self.preview.mirror = self.mirror.isChecked()
        if self.last_packet:
            self.preview.receive(*self.last_packet)
        self.preview.update()

    def capture_background(self):
        if self.session:
            self.background.setChecked(True)
            self.session.command("background")
            self.message.setText("正在记录当前无笔画面作为静态参考…")

    def clear_background(self):
        if self.session:
            self.session.command("clear_background")
        self.bg_state.setText("背景未记录 · 当前直接检测")

    def property_command(self, name, value):
        if self.session:
            self.property_status.setText(f"正在应用 {name} = {value:g}…")
            session = self.session
            session.command("property", (name, value))
            QTimer.singleShot(
                450, lambda: session.command("read_properties") if self.session is session else None
            )

    def property_readback(self, props):
        if not props:
            return
        e, g, a = props.get("exposure"), props.get("gain"), props.get("auto")
        if e is not None:
            self.exposure.setValue(e)
        if g is not None and g >= 0:
            self.gain.setValue(g)
        if a in (0.0, 1.0):
            self.auto_exposure.setCurrentIndex(0 if a else 1)

        def show(v):
            return "—" if v is None else f"{v:g}"

        gain = show(g) if g is not None and g >= 0 else "不可读"
        self.properties_label.setText(f"驱动返回：曝光 {show(e)} · 增益 {gain} · 自动 {show(a)}")

    def enable_controls(self, running):
        for widget in (self.camera, self.rescan, self.backend, self.res, self.fps, self.video_button):
            widget.setEnabled(not running)
        for widget in (self.take_background, self.clear_bg):
            widget.setEnabled(running)
        live = running and self.movie is None
        for widget in (
            self.apply_mode,
            self.apply_exposure,
            self.apply_gain,
            self.read_properties_btn,
            self.driver_dialog,
        ):
            widget.setEnabled(live)
        self.open_button.setText("关闭取流" if running else "打开相机")

    def start(self, movie=None):
        if self.session:
            return
        item = self.camera.currentData()
        if item is None:
            return
        index, key = item
        self.movie = movie
        config = {
            **self.current_settings(),
            "index": index,
            "backend": self.backend.currentText(),
            "size": self.res.currentData(),
            "fps": self.fps.currentData(),
            "movie": str(movie) if movie else None,
        }
        self.session = CameraSession(config)
        self.opened_at = time.perf_counter()
        self.last_packet = None
        self.preview.image = self.preview.meta = None
        self.preview.update()
        self.enable_controls(True)
        self.status.setText("正在打开…")
        self.actual.setText("等待取流")
        self.bg_state.setText("背景未记录 · 当前直接检测")

    def toggle_camera(self):
        if self.session:
            self.stop_camera()
        else:
            self.start()

    def open_video(self):
        path, _ = QFileDialog.getOpenFileName(
            self, "本地录像", str(PROJECT), "视频 (*.avi *.mp4 *.mkv *.mov)"
        )
        if path:
            self.start(path)

    def stop_camera(self):
        session = self.session
        self.session = None
        if session:
            session.close()
        self.last_packet = None
        self.preview.meta = None
        self.preview.image = None
        self.preview.update()
        self.xy.setText("X —     Y —")
        self.movie = None
        self.enable_controls(False)
        self.status.setText("已关闭")
        self.actual.setText("等待取流")
        self.detection_state.setText("等待图像")
        self.bg_state.setText("背景未记录 · 当前直接检测")

    def receive(self, meta, image):
        if meta["settings_id"] != self.settings_id:
            return
        self.last_packet = (meta, image)
        self.preview.receive(meta, image)
        self.roi_status()
        dot = meta["xy"]
        self.xy.setText("X —     Y —" if dot is None else f"X {dot[0]:.1f}    Y {dot[1]:.1f} px")
        detail = (
            f"直径 {meta['diameter']:.1f}px · 反差 {meta['contrast']:.0f}"
            if dot is not None
            else f"候选 {meta['candidates']}"
        )
        self.detection_state.setText(f"{meta['method']} · {detail} · 阈值 {meta['used_threshold']}")
        self.status.setText(meta["state"])
        self.actual.setText(f"实际 {meta['size'][0]} × {meta['size'][1]}")
        self.rates.setText(f"相机 {meta['capture_fps']:.1f} fps    检测 {meta['detector_fps']:.1f} fps")
        self.work_ms.setText(f"处理 {meta['work_ms']:.2f} ms    P95 {meta['pcts'][1]:.2f} ms")
        self.age.setText(
            f"读帧→界面 {(time.perf_counter() - meta['stamp']) * 1000:.1f} ms · 处理完成 P95 {meta['age_pcts'][1]:.1f} ms"
        )
        self.count.setText(f"检测 {meta['analyzed']} / 输出 {meta['hits']} / 跳过 {meta['skipped']}")
        self.bg_state.setText(
            "背景已记录 · " + ("启用" if self.background.isChecked() else "已暂停排除")
            if meta["background"]
            else "背景未记录 · 当前直接检测"
        )

    def poll(self):
        self.collect_scan()
        s = self.session
        if not s:
            return
        for event in drain(s.events):
            kind = event["type"]
            if kind == "opened":
                self.status.setText("等待有效画面")
                self.property_readback(event.get("properties"))
                self.message.setText(
                    f"后端 {event['backend']} · 驱动报告 {event['reported_fps']:.1f} fps"
                )
            elif kind in ("property", "properties"):
                self.property_readback(event["properties"])
                if kind == "property":
                    i = event["info"]
                    if not i["accepted"]:
                        state = "驱动拒绝/不支持"
                    elif i["readback"] is None or abs(i["readback"] - i["request"]) > 0.01:
                        state = "驱动接受，但读回值未达到设定"
                    else:
                        state = "驱动接受并读回"
                    self.property_status.setText(
                        f"{i['name']} 请求 {i['request']:g} → {state} · 返回 {i['readback']}"
                    )
            elif kind in ("note", "background", "error", "closed"):
                self.message.setText(event.get("text", ""))
        latest = None
        for packet in drain(s.results):
            latest = packet
        if latest is not None:
            self.receive(*latest)
        if not s.process.is_alive():
            self.stop_camera()
        elif self.last_packet is None and time.perf_counter() - self.opened_at > 14:
            self.message.setText("相机打开超时，请换后端或检查占用。")
            self.stop_camera()
        elif self.last_packet and time.perf_counter() - self.last_packet[0]["stamp"] > 1.2:
            self.xy.setText("X —     Y —")
            self.status.setText("画面中断")
            self.preview.meta = None
            self.preview.update()

    def save_preferences(self, *args):
        p = {
            **self.current_settings(),
            "camera_key": self.prefs["camera_key"],
            "index": self.prefs["index"],
            "backend": self.backend.currentText(),
            "size": self.res.currentData(),
            "fps": self.fps.currentData(),
            "rotation": self.rotation.currentData(),
            "mirror": self.mirror.isChecked(),
            "crop_only": self.crop_toggle.isChecked(),
        }
        p.pop("settings_id", None)
        try:
            PREF_PATH.parent.mkdir(parents=True, exist_ok=True)
            temp = PREF_PATH.with_suffix(".tmp")
            temp.write_text(json.dumps(p, ensure_ascii=False, indent=2), encoding="utf8")
            os.replace(temp, PREF_PATH)
            self.message.setText("独立识别设置已保存")
        except OSError as exc:
            self.message.setText(f"无法保存设置：{exc}")

    def closeEvent(self, event):
        self.save_preferences()
        self.stop_camera()
        super().closeEvent(event)


def main():
    mp.freeze_support()
    parser = argparse.ArgumentParser(description="PenScope 独立白点识别")
    parser.add_argument("--list", action="store_true", help="仅扫描相机")
    parser.add_argument("--probe", type=float, metavar="秒", help="真实取流和识别测试，仅输出统计")
    parser.add_argument("--check-controls", action="store_true", help="探测时小幅试调曝光、增益并恢复")
    parser.add_argument(
        "--probe-background", action="store_true", help="探测时自动将当前静态画面作为仅内存背景"
    )
    parser.add_argument("--camera", type=int, help="明确选择设备编号")
    parser.add_argument("--backend", choices=["MSMF", "DSHOW"])
    parser.add_argument("--video", type=Path, help="使用本地录像")
    parser.add_argument("--size", nargs=2, type=int, metavar=("W", "H"))
    parser.add_argument("--fps", type=int)
    args = parser.parse_args()
    if args.list:
        for d in camera_list():
            print(f"{d.index}  {d.name}")
        return 0
    config = load_preferences()
    if args.camera is not None:
        config["index"] = args.camera
    if args.backend:
        config["backend"] = args.backend
    if args.size:
        config["size"] = args.size
    if args.fps:
        config["fps"] = args.fps
    if args.video:
        config["movie"] = str(args.video)
    if args.probe is not None:
        if args.camera is None and config["backend"] == "MSMF" and config["camera_key"]:
            try:
                dev = next((d for d in camera_list() if d.key == config["camera_key"]), None)
                if dev is None and not args.video:
                    print("保存的相机未连接，请用 --list 后指定 --camera。", flush=True)
                    return 2
                if dev:
                    config["index"] = dev.index
            except OSError:
                print("设备枚举失败，请指定 --camera。", flush=True)
                return 2
        return probe(config, max(2.0, args.probe), args.check_controls, args.probe_background)
    app = QApplication(sys.argv[:1])
    w = Window(config, args.video)
    w.show()
    return app.exec()


if __name__ == "__main__":
    raise SystemExit(main())
