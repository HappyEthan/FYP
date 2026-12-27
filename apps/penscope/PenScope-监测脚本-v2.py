#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""PenScope | Windows 视觉与触觉毛笔监测，单文件 Python 源码

在本机双击此文件即可进入模拟演示。用代码编辑器打开同一文件，改完保存，
关闭旧窗口并重新运行即可。用 Ctrl+F 搜索「# %%」可在各模块间跳转。

设备操作
  默认只扫描设备。点击「打开相机」或「更多 → 应用并打开」后取流。展开列表可切换镜头或选本地录像。
  Windows 下相机取流独立运行，打开可能需要几秒。具名镜头断流后最多自动重连两次，只重试同一设备。
  白点丢失时预览继续，有效候选在一帧内即可重新锁定，框内找不到时可复核裁剪或手动重选。短暂丢帧保留定位，真正重开时需复核或重新校准。
  「更多」可重新扫描、调整分辨率/帧率、旋转预览和镜像。更换镜头或采集规格后自动重新找点。
  点击「裁剪」或「更多 → 框选裁剪」，在一帧完整画面上拖框，确认后预览只显示框内。
  框内拖动可平移，边角拖动可缩放。要取消，点「恢复全图」再应用。具名相机自动记住裁剪。
  裁剪按原图比例保存，再旋转和镜像。检测保留完整原图和像素 XY。改变分辨率或视场后请复核范围。
  已读取硬件规格的镜头只列出驱动支持的档位。其他镜头使用通用预设。
  「USB 实时」自动刷新串口，优先显示上次连接成功的设备，其次为 ESP32 候选。点连接后才打开端口。
  USB 实时底部的「书写准备」集中放置相机、串口、笔头归零和平放对齐。
  首次「笔头归零」时把笔放稳约 2 秒，满足静止条件会同时估计 IMU 陀螺仪零偏。
  有唯一 USB 序列号时自动保存和复用零偏。每次连接自动按重力初始化姿态，航向仍是相对值。
  静止时仍明显漂移、温度变化大或更换传感器后，可在「校准设置」重新做「IMU 均值校准」。
  硬件偏好保存在脚本同目录的 configs 文件夹。删除偏好文件即可恢复默认。

白点跟踪
  右上角默认显示白点仿真，点击「打开相机」切换到本机摄像头。
  相机和录像使用独立白点测试验证过的自适应质心检测。裁剪后在区域内自动找点，无需手动选择。
  「更多 → 识别与曝光」可调整亮度阈值、反差、尺寸、数字增亮和自适应跟踪；驱动支持时还可调整曝光与增益。
  移开毛笔后点击「记录空桌面」，启用静态背景排除。相机重开或改变曝光增益后，需要重新记录背景。
  如有误锁，点击「手动重选」后在画面中点击白点，也可直接点击白点。点击「恢复自动」取消重选。
  遮挡时清空坐标，白点重新出现后自动尝试恢复。圆箭头可清除锁定并重新自动识别。
  XY 为未镜像原图的像素坐标，左上为原点。失去目标立即留空。左上角另显示相对笔尖位置。
  相机与左侧动画分别选择数据源。点击「USB 实时」并连接串口可同步查看实物读数。
  传感器录制仍只保存 USB 数据和原有事件。相机仅本地预览，不存图像。
  命令行可用 --camera 0 或 --video 路径。录像原速播放，与 USB 回放独立。

写字板与笔锋
  笔尖轨迹显示在左上写字板。有效磁场变化达到主界面设置的落墨门槛（默认 100 µT）后落墨，提笔移动时只显示一个点。
  落墨门槛以 µT 输入，影响写字板的落笔判定，独立于 BXY 显示范围。有效磁场综合横向和轴向变化。
  相对挤压以固定 400 µT 为参考，门槛自动保存；首次接触定零仍使用独立的 BXY > 100 µT 规则。
  开始书写前先让笔头悬空静置，点「笔头归零」。未归零时直尺定位仍可观察光标。
  双击写字板可放大或恢复。墨迹粗细由挤压控制，画面中断、丢点或提笔时自动断开。
  左下姿态图内罗盘显示笔头磁场偏转方向，右侧保留白点原图坐标、BXY 和相对挤压曲线。
  笔锋反向仅改变三维形变，原始传感器、笔尖位置和记录不变。

笔尖定位 · 直尺标定与动态对时（默认）
  USB 实时连接串口并打开垂直俯拍相机，点击左上「定位校准」。纸面应水平、白点居中、笔毫伸直。
  输入笔长（白点中心到直笔尖）、相机高度（光心到纸面）和两刻度距离。直尺平放在纸上。
  在冻结的预览中依次点选 A 和 B，应用后 A 是原点，A → B 为 +X，俯视时 +X 左侧为 +Y。
  将笔杆与直尺平行放稳，笔尖朝 A，白点朝 B，点「平放对齐」。无需固定笔尖或让白点入镜。
  拿起毛笔，白点入镜，笔尖轻触纸面。高度补偿以原图中心为主点，忽略镜头畸变和纸面倾斜。
  默认用尺端 A 定位，无需磁传感器归零。可切换为首次落笔定零，仍需笔头归零后 BXY > TIP_CONTACT_UT。
  写字板按画面读完时刻减去时差，回查同一时刻的 IMU 姿态、相对挤压和 BXY。姿态按四元数插值。
  首次对齐后自动测时差。笔尖靠近纸面，握笔近竖直，整支笔变速平移几厘米，穿插停顿，白点持续可见。
  写字板「自动测时差」可查看进度或手动修正。未测出时先按读帧时刻配对，确认后提笔自动应用。
  同一具名相机、档位和笔杆下自动保存并复用 configs/sync-*.json。取流延迟变化时可重新测量。
  正数表示图像较晚，回看历史姿态。负数表示 IMU 较晚，会短暂等候。缺测时断笔，不推测未到的姿态。
  无硬件曝光时间戳，补偿不能消除每帧的随机延迟。波动表示约半秒内的位置变化，不是绝对误差。
  configs/ruler-*.json 自动保存直尺与对齐记录。重连或重置 IMU 后须再次平放，相机移动或变焦须重选直尺。
  标定不保存图像。直尺放在画面中央，两个刻度尽量分开，可在纸上另标已知点检验静态位置。

可选 · 原摆动校准
  点击「摆动校准」，先将笔尖悬空放稳，点「笔头归零」。
  输入白点中心到直笔尖的长度、镜头光心到纸面的垂直高度（毫米）。镜头垂直朝下，白点在笔轴上。
  笔尖轻抵纸上固定点，不要压弯。开始采集后交替前后、左右倾斜笔杆，变速、换向，保持白点可见。
  利用摆动拟合像素比例、方向和相机相对 IMU 的时差。软件对齐不能消除每帧变化的传输延迟。
  校准完成后提笔。首次落笔（归零后的 BXY 幅值严格大于 TIP_CONTACT_UT）自动设为 (0, 0)。
  「重设原点」清空轨迹并等待下一次落笔，「清轨迹」保留原点。点击展开可放大轨迹。
  轴向跟随预览（向右为 +X，向上为 +Y）。提笔保留原点，继续显示估计坐标，只在落笔时画线。
  仅直笔尖贴纸时有纸面几何意义，尚未补偿抬笔高度或弯曲接触中心。
  摆动不限时，朝向以预览上方为前，先试每侧约 8°。方向百分比只表示摆幅覆盖。
  同步帧和跨度足够时自动检查时差与支点偏差，通过后自动应用并返回。未通过时按提示在原支点补采。
  若时差不明确，笔尖不动，向左倾、停半秒、向右摆、再回正，程序会自动复核。变速、停顿有助于对齐。
  configs/PenScope-定位校验.json 保存最近一次校验摘要，包含状态、时差或失败原因，不含图像和原始采集序列。
  「保留并收起」和关闭校准窗口可在同一次连接中保留样本，重新点「继续校准」可接着采集。
  「放弃本轮」需再次确认。退出程序、重连或改变姿态参考会清空未完成的样本。
  同一连接内可反复书写。通过四向校准后，具名相机和带序列号的笔在 configs 下保存空间比例。
  相同安装重连后，可用「快速复核」在任一对相反方向上往返，重新确定水平朝向、支点和时差。
  移动相机、改变焦距或笔杆安装时请做四向校准。模拟模式使用独立的虚拟尺寸。

BXY 平面
  右下方单点是笔头归零后的 (ΔBx, ΔBy)，单位 µT，+X 向右，+Y 向上。
  方向角从 +X 逆时针计算，幅值为 hypot(ΔBx, ΔBy)。转动三维视角不改变读数。
  在「USB 实时」连接设备后，悬空笔尖，点击底栏「笔头归零」，静置约两秒。有三姿态标定时自动应用地磁补偿。

开发导航
  默认动作、视角、大小、速度       → 下方「常用设置」
  增加控件或处理新数据             → configure_monitor / handle_sample / handle_vision
  修改设备扫描、相机设置及 USB      → camera_list / CameraSettings / port_choices
  修改画面裁剪                     → CropCanvas / CropDialog / DotPreview
  修改白点识别、捕获和预览          → find_white_marker / WhiteDotTracker / MarkerSession / VisionPanel
  修改界面布局和交互               → StudioWindow._main_page / _redraw
  改笔杆、笔毛、接触和特写         → BrushScene / shaft / tuft / contact_tip_rings
  改右下 BXY 平面和相对挤压         → BxyPlane / Response
  改笔尖定位、校准、轨迹           → ImuTimeline / TipLocator / TipPanel
  改自由移动对时                   → MotionSync / motion_delay / RulerTiming / SyncDialog
  改模拟信号                       → orientation / _load / snapshot
  增加串口字段                     → Sample / parse_sample

此文件含完整界面、仿真、协议、标定、采集、回放代码。无需导入项目源码。
运行依赖为 Python 3.10+、NumPy、PySide6-Essentials、pyqtgraph、pyserial、OpenCV。
在新电脑上可在独立虚拟环境执行
  python -m pip install "numpy>=1.25,<3" "PySide6-Essentials>=6.8,<7" "pyqtgraph>=0.14,<0.15" "pyserial==3.5" "opencv-python-headless>=4.11,<5"

基于 HappyEthan/FYP 的 codex/penscope-handoff 分支及本地 Windows 三维版。
白点跟踪算法来自本机毛笔视觉系统 app/dot_tracker.py 和 dot_tracker_v3.py，已内嵌。
模拟数据只用于演示。相对挤压由磁场变化估计，不能换算成牛顿。
"""

import os
import sys
from pathlib import Path

# %% 00  常用设置（改完保存，再次运行）
WINDOW_TITLE = "PenScope  ·  视觉与触觉毛笔监测  |  Python"
WINDOW_SIZE = (1480, 928)  # 初始宽、高，自动适配可用桌面
START_MODE = "demo"  # "demo" 模拟演示，"usb" 串口连接页
DEFAULT_PORT = ""  # 仅在 usb 模式有效。留空手动连接，填 "COM5" 自动连接
FIRST_MOTION = "连续运笔"  # 连续运笔、垂直提按、悬空转笔
FIRST_VIEW = "斜视"  # 斜视、正视、俯视
PLAYBACK_SPEED = 1.0  # 0.25、0.5、1.0、1.5、2.0
LOOP_PLAYBACK = True
START_FULLSCREEN = False
FULL_SCALE_UT = 400.0  # 形变显示满量程，单位 µT
BXY_TRAIL_SECONDS = 0.55  # 右下角运动尾迹，改为 0 可关闭
INK_PRESSURE = 0.05  # 三维接触显示和旧版历史接口的相对门槛
INK_THRESHOLD_UT = 100.0  # 新版落墨门槛，可在主界面调整，单位 µT
PRESSURE_REFERENCE_UT = 400.0  # 相对挤压的固定参考量程，独立于 BXY 显示量程
NIB_DIRECTION = -1.0  # 三维笔锋相对旧版反向，改为 1.0 可恢复旧的形变方向
TIP_CONTACT_UT = 100.0  # 仅用于首次落笔定零，与是否落墨无关（µT）
DEFAULT_CAMERA_HEIGHT_MM = 400.0  # 镜头光心到纸面的垂直距离
DEFAULT_BRUSH_LENGTH_MM = 300.0  # 白点中心到未弯曲笔尖的距离
VIEW_PERCENT = 54  # 左列占比，建议 52～56
CAMERA_INDEX = 0  # 未记录常用相机时优先使用的 Windows 编号
CAMERA_SIZE = (1920, 1080)  # 请求的宽、高，坐标始终使用实际分辨率
CAMERA_FPS = 30
WHITE_DOT_CONTRAST = 72  # 自动找点时，白色圆心与周围暗边的最小灰度差（0～255）
AUTO_OPEN_CAMERA = False  # 改成 True 可在打开脚本时直接开启相机
VISION_RUNTIME = Path(r"D:\毛笔视觉系统\runtime")  # 仅在 Python 环境没有 cv2 时使用
PROJECT_DIR = Path(r"D:\FYP-windows")  # 仅用于寻找解释器和设置默认记录目录
SCRIPT_DIR = Path(__file__).resolve().parent
RECORDING_DIR = (PROJECT_DIR if PROJECT_DIR.is_dir() else SCRIPT_DIR) / "recordings" / "pen_monitor"


def configure_monitor(window):
    """新版界面创建后执行一次。可以在这里增加按钮、快捷键或自定义面板。"""
    window.setWindowTitle(WINDOW_TITLE)
    window.body.setStretch(0, VIEW_PERCENT)
    window.body.setStretch(1, 100 - VIEW_PERCENT)
    window.set_camera(("斜视", "正视", "俯视").index(FIRST_VIEW))
    window.full_scale.setValue(FULL_SCALE_UT)
    window.motion.setCurrentIndex(MOTIONS.index(FIRST_MOTION))
    window.speed.setCurrentIndex(PLAYBACK_RATES.index(PLAYBACK_SPEED))
    window.repeat.setChecked(LOOP_PLAYBACK)
    window._loop_icon()
    # 例如，取消下一行注释可给顶部的全屏按钮换一个提示
    # window.full.setToolTip("进入或退出全屏显示")


def handle_sample(window, frame):
    """每个有效快照处理一次。已完成姿态计算和校准，曲线与动画共用这帧数据。"""
    # frame.pen / frame.board 为两颗磁传感器的 XYZ，单位 µT。
    # frame.accel 为加速度 (g)，frame.gyro 为角速度 (°/s)。
    # 使用前检查 frame.pen_ok / frame.board_ok / frame.imu_ok。
    # window.latest_delta 是笔头当前显示的磁场量，归零后为 ΔB。
    # window.attitude.world_matrix 是笔杆姿态，window.mode 区分 demo / usb / replay。
    # 在这里加轻量计算即可。回放定位时也会处理历史帧，不宜直接触发硬件。
    pressure = (
        window.board_view.paper.pressure
        if window.tip_direction is not None
        and frame.imu_ok
        and frame.pen_ok
        and (window.baseline.board is None or frame.board_ok)
        and not window.calibrator
        and window.field_poses is None
        else np.nan
    )
    window.signals.data.append(frame, pressure)
    if window.mode == "usb":
        arrival = window.batch_stamp if window.batch_stamp is not None else window.last_arrival
        window.tip.sample(frame, arrival, window.attitude)
        offset = window.tip.timeline.offset
        if offset is None:
            return
        stamp = frame.t + offset
    elif window.mode == "demo":
        stamp = frame.t
    else:
        return
    # 与右下 BXY 复用同一份归零和地磁补偿结果，逐包入队，不依赖屏幕刷新率。
    delta = window.latest_delta
    if window.calibrator or window.field_poses is not None or not frame.imu_ok:
        delta = None
    window.tip.contacts.add(stamp, window.baseline, delta)
    ink = math.isfinite(pressure) and window.board_view.paper.ink_down(window.prefs.ink_threshold)
    window.tip.pressures.add(stamp, frame.seq, window.baseline, pressure, ink=ink)


def handle_vision(window, frame):
    """界面线程每显示一帧调用一次。frame 为 None 表示预览已清空或超时。"""
    # frame.source 区分 camera / video / demo。frame.received 是主机单调时钟秒数。
    # frame.hit.center 是原图像素 (x, y)。融合后的毫米坐标为 window.tip.xy（当前原点），缺测为 None。
    # 在这里增加轻量的视觉处理。不要把缺测替换成 (0, 0) 或沿用上次的位置。
    window.dot_xy_px = frame.hit.center if frame is not None and frame.hit is not None else None


# %% 01  Python 运行环境
def use_local_python():
    """双击时优先用本机专用环境。已从虚拟环境运行时，尊重当前解释器。"""
    if os.name != "nt" or sys.prefix != sys.base_prefix:
        return
    import subprocess

    python = PROJECT_DIR / ".venv-pen-monitor" / "Scripts" / "python.exe"
    if python.is_file() and python.resolve() != Path(sys.executable).resolve():
        result = subprocess.call([str(python), "-B", str(Path(__file__).resolve()), *sys.argv[1:]])
        raise SystemExit(result)


if __name__ == "__main__":
    use_local_python()

os.environ["PYQTGRAPH_QT_LIB"] = "PySide6"
import argparse
import bisect
import json
import math
import time
from queue import SimpleQueue
from threading import Condition, Event, Thread
from collections import deque
from contextlib import ExitStack
from dataclasses import dataclass, replace
from datetime import datetime
from functools import cached_property, lru_cache
from hashlib import sha256
from math import cos, pi, sin
from tempfile import NamedTemporaryFile

import numpy as np
import pyqtgraph as pg
import serial
from pyqtgraph.functions import ndarray_from_qpolygonf
from PySide6.QtCore import (
    QEvent,
    QLineF,
    QPointF,
    QRectF,
    QSize,
    QStandardPaths,
    Qt,
    QTimer,
    Signal,
)
from PySide6.QtGui import (
    QAction,
    QBrush,
    QColor,
    QFont,
    QIcon,
    QImage,
    QFontMetricsF,
    QKeySequence,
    QLinearGradient,
    QPainter,
    QPainterPath,
    QPen,
    QPixmap,
    QPolygonF,
    QRadialGradient,
    QShortcut,
    QTransform,
)
from PySide6.QtWidgets import (
    QApplication,
    QButtonGroup,
    QCheckBox,
    QComboBox,
    QDialog,
    QStyle,
    QStyleOptionComboBox,
    QStylePainter,
    QDoubleSpinBox,
    QFileDialog,
    QFrame,
    QHBoxLayout,
    QLabel,
    QMainWindow,
    QMessageBox,
    QPushButton,
    QSizePolicy,
    QSlider,
    QSpinBox,
    QStackedWidget,
    QVBoxLayout,
    QWidget,
)
from serial.tools import list_ports


def load_opencv():
    """只加载 OpenCV，保留当前 Python 的 NumPy、Qt 和串口环境。"""
    try:
        import cv2
    except ModuleNotFoundError as exc:
        if exc.name != "cv2" or not (VISION_RUNTIME / "cv2").is_dir():
            raise
        runtime = str(VISION_RUNTIME)
        sys.path.append(runtime)
        try:
            import cv2
        finally:
            sys.path.remove(runtime)
    return cv2


try:
    # 减少 Windows Media Foundation 首次打开 UVC 相机的初始化时间。
    os.environ.setdefault("OPENCV_VIDEOIO_MSMF_ENABLE_HW_TRANSFORMS", "0")
    cv2 = load_opencv()
    if __name__ in ("__main__", "__mp_main__"):
        cv2.setNumThreads(min(4, max(1, cv2.getNumThreads())))
    OPENCV_ERROR = ""
except (ImportError, OSError) as exc:
    cv2 = None
    OPENCV_ERROR = str(exc)

# %% 02  传感器快照、姿态解算和归零

# PCB top view: +X across the width to the right, +Y USB -> pen tip,
# +Z out of the U1/top face. U3 is on layer 2. ST Fig.4 and U3 pad
# positions give X: pin1->11, Y: pin4->1, Z: out of the bottom face.
SENSOR_TO_BOARD = np.diag([1.0, -1.0, -1.0])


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
    fields = line.strip().split(",")
    if len(fields) not in (20, 21):
        return None
    try:
        v = np.array([float(x) for x in fields])
        for i in (0, 1, 17, 18, 19, 20) if len(v) == 21 else (0, 1, 17, 18, 19):
            if not math.isfinite(v[i]) or v[i] < 0 or v[i] != int(v[i]):
                return None
        if any(v[i] not in (0, 1) for i in (2, 6, 10)):
            return None
        return Sample(
            int(v[0]),
            v[1] / 1e6,
            bool(v[2]) and bool(np.isfinite(v[3:6]).all()),
            v[3:6],
            bool(v[6]) and bool(np.isfinite(v[7:10]).all()),
            v[7:10],
            bool(v[10]) and bool(np.isfinite(v[11:17]).all()),
            v[11:14],
            v[14:17],
            tuple(int(x) for x in v[17:20]),
            v[20] / 1e6 if len(v) == 21 and math.isfinite(v[20]) else None,
        )
    except (ValueError, OverflowError):
        return None


def multiply(a, b):
    w, x, y, z = a
    W, X, Y, Z = b
    return np.array(
        [
            w * W - x * X - y * Y - z * Z,
            w * X + x * W + y * Z - z * Y,
            w * Y - x * Z + y * W + z * X,
            w * Z + x * Y - y * X + z * W,
        ]
    )


def rotation(q):
    w, x, y, z = q
    return np.array(
        [
            [1 - 2 * (y * y + z * z), 2 * (x * y - z * w), 2 * (x * z + y * w)],
            [2 * (x * y + z * w), 1 - 2 * (x * x + z * z), 2 * (y * z - x * w)],
            [2 * (x * z - y * w), 2 * (y * z + x * w), 1 - 2 * (x * x + y * y)],
        ]
    )


def gravity_quaternion(a):
    ax, ay, az = a
    roll = math.atan2(ay, az)
    pitch = math.atan2(-ax, math.hypot(ay, az))
    cr, sr = math.cos(roll / 2), math.sin(roll / 2)
    cp, sp = math.cos(pitch / 2), math.sin(pitch / 2)
    return np.array([cr * cp, sr * cp, cr * sp, -sr * sp])


class Attitude:
    """Gyro integration with proportional gravity correction (Mahony IMU form).

    No magnetic heading is used. Yaw is relative and may drift. Reject gaps and
    acceleration magnitudes far from gravity, not just malformed serial frames.
    """

    def __init__(self, sensor_to_body=None):
        self.sensor_to_body = np.eye(3) if sensor_to_body is None else np.asarray(sensor_to_body)
        self.q = np.array([1.0, 0.0, 0.0, 0.0])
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
            if not 0.75 < norm < 1.25:
                return False
            self.q = gravity_quaternion(accel)
            self.initialized = True
        imu_t = sample.imu_t if sample.imu_t is not None else sample.t
        if self.last_t is not None and imu_t <= self.last_t:
            return True
        dt = imu_t - self.last_t if self.last_t is not None else 0
        self.last_t = imu_t
        if not 0 < dt <= 0.2:
            return True
        omega = np.radians(self.sensor_to_body @ (sample.gyro - self.bias))
        if 0.85 < norm < 1.15:
            estimated = rotation(self.q).T @ np.array([0.0, 0.0, 1.0])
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
    if math.hypot(cosine, sine) < 0.004:  # within about 5 degrees of tip-up
        return None
    return math.degrees(math.atan2(sine, cosine))


def matrix_angles(r):
    return np.degrees(
        [
            math.atan2(r[2, 1], r[2, 2]),
            math.asin(float(np.clip(-r[2, 0], -1, 1))),
            math.atan2(r[1, 0], r[0, 0]),
        ]
    )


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
        return {k: v.tolist() if isinstance(v, np.ndarray) else v for k, v in vars(self).items()}


class CalibrationError(ValueError):
    pass


class CalibrationMotionError(CalibrationError):
    pass


class Calibrator:
    """Two seconds of live samples; pen uses mean, IMU requires stillness."""

    duration = 2.0

    def __init__(self, host_time, mode="both"):
        if mode not in ("pen", "imu", "both"):
            raise ValueError(mode)
        self.mode = mode
        self.started = host_time
        self.samples = []
        self.arrivals = []

    @property
    def progress(self):
        if len(self.samples) < 2:
            return 0.0
        return min(1.0, (self.samples[-1].t - self.samples[0].t) / self.duration)

    def feed(self, s, now):
        if (self.mode != "imu" and not s.pen_ok) or (self.mode != "pen" and not s.imu_ok):
            raise CalibrationError("传感器读数无效，请检查连接后重试")
        if self.samples:
            prev = self.samples[-1]
            dt, dh = s.t - prev.t, now - self.arrivals[-1]
            if s.seq != prev.seq + 1 or not 0 < dt <= 0.15 or dh > 0.3:
                raise CalibrationError("采样中断，未更改原基线")
        self.samples.append(s)
        self.arrivals.append(now)
        if self.progress < 1:
            return None
        device_span = s.t - self.samples[0].t
        host_span = now - self.arrivals[0]
        if len(self.samples) < 35 or abs(host_span - device_span) > 0.25:
            raise CalibrationError("数据积压或有效样本不足，请重试")
        p = np.array([x.pen for x in self.samples])
        a = np.array([x.accel for x in self.samples])
        g = np.array([x.gyro for x in self.samples])
        drift = np.linalg.norm(p[-10:].mean(0) - p[:10].mean(0))
        warning = ""
        if self.mode != "pen":
            accel_spread = float(np.max(a.std(0)))
            gyro_spread = float(np.max(g.std(0)))
            gyro_mean = float(np.linalg.norm(g.mean(0)))
            if (
                accel_spread > 0.08
                or gyro_spread > 3
                or gyro_mean > 8
                or np.max(np.linalg.norm(g, axis=1)) > 12
                or not 0.85 < np.linalg.norm(a.mean(0)) < 1.15
            ):
                raise CalibrationMotionError("IMU 未校准：检测到明显运动，请放下板子")
            if accel_spread > 0.025 or gyro_spread > 0.8 or gyro_mean > 8:
                warning = "采样有轻微运动；已按均值校准，如静止后仍漂移请重新校准"
        if self.mode != "imu":
            # Pen-only zero uses the measured mean, matching the exhibition monitor.
            # Variability is advisory; never automatically track the baseline afterward.
            sigma = p.std(0)
            noise_limit = min(40.0, max(15.0, 0.005 * np.linalg.norm(p.mean(0))))
            drift_limit = max(12.0, 3 * np.linalg.norm(sigma) / math.sqrt(10))
            if np.max(sigma) > noise_limit or drift > drift_limit:
                warning = f"采样波动 {np.max(sigma):.1f} µT，首尾差 {drift:.1f} µT；如未空载请重新归零"
                if self.mode == "both":
                    raise CalibrationError("笔头未归零：" + warning)
        reference = [x.board for x in self.samples if x.board_ok]
        board = np.mean(reference, axis=0) if len(reference) >= 35 and self.mode != "imu" else None
        return Baseline(p.mean(0), p.std(0), g.mean(0), a.mean(0), len(p), warning, board)


class SettledImuCalibrator(Calibrator):
    """Average a fresh 2s window; tolerate small movements, retry obvious motion."""

    timeout = 15.0

    def __init__(self, host_time):
        super().__init__(host_time, mode="imu")
        self.waiting_for_still = False

    def feed(self, s, now):
        if now - self.started > self.timeout:
            raise CalibrationError("IMU 未校准：15 秒内未获得连续静止数据")
        # Clicking or setting down the board can disturb the first few samples.
        if now - self.started < 0.35:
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
        dt = t - self.t if self.t is not None else 0
        if self.value is not None and self.t is not None and dt == 0:
            return self.value
        if self.value is None or not 0 < dt < 0.25:
            self.value = np.asarray(value).copy()
        else:
            alpha = 1 - math.exp(-dt / 0.10)
            self.value += alpha * (value - self.value)
        self.t = t
        return self.value


def expanded_scale(current, magnitude, deadzone):
    """Only expand, in 1/2/5 steps. No shrinking or altering measured values."""
    target = max(current, 1.2 * magnitude, 5 * deadzone)
    decade = 10 ** math.floor(math.log10(max(1.0, target)))
    for n in (1, 2, 5, 10):
        if n * decade >= target:
            return min(50000.0, float(n * decade))


def direction(delta, sigma, axes=(0, 1), invert_x=False, invert_y=False, angle=0, snap_to_zero=True):
    v = np.asarray(delta)[list(axes)].copy()
    v *= [-1 if invert_x else 1, -1 if invert_y else 1]
    theta = math.radians(angle)
    v = np.array([[math.cos(theta), -math.sin(theta)], [math.sin(theta), math.cos(theta)]]) @ v
    threshold = max(1.0, 3 * np.linalg.norm(np.asarray(sigma)[list(axes)]))
    magnitude = float(np.linalg.norm(v))
    # Curves retain all corrected measurements; only the indicator has a dead zone.
    if snap_to_zero and magnitude <= threshold:
        return np.zeros(2), None, magnitude, threshold
    return v, math.degrees(math.atan2(v[1], v[0])) % 360, magnitude, threshold


# %% 03  双磁传感器的三姿态标定与环境磁场补偿

# Board MLX raw XYZ -> nominal tip XYZ, using column vectors in microteslas.
BOARD_TO_NOMINAL_TIP = np.array([[0.0, 1.0, 0.0], [0.0, 0.0, -1.0], [-1.0, 0.0, 0.0]])
FORMAT = "penscope/board-y-negz-negx/tip-z/v1"


def tip_matrix(degrees):
    angle = math.radians(degrees)
    c, s = math.cos(angle), math.sin(angle)
    return np.array([[c, -s, 0.0], [s, c, 0.0], [0.0, 0.0, 1.0]]) @ BOARD_TO_NOMINAL_TIP


@dataclass
class Pose:
    pen: np.ndarray
    board: np.ndarray
    centers: tuple[np.ndarray, np.ndarray]


class PoseCapture(Calibrator):
    def __init__(self, host_time):
        super().__init__(host_time, mode="pen")

    def feed(self, sample, now):
        if not sample.board_ok:
            raise CalibrationError("板载霍尔数据中断，请重采当前姿态")
        if super().feed(sample, now) is None:
            return None
        # The board is sampled at up to 50 Hz, even in a 333 Hz USB stream.
        # Give successive 50 ms intervals equal weight in each pose.
        groups = {}
        for frame in self.samples:
            index = int((frame.t - self.samples[0].t + 1e-7) / 0.05)
            groups.setdefault(index, []).append(frame)
        pen = np.array([np.mean([s.pen for s in group], axis=0) for group in groups.values()])
        board = np.array([np.mean([s.board for s in group], axis=0) for group in groups.values()])
        if len(pen) < 30:
            raise CalibrationError("采样不足，请重采当前姿态")
        gyros = [np.linalg.norm(s.gyro) for s in self.samples if s.imu_ok]
        if gyros and np.percentile(gyros, 90) > 10:
            raise CalibrationError("检测到转笔，请停稳后重采当前姿态")
        for rows in (board, pen):
            if np.max(rows.std(0)) > 8 or np.linalg.norm(rows[-10:].mean(0) - rows[:10].mean(0)) > 6:
                raise CalibrationError("磁场仍在变化，请保持空载、停稳后重采")
        return Pose(
            np.asarray([s.pen for s in self.samples]),
            np.asarray([s.board for s in self.samples]),
            (pen.mean(0), board.mean(0)),
        )


def pose_difference(first, other):
    p0, h0 = first.centers
    p1, h1 = other.centers
    q = BOARD_TO_NOMINAL_TIP @ (h1 - h0)
    p = p1 - p0
    if min(np.linalg.norm(q[:2]), np.linalg.norm(p[:2])) < 12:
        raise CalibrationError("姿态变化不足，请把笔明显转开或倾斜后重采")
    return q, p


def estimate_angle(first, second):
    q, p = pose_difference(first, second)
    degrees = math.degrees(math.atan2(q[0] * p[1] - q[1] * p[0], q[:2] @ p[:2]))
    return degrees


def check_prediction(a, b, matrix):
    q, p = pose_difference(a, b)
    prediction = matrix @ (b.centers[1] - a.centers[1])
    error = np.linalg.norm(p - prediction)
    # The residual must be substantially smaller than the unloaded signal
    # being removed. Check axial agreement as well as the estimated XY twist.
    if error > min(0.40 * np.linalg.norm(p), max(4.0, 0.32 * np.linalg.norm(q[:2]))):
        raise CalibrationError("两颗霍尔的变化不匹配，请保持笔头悬空，远离磁性物体后重采")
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
        return Baseline(
            self.pen.copy(),
            self.sigma.copy(),
            np.zeros(3),
            np.zeros(3),
            self.count,
            board=self.board.copy(),
        )

    def as_dict(self):
        return dict(
            angle_deg=self.angle,
            pen=self.pen.tolist(),
            board=self.board.tolist(),
            sigma=self.sigma.tolist(),
            count=self.count,
            validation_uT=self.validation_error,
        )

    @classmethod
    def fit(cls, first, second, third):
        angle = estimate_angle(first, second)
        matrix = tip_matrix(angle)
        check_prediction(first, second, matrix)
        q, _ = pose_difference(first, second)
        v, _ = pose_difference(first, third)
        area = abs(q[0] * v[1] - q[1] * v[0])
        if area < 0.22 * np.linalg.norm(q[:2]) * np.linalg.norm(v[:2]):
            raise CalibrationError("第三姿态方向太接近前两个，请换个方向或倾斜笔杆")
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
        if item.device.replace("/dev/tty.", "/dev/cu.") == port.replace("/dev/tty.", "/dev/cu."):
            if item.serial_number and item.vid is not None and item.pid is not None:
                return f"usb:{item.vid:04x}:{item.pid:04x}:{item.serial_number}"
    # No serial number: the port cannot reliably identify a different assembly.
    return None


def profile_path(directory, key):
    return Path(directory) / (sha256(key.encode()).hexdigest() + ".json")


def save_profile(directory, key, profile):
    path = profile_path(directory, key)
    path.parent.mkdir(parents=True, exist_ok=True)
    payload = dict(format=FORMAT, device=key, **profile.as_dict())
    tmp = None
    try:
        with NamedTemporaryFile("w", dir=path.parent, delete=False, encoding="utf-8") as f:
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
        data = json.loads(profile_path(directory, key).read_text(encoding="utf-8"))
    except FileNotFoundError:
        return None
    if not isinstance(data, dict) or data.get("format") != FORMAT or data.get("device") != key:
        raise ValueError("标定文件与本设备或坐标系不匹配")
    try:
        vectors = [np.asarray(data[k], dtype=float) for k in ("pen", "board", "sigma")]
        angle, error = float(data["angle_deg"]), float(data["validation_uT"])
        count = data["count"]
        if (
            any(v.shape != (3,) or not np.isfinite(v).all() for v in vectors)
            or np.any(vectors[2] < 0)
            or not -180 <= angle <= 180
            or not 0 <= error < math.inf
            or type(count) is not int
            or count < 3
        ):
            raise ValueError
    except (KeyError, TypeError, ValueError, OverflowError) as exc:
        raise ValueError("标定文件内容无效") from exc
    return FieldProfile(angle, *vectors, count, error)


# %% 04  模拟器和三组演示动作

PLAYBACK_RATES = (0.25, 0.5, 1.0, 1.5, 2.0)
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


# %% 05  CSV 和 JSONL 采集文件


def default_recording_dir():
    return RECORDING_DIR


class Recording:
    def __init__(self, directory):
        directory.mkdir(parents=True, exist_ok=True)
        self.path = directory / (datetime.now().strftime("%Y%m%d_%H%M%S_%f") + "_usb.csv")
        self.frames = 0
        with ExitStack() as files:
            self.csv = files.enter_context(self.path.open("x", buffering=1, encoding="utf-8"))
            try:
                self.events = files.enter_context(
                    self.path.with_suffix(".jsonl").open("x", buffering=1, encoding="utf-8")
                )
            except OSError:
                files.close()
                self.path.unlink()
                raise
            self.files = files.pop_all()

    def sample(self, raw):
        self.csv.write(raw + "\n")
        self.frames += 1

    def event(self, kind, **data):
        payload = dict(event=kind, wall_time=datetime.now().isoformat(), **data)
        self.events.write(json.dumps(payload, ensure_ascii=False) + "\n")

    def close(self):
        self.files.close()


# %% 06  接触判断与相对挤压

PAPER_AXES = np.array([[-1.0, 0.0, 0.0], [0.0, 1.0, 0.0]])
PAPER_NORMAL = -np.cross(*PAPER_AXES)
PAPER_CENTER = np.array([0.0, 98.0, 0.0])
PAPER_HALF = np.array([250.0, 230.0])
CONTACT_SETTLE = 0.03
STRONG_CONTACT_SETTLE = 0.008  # two distinct frames at 100 Hz


def compass_to_paper(vector):
    """Convert compass right/up to paper right/down."""
    return np.array([vector[0], -vector[1]])


class PaperContact:
    def __init__(self):
        self.lift()

    def lift(self):
        self.down = False
        self.pressure = 0.0
        self.load_ut = 0.0
        self.contact_since = None
        self.strong_since = None
        self.last_t = None

    def update(self, t, delta, sigma, full_scale, *, ambient_change=0.0):
        if self.last_t is not None and not 0 < t - self.last_t <= 0.15:
            self.lift()
        # Axial compression can occur without a lateral bend. Use each
        # channel's unloaded noise so a noisy Z cannot hide a light XY press.
        load = np.array([np.linalg.norm(delta[:2]), abs(delta[2])]) - ambient_change
        noise = np.maximum(8.0, 4.0 * np.array([np.linalg.norm(sigma[:2]), sigma[2]]))
        if np.all(load <= (0.7 if self.down else 1.0) * noise):
            self.lift()
            return
        if self.contact_since is None:
            self.contact_since = t
        self.last_t = t
        if not self.down:
            if np.any(load >= 2.0 * noise):
                if self.strong_since is None:
                    self.strong_since = t
            else:
                self.strong_since = None
            strong = self.strong_since is not None and t - self.strong_since >= STRONG_CONTACT_SETTLE
            if not strong and t - self.contact_since < CONTACT_SETTLE:
                return
        self.down = True
        self.load_ut = float(np.linalg.norm(np.maximum(load, 0.0)))
        response = np.maximum(0.0, load - 0.7 * noise) / np.maximum(1.0, full_scale - 0.7 * noise)
        self.pressure = min(1.0, float(np.linalg.norm(response)))

    def ink_down(self, threshold):
        return self.down and math.isfinite(self.load_ut) and self.load_ut >= threshold


# %% 07  笔毛中心线几何


def bent_centerline(theta_tip, L=24.0, N=40, azimuth_deg=40.0):
    """夹持在根部的悬臂梁, 弯成圆弧.

    theta_tip: 尖端切线相对初始方向的转角(rad); 0=笔直.
    返回 (pos, tang): 各 (N,3), 中线点(mm) 与 该点局部单位切线.
    约定: 根部在原点, 初始沿 -z(轴向, 朝尖端); 在 XY 面内 azimuth 方向弯曲.
    """
    axis1 = np.array([0.0, 0.0, -1.0])  # 初始切线
    phi = np.radians(azimuth_deg)
    axis2 = np.array([np.cos(phi), np.sin(phi), 0.0])  # 弯曲方向(XY 面内)
    s = np.linspace(0.0, L, N)
    kappa = theta_tip / L if L > 0 else 0.0  # 曲率(圆弧)
    th = kappa * s  # 各点累计转角
    tang = np.cos(th)[:, None] * axis1 + np.sin(th)[:, None] * axis2
    if kappa == 0.0:
        pos = s[:, None] * axis1
    else:
        pos = (np.sin(th)[:, None] * axis1 + (1.0 - np.cos(th))[:, None] * axis2) / kappa
    return pos, tang


# %% 08  笔锋三维截面和原版视图

BG = "#111e30"
MUTED = "#91a5bd"
CYAN = "#46dfcb"
CLASSIC_AXES = ["#46dfcb", "#a799ff", "#ffbe70"]


class OrbitView(QWidget):
    def __init__(self):
        super().__init__()
        self.setAttribute(Qt.WA_OpaquePaintEvent)
        self.oblique = False
        self.camera = np.eye(3)
        self.drag_pos = None
        self.setCursor(Qt.OpenHandCursor)
        self.setToolTip("按住左键拖动，或用触控板滚动，可 360° 环绕查看")

    def reset_view(self, oblique=False):
        self.oblique = oblique
        self.camera = np.eye(3)
        self.update()

    def orbit(self, dx, dy):
        yaw, pitch = np.radians([dx * 0.6, dy * 0.6])
        c, s = math.cos(yaw), math.sin(yaw)
        horizontal = np.array([[c, 0, s], [0, 1, 0], [-s, 0, c]])
        c, s = math.cos(pitch), math.sin(pitch)
        vertical = np.array([[1, 0, 0], [0, c, -s], [0, s, c]])
        self.camera = vertical @ horizontal @ self.camera
        self.update()

    def mousePressEvent(self, event):
        if event.button() == Qt.LeftButton:
            self.drag_pos = event.position()
            self.setCursor(Qt.ClosedHandCursor)
            event.accept()
        else:
            super().mousePressEvent(event)

    def mouseMoveEvent(self, event):
        if self.drag_pos is not None and event.buttons() & Qt.LeftButton:
            delta = event.position() - self.drag_pos
            self.drag_pos = event.position()
            self.orbit(delta.x(), delta.y())
            event.accept()
        else:
            super().mouseMoveEvent(event)

    def mouseReleaseEvent(self, event):
        if event.button() == Qt.LeftButton:
            self.drag_pos = None
            self.setCursor(Qt.OpenHandCursor)
            event.accept()
        else:
            super().mouseReleaseEvent(event)

    def wheelEvent(self, event):
        delta = event.pixelDelta()
        if delta.isNull():
            delta = event.angleDelta() / 4
        self.orbit(delta.x(), delta.y())
        event.accept()


class DirectionDial(OrbitView):
    def __init__(self):
        super().__init__()
        self.setMinimumSize(250, 100)
        self.vector = np.zeros(2)
        self.usb_heading = None
        self.full_scale = 150.0
        self.active = False

    def paintEvent(self, event):
        p = QPainter(self)
        p.fillRect(self.rect(), QColor(BG))
        p.setRenderHint(QPainter.Antialiasing)
        cx, cy = self.width() / 2, self.height() / 2
        radius = min(cx - 40, cy - 28)
        p.setFont(QFont("Arial", 10))
        origin = np.array([cx, cy])
        vector = self.vector if self.active else np.zeros(2)
        fraction = min(1.0, np.linalg.norm(vector) / self.full_scale)
        local_tip = brush_tip_rings(vector, self.full_scale) - [0, TIP_ROOT, 0]
        apex = TIP_FRONT_VIEW @ local_tip[-1].mean(axis=0)
        reach = np.linalg.norm(apex[:2])
        scale = radius * fraction / reach if reach > 1e-7 else 2 * radius / (TIP_LENGTH * MAX_BEND)
        # The nib is viewed end-on. Mirror the paper's horizontal coordinate
        # after brush yaw and before the independent mouse-orbit camera.
        paper_to_dial = self.camera @ np.diag([-1.0, 1.0, 1.0])
        front = paper_to_dial @ TIP_FRONT_VIEW
        extent = np.max(np.abs((local_tip @ front.T)[:, :, :2]) * scale)
        zoom = min(1.0, radius / max(extent, 1.0))
        screen = np.array([zoom, -zoom])
        # Raw magnetic angles, the USB mark and the tuft share the same view.
        turn = math.radians(self.usb_heading - 270.0) if self.usb_heading is not None else 0.0
        c, s = math.cos(turn), math.sin(turn)
        sensor_axes = np.array([[-c, -s], [-s, c]])
        projected_axes = paper_to_dial[:2, :2] @ sensor_axes

        def on_ring(x, y, padding=0.0):
            pos = projected_axes @ [x, y]
            return QPointF(*(origin + screen * (radius + padding) * pos))

        ring = (DIAL_RING @ paper_to_dial.T)[:, :2] * (radius * screen)
        p.setBrush(Qt.NoBrush)
        p.setPen(QPen(QColor("#2b4058"), 1))
        outline = QPolygonF()
        outline.resize(len(ring))
        outline_xy = ndarray_from_qpolygonf(outline)
        for f in (0.33, 0.67, 1):
            outline_xy[:] = origin + f * ring
            p.drawPolygon(outline)
        p.setPen(QPen(QColor("#314960"), 1, Qt.DashLine))
        p.drawLine(on_ring(-1, 0), on_ring(1, 0))
        p.drawLine(on_ring(0, -1), on_ring(0, 1))
        p.setPen(QColor(MUTED))
        for x, y, deg in [(1, 0, 0), (0, 1, 90), (-1, 0, 180), (0, -1, 270)]:
            point = on_ring(x, y, padding=15.0)
            p.drawText(QRectF(point.x() - 18, point.y() - 10, 36, 20), Qt.AlignCenter, f"{deg}°")
        if self.usb_heading is not None:
            p.setPen(QPen(QColor("#ffbe70"), 3))
            p.drawLine(on_ring(0, -0.87), on_ring(0, -1))
        colors = TIP_COLORS if self.active else ["#607080"] * len(TIP_COLORS)
        draw_surface(p, [local_tip], [colors], front, scale * zoom, origin)
        end = QPointF(*(origin + (paper_to_dial @ apex)[:2] * scale * screen))
        p.setPen(Qt.NoPen)
        p.setBrush(QColor(CYAN if self.active else "#8999a9"))
        p.drawEllipse(end, 3.5, 3.5)
        p.end()


def board_projection(matrix, oblique=False):
    """Reference pose: U1 face up and USB toward the top of the screen."""
    az, el = math.radians(-28), math.radians(48)
    camera = np.array(
        [
            [math.cos(az), -math.sin(az), 0],
            [math.sin(az) * math.sin(el), math.cos(az) * math.sin(el), math.cos(el)],
            [-math.sin(az) * math.cos(el), -math.cos(az) * math.cos(el), math.sin(el)],
        ]
    )
    reference = np.diag([-1.0, -1.0, 1.0])
    return (camera if oblique else np.eye(3)) @ reference @ matrix


# Body +Y points from USB to tip.
# The barrel dimensions follow the 200 mm print; tip dimensions are illustrative.
TIP_ROOT = 86.0
TIP_LENGTH = 28.0
MAX_BEND = math.radians(72)
BEND_AXES = np.array([[0.0, 0.0, 1.0], [-1.0, 0.0, 0.0]])
TIP_STATIONS = np.linspace(0.0, 1.0, 13)
TIP_RADII = np.interp(TIP_STATIONS, [0, 0.18, 0.37, 0.60, 0.83, 1], [4.9, 5.3, 5.0, 3.8, 1.9, 0.12])
TIP_COLORS = ["#ede2c8"] * 4 + ["#d0bea0"] * 3 + ["#9c897a"] * 2 + ["#786b64"] * 3
# Look from the tip toward the ferrule. Match the dial's handedness on screen:
# body +Z points right, -X points up, and +Y (the tip) draws nearest.
TIP_FRONT_VIEW = np.vstack((BEND_AXES, [0.0, 1.0, 0.0]))
_DIAL_PHASE = np.linspace(0, 2 * math.pi, 97)
DIAL_RING = np.column_stack((np.cos(_DIAL_PHASE), np.sin(_DIAL_PHASE), np.zeros_like(_DIAL_PHASE)))
_AZ = np.linspace(0.0, 2 * math.pi, 16, endpoint=False)
_COS, _SIN = np.cos(_AZ), np.sin(_AZ)


def brush_tip_rings(vector, full_scale):
    """Map the dial press to the observed tuft bend: +u toward +Z, +v toward -X."""
    u, v = np.asarray(vector, dtype=float) / full_scale
    bend = MAX_BEND * min(1.0, math.hypot(u, v))
    # The simulation uses a -Z shaft and an XY bend plane. Convert to brush XYZ.
    lateral_x, _, lateral_z = np.array([u, v]) @ BEND_AXES
    azimuth = math.degrees(math.atan2(lateral_z, lateral_x))
    pos, tan = bent_centerline(bend, L=TIP_LENGTH, N=len(TIP_STATIONS), azimuth_deg=azimuth)
    center = np.column_stack((pos[:, 0], TIP_ROOT - pos[:, 2], pos[:, 1]))
    tangent = np.column_stack((tan[:, 0], -tan[:, 2], tan[:, 1]))
    # Carry each circular section with the tangent, fixing the root to the ferrule.
    axis = np.array([math.sin(math.radians(azimuth)), 0.0, -math.cos(math.radians(azimuth))])
    lateral = np.cross(tangent, axis)
    angles = _AZ + math.radians(azimuth)
    offsets = -np.sin(angles)[:, None] * axis + np.cos(angles)[:, None] * lateral[:, None, :]
    return center[:, None, :] + TIP_RADII[:, None, None] * offsets


def contact_tip_rings(vector, full_scale, pressure, pose, normal):
    """Shorten the tuft along its shaft and spread its distal hairs on the sheet."""
    shaft = pose[:, 1]
    magnitude = np.linalg.norm(vector)
    lateral = compass_to_paper(vector) @ PAPER_AXES / max(magnitude, 1e-12)
    bend = MAX_BEND * min(1.0, magnitude / full_scale)
    reach = TIP_LENGTH * np.sinc(bend / np.pi) * (1.0 - 0.44 * pressure)
    sweep = 0.5 * TIP_LENGTH * bend * np.sinc(bend / (2.0 * np.pi)) ** 2
    drop = max(0.0, 6.5 - reach * abs(shaft @ normal))
    t = TIP_STATIONS[:, None]
    u = np.minimum(t / TIP_STATIONS[-2], 1.0)
    centers = (
        TIP_ROOT * shaft
        + reach * u * (2.0 - u) * shaft
        + sweep * t * t * lateral
        - drop * u * u * (3.0 - 2.0 * u) * normal
    )

    # Transport the round ferrule section onto the paper by the shortest
    # rotation from shaft to -normal. This also works for a purely axial load.
    ring = _COS[:, None] * pose[:, 0] + _SIN[:, None] * pose[:, 2]
    flat_ring = ring + (ring @ normal)[:, None] * (shaft - normal) / (1.0 - shaft @ normal)
    flat = np.clip((t - 0.45) / 0.45, 0.0, 1.0)
    flat = (flat * flat * (3.0 - 2.0 * flat))[:, :, None]
    offsets = (1.0 - flat) * ring + flat * flat_ring
    radii = TIP_RADII + pressure * np.interp(TIP_STATIONS, [0.0, 0.45, 0.78, 1.0], [0.0, 0.5, 1.8, 3.2])
    return centers[:, None, :] + radii[:, None, None] * offsets


def brush_on_paper(pose, vector, paper_vector, full_scale, contact):
    """Return the body translation and world-space nib for this sensor sample."""
    shaft = pose[:, 1]
    normal = PAPER_NORMAL if shaft @ PAPER_NORMAL <= 0 else -PAPER_NORMAL
    if contact.down:
        tip = contact_tip_rings(paper_vector, full_scale, contact.pressure, pose, normal)
    else:
        tip = brush_tip_rings(vector, full_scale) @ pose.T
    # Fix the tangential position of the ferrule. Changing the load can move
    # the tip sideways by bending it, but cannot translate the pen along the page.
    shift = PAPER_CENTER - (TIP_ROOT + TIP_LENGTH) * shaft
    heights = (tip + shift - PAPER_CENTER) @ normal
    if contact.down:
        shift -= np.mean(heights[-1]) * normal
    else:
        shift += (6.0 - np.min(heights)) * normal
    tip = tip + shift
    if contact.down:
        heights = (tip - PAPER_CENTER) @ normal
        tip -= np.minimum(heights, 0.0)[:, :, None] * normal
    return shift, tip


def _round_sections(profile):
    return np.array([np.column_stack((r * _COS, np.full_like(_COS, y), r * _SIN)) for y, r in profile])


@lru_cache(maxsize=32)
def surface_palette(bands):
    # A face has only a finite number of integer lightness levels. Reuse
    # Qt brush/pen objects for both the surface and its longitudinal fiber.
    materials = np.repeat(np.arange(len(bands)), len(_AZ)).reshape(len(bands), -1)
    colors = list(bands)
    if "#99643c" in bands:
        materials[bands.index("#99643c"), 3] = len(colors)
        colors.append("#dfb97a")
    palette = []
    for color in colors:
        row = []
        for light in range(44, 110):
            fill = QColor(color).lighter(light)
            row.append((fill, QPen(fill, 0.65), QPen(fill.darker(118), 0.55)))
        palette.append(row)
    return materials.ravel(), palette


def draw_surface(p, rings, colors, matrix, scale, origin):
    # Compute all face coordinates and their depth order in arrays; the only
    # per-face work at the Python/Qt boundary is submitting a filled polygon.
    polygons, depths, styles, hairs = [], [], [], []
    for mesh, bands in zip(rings, colors):
        view = mesh @ matrix.T
        nxt = np.roll(view, -1, axis=1)
        faces = np.stack((view[:-1], nxt[:-1], nxt[1:], view[1:]), axis=2).reshape(-1, 4, 3)
        normals = np.cross(faces[:, 1] - faces[:, 0], faces[:, 3] - faces[:, 0])
        normals /= np.maximum(1e-9, np.linalg.norm(normals, axis=1, keepdims=True))
        normals *= np.where(normals[:, 2:] < 0, -1.0, 1.0)
        shade = np.clip((76 + 32 * (normals @ [-0.45, 0.25, 0.86])).astype(int), 44, 109) - 44
        materials, palette = surface_palette(tuple(bands))
        styles.extend(palette[m][k] for m, k in zip(materials, shade))
        polygons.append(faces[:, :, :2] * [scale, -scale] + origin)
        depths.append(faces[:, :, 2].mean(axis=1))
        hairs.extend([mesh is rings[-1] and scale > 1.0] * len(faces))
    xy = np.concatenate(polygons)
    order = np.argsort(np.concatenate(depths))
    fibers = 0.7 * xy[:, [0, 3]] + 0.3 * xy[:, [1, 2]]
    quad = QPolygonF()
    quad.resize(4)
    vertices = ndarray_from_qpolygonf(quad)
    for idx in order:
        fill, edge, fiber_pen = styles[idx]
        p.setBrush(fill)
        p.setPen(edge)
        vertices[:] = xy[idx]
        p.drawPolygon(quad)
        if hairs[idx]:
            p.setPen(fiber_pen)
            start, end = fibers[idx]
            p.drawLine(QLineF(start[0], start[1], end[0], end[1]))


class BrushView(OrbitView):
    def __init__(self):
        super().__init__()
        self.setMinimumSize(250, 100)
        self.matrix = np.eye(3)
        self.oblique = True
        self.active = False
        self.tip_active = False
        self.vector = np.zeros(2)
        self.full_scale = 400.0
        self.paper = PaperContact()
        self.paper_vector = np.zeros(2)
        self.shaft = _round_sections(
            [
                (-115, 0.1),
                (-115, 5.6),
                (-113, 6.5),
                (-109, 6.5),
                (-108, 6.3),
                (65, 6.3),
                (67, 6.3),
                (69, 6.5),
                (81, 6.1),
                (83, 6.2),
                (86, 5.1),
            ]
        )
        self.shaft_colors = [
            "#a8b8c3",
            "#afbdc3",
            "#55433a",
            "#c99d52",
            "#99643c",
            "#e0b678",
            "#503c33",
            "#514039",
            "#d5a85c",
            "#392e29",
        ]

    def paintEvent(self, event):
        p = QPainter(self)
        p.fillRect(self.rect(), QColor(BG))
        p.setRenderHint(QPainter.Antialiasing)
        w, h = self.width(), self.height()
        pose = self.matrix
        camera = self.camera @ board_projection(np.eye(3), self.oblique)
        vector = self.vector if self.tip_active else (0.0, 0.0)
        shift, tip = brush_on_paper(pose, vector, self.paper_vector, self.full_scale, self.paper)
        shaft = self.shaft @ pose.T + shift
        corners = PAPER_CENTER + (PAPER_HALF * [[-1, -1], [1, -1], [1, 1], [-1, 1]]) @ PAPER_AXES
        # Frame the full brush at a readable size. Use its unloaded length
        # for framing so pressing harder cannot pan or zoom the paper.
        projected = (corners @ camera.T)[:, :2]
        brush_length = TIP_ROOT + TIP_LENGTH + 115.0
        scale = min(w - 80.0, h - 64.0) / brush_length
        screen = np.array([scale, -scale])
        tail_offset = (camera @ (-brush_length * pose[:, 1]))[:2] * screen
        anchor = np.clip(
            [w / 2, h / 2],
            [24, 24] - np.minimum(tail_offset, 0.0),
            [w - 48, h - 30] - np.maximum(tail_offset, 0.0),
        )
        center = anchor - projected.mean(axis=0) * screen
        xy = projected * screen + center
        p.setBrush(QColor("#f1e7d4"))
        p.setPen(QPen(QColor("#aa9b82"), 1))
        p.drawPolygon(QPolygonF([QPointF(*pt) for pt in xy]))
        shaft_colors = self.shaft_colors if self.active else ["#536475"] * len(self.shaft_colors)
        tip_colors = TIP_COLORS if self.tip_active else ["#71818c"] * len(TIP_COLORS)
        draw_surface(p, [shaft, tip], [shaft_colors, tip_colors], camera, scale, center)
        tail = camera @ (pose @ [0, -108.0, 0] + shift)
        p.setFont(QFont("Arial", 9))
        p.setPen(QColor(MUTED))
        p.drawText(QPointF(*(center + tail[:2] * screen + [9, 5])), "USB")
        p.end()


# %% 09  串口、归零、数据采集和原版窗口

CLASSIC_STYLE = """
QMainWindow, QWidget#root { background:#0a1322; color:#e8eff8; }
QWidget { color:#e8eff8; font-size:13px; }
QFrame#card { background:#111e30; border:1px solid #24354c; border-radius:14px; }
QLabel { background:transparent; border:0; }
QLabel#muted { color:#91a5bd; }
QLabel#title { font-size:25px; font-weight:700; }
QLabel#section { font-size:16px; font-weight:600; }
QPushButton, QComboBox, QSpinBox, QDoubleSpinBox { background:#1b2d44;
  border:1px solid #354a64; border-radius:7px; padding:7px 10px; }
QPushButton:hover { background:#2a405b; }
QPushButton:disabled { color:#64748b; border-color:#24354c; }
QPushButton#primary { background:#37cdb6; color:#082b29; font-weight:700; }
QPushButton#primary:disabled { background:#244c4e; color:#8bb5b1; }
QComboBox QAbstractItemView { background:#1b2d44; selection-background-color:#345578; }
QCheckBox { spacing:5px; }
QStatusBar { background:#0a1322; color:#91a5bd; }
"""


def classic_label(text, name="muted"):
    obj = QLabel(text)
    obj.setObjectName(name)
    return obj


def card():
    frame = QFrame()
    frame.setObjectName("card")
    layout = QVBoxLayout(frame)
    layout.setContentsMargins(16, 12, 16, 12)
    layout.setSpacing(6)
    return frame, layout


class MonitorWindow(QMainWindow):
    def __init__(self, port=None, replay=None, log_dir=None, profile_dir=None):
        super().__init__()
        self.setAttribute(Qt.WA_DeleteOnClose, True)
        self.setWindowTitle("PenScope 0.18.4 · 笔杆传感器监控")
        self.resize(1320, 940)
        self.setMinimumSize(1160, 900)
        self.setStyleSheet(CLASSIC_STYLE)
        self.serial = None
        self.buffer = b""
        self.replay_path = replay
        self.replay_frames = []
        self.replay_index = 0
        self.replay_started = 0
        self.baseline = None
        self.calibrator = None
        self.profile_dir = (
            Path(profile_dir)
            if profile_dir is not None
            else Path(QStandardPaths.writableLocation(QStandardPaths.GenericDataLocation))
            / "PenScope"
            / "hall"
        )
        self.device_key = None
        self.field_profile = None
        self.field_poses = None
        self.pose_capture = None
        self.attitude = Attitude(SENSOR_TO_BOARD)
        self.imu_calibrator = None
        self.imu_calibrated = False

        self.last = None
        self.last_arrival = 0
        self.last_tick = time.monotonic()
        self.arrivals = deque(maxlen=1001)
        self.host_arrivals = deque(maxlen=1001)
        self.history = deque(maxlen=10500)
        self.received = 0
        self.gaps = 0
        self.malformed = 0
        self.calibration_count = 0
        self.latest_delta = None
        self.heading_reference = None
        self.heading_change = None
        self.local_bend = np.zeros(2)
        self.tip_direction = None
        self.log_dir = Path(log_dir) if log_dir is not None else default_recording_dir()
        self.recording = None
        self.skip_partial_record = False
        self._build_ui()
        quit_action = QAction("退出 PenScope", self)
        quit_action.setShortcut(QKeySequence.Quit)
        quit_action.setMenuRole(QAction.QuitRole)
        quit_action.triggered.connect(self.close)
        self.menuBar().addMenu("文件").addAction(quit_action)
        self.refresh_ports()
        self.timer = QTimer(self)
        self.timer.timeout.connect(self.tick)
        self.timer.start(5)
        self.repaint_timer = QTimer(self)
        self._presented_state = None
        self._readout_pending = False
        self._next_readout = 0.0
        self.repaint_timer.setTimerType(Qt.PreciseTimer)
        self.repaint_timer.timeout.connect(self.present_latest)
        self.repaint_timer.start(16)
        if replay:
            self.replay_frames = [
                s
                for line in Path(replay).read_text().splitlines()
                if (s := parse_sample(line)) is not None
            ]
            if not self.replay_frames:
                raise ValueError("回放文件没有有效的 20 或 21 列传感器数据")
            self.replay_started = time.monotonic()
            self.port_box.setEnabled(False)
            self.connect_button.setEnabled(False)
            self.connection.setText("●  文件回放 · 非实时硬件")
        elif port:
            self.port_box.setCurrentText(port)
            QTimer.singleShot(100, self.toggle_connection)

    def _build_ui(self):
        root = QWidget()
        root.setObjectName("root")
        self.setCentralWidget(root)
        outer = QVBoxLayout(root)
        outer.setContentsMargins(24, 20, 24, 14)
        outer.setSpacing(14)
        top = QHBoxLayout()
        titles = QVBoxLayout()
        titles.addWidget(classic_label("PenScope  /  笔尖与姿态", "title"))
        titles.addWidget(classic_label("四层长条板 · USB 实时采集 · 笔头 MLX90393 + IMU"))
        top.addLayout(titles)
        top.addStretch()
        self.port_box = QComboBox()
        self.port_box.setEditable(True)
        self.port_box.setMinimumWidth(230)
        self.refresh = QPushButton("刷新")
        self.refresh.clicked.connect(self.refresh_ports)
        self.connect_button = QPushButton("连接")
        self.connect_button.clicked.connect(self.toggle_connection)
        self.record_button = QPushButton("开始采集")
        self.record_button.setEnabled(False)
        self.record_button.setToolTip("保存这段 USB 原始数据和校准信息，停止后继续预览")
        self.record_button.clicked.connect(self.toggle_recording)
        self.rate_box = QComboBox()
        self.rate_box.addItems(["20 Hz", "50 Hz", "100 Hz", "200 Hz", "333 Hz"])
        self.rate_box.setCurrentText("100 Hz")
        self.rate_box.setToolTip("笔头目标采集频率；板载磁场和 IMU 独立采集，实际笔头频率见连接状态")
        self.rate_box.activated.connect(self.set_sample_rate)
        top.addWidget(self.rate_box)
        top.addWidget(self.port_box)
        top.addWidget(self.refresh)
        top.addWidget(self.connect_button)
        top.addWidget(self.record_button)
        outer.addLayout(top)
        toolbar, t = card()
        row = QHBoxLayout()
        self.connection = classic_label("○  未连接", "section")
        self.health = classic_label("笔头 —   板载磁传感器 —   IMU —")
        state = QVBoxLayout()
        state.addWidget(self.connection)
        state.addWidget(self.health)
        row.addLayout(state)
        row.addStretch()
        self.calibration_label = classic_label("未归零 · 请先将笔头空载静置")
        self.calibration_label.setWordWrap(True)
        self.calibration_label.setMaximumWidth(370)
        row.addWidget(self.calibration_label)
        self.cal_button = QPushButton("Recalibration · 笔头归零")
        self.cal_button.setObjectName("primary")
        self.cal_button.setEnabled(False)
        self.cal_button.clicked.connect(self.start_calibration)
        row.addWidget(self.cal_button)
        t.addLayout(row)
        field_row = QHBoxLayout()
        self.field_status = classic_label("地磁补偿 · 待连接")
        field_row.addWidget(self.field_status, 1)
        self.field_button = QPushButton("三姿态标定")
        self.field_button.setToolTip("笔头悬空停稳时点击。每次换一个朝向，共取三次，无需对准 USB。")
        self.field_button.setEnabled(False)
        self.field_button.clicked.connect(self.capture_field_pose)
        self.field_cancel = QPushButton("取消标定")
        self.field_cancel.clicked.connect(self.cancel_field)
        self.field_cancel.hide()
        field_row.addWidget(self.field_cancel)
        field_row.addWidget(self.field_button)
        t.addLayout(field_row)
        outer.addWidget(toolbar)

        body = QHBoxLayout()
        body.setSpacing(14)
        left, plots = card()
        plots.addWidget(classic_label("笔头三轴曲线", "section"))
        self.curve_caption = classic_label("原始磁场 B · µT  /  归零后显示 ΔB  /  最近 30 秒")
        plots.addWidget(self.curve_caption)
        self.plots, self.curves, self.values = [], [], []
        for i, axis in enumerate("XYZ"):
            heading = QHBoxLayout()
            name = classic_label(f"{axis} AXIS", "section")
            name.setStyleSheet(f"color:{CLASSIC_AXES[i]}")
            value = classic_label("— µT", "section")
            value.setAlignment(Qt.AlignRight)
            value.setStyleSheet(f"color:{CLASSIC_AXES[i]}; font-size:21px; font-family:Menlo")
            heading.addWidget(name)
            heading.addStretch()
            heading.addWidget(value)
            plots.addLayout(heading)
            plot = pg.PlotWidget(background="#111e30")
            plot.setMinimumHeight(80)
            plot.showGrid(x=True, y=True, alpha=0.17)
            plot.setMenuEnabled(False)
            plot.hideButtons()
            plot.setMouseEnabled(x=False, y=False)
            plot.setXRange(-30, 0, padding=0)
            plot.getAxis("left").setWidth(58)
            plot.getAxis("left").enableAutoSIPrefix(False)
            for axis_name in ("left", "bottom"):
                plot.getAxis(axis_name).setTextPen("#91a5bd")
                plot.getAxis(axis_name).setPen("#31445b")
            plot.setLabel("left", "µT")
            plot.setLabel("bottom", "时间", "s")
            plot.addItem(pg.InfiniteLine(pos=0, angle=0, pen=pg.mkPen("#506179", style=Qt.DashLine)))
            curve = plot.plot(pen=pg.mkPen(CLASSIC_AXES[i], width=2), connect="finite")
            self.plots.append(plot)
            self.curves.append(curve)
            self.values.append(value)
            plots.addWidget(plot, 1)
        plots.addWidget(classic_label("曲线保留真实噪声；归零不会抹去信号变化。"))
        body.addWidget(left, 29)

        direction_card, d = card()
        d.addWidget(classic_label("笔锋形变罗盘", "section"))
        self.heading_label = classic_label("纸面方向 · 等待 IMU")
        d.addWidget(self.heading_label)
        self.dial = DirectionDial()
        d.addWidget(self.dial, 1)
        self.direction_value = classic_label("请先空载归零", "section")
        self.direction_value.setAlignment(Qt.AlignCenter)
        self.direction_value.setToolTip("笔头坐标角 atan2(ΔBy, ΔBx)，+Bx 为 0°，+By 为 90°")
        d.addWidget(self.direction_value)
        tip_home = QPushButton("笔锋回到平放视角")
        tip_home.clicked.connect(lambda: self.dial.reset_view())
        self.heading_button = QPushButton("USB 面朝自己 · 对准 270°")
        self.heading_button.setToolTip("可选的纸面朝向参考；地磁补偿使用两颗霍尔的相对轴向。")
        self.heading_button.setEnabled(False)
        self.heading_button.clicked.connect(self.align_usb_heading)
        d.addWidget(self.heading_button)
        d.addWidget(tip_home)
        scale_row = QHBoxLayout()
        scale_row.addWidget(classic_label("满量程"))
        self.full_scale = QDoubleSpinBox()
        self.full_scale.setRange(10, 50000)
        self.full_scale.setValue(400)
        self.full_scale.setSuffix(" µT")
        self.full_scale.setDecimals(0)
        self.full_scale.setToolTip("这是显示范围，不是当前读数，也不是传感器饱和状态")
        self.auto_scale = QCheckBox("自动扩展")
        self.auto_scale.setChecked(False)
        scale_row.addWidget(self.auto_scale)
        scale_row.addWidget(self.full_scale)
        scale_row.addStretch()
        d.addLayout(scale_row)
        self.deadzone_label = classic_label("噪声参考 —")
        d.addWidget(self.deadzone_label)
        body.addWidget(direction_card, 23)

        board_card, b = card()
        b.addWidget(classic_label("毛笔姿态与笔锋形变", "section"))
        self.paper_status = classic_label("纸面接触 · 等待笔头归零")
        b.addWidget(self.paper_status)
        self.board_view = BrushView()
        b.addWidget(self.board_view, 1)
        self.angle_label = classic_label("Roll —    Pitch —    Yaw —", "section")
        self.angle_label.setAlignment(Qt.AlignCenter)
        b.addWidget(self.angle_label)
        imu_row = QHBoxLayout()
        home_view = QPushButton("回到平放视角")
        home_view.clicked.connect(lambda: self.board_view.reset_view())
        oblique_view = QPushButton("斜视")
        oblique_view.clicked.connect(lambda: self.board_view.reset_view(True))
        self.imu_button = QPushButton("IMU 均值校准")
        self.imu_button.setEnabled(False)
        self.imu_button.clicked.connect(self.start_imu_calibration)
        imu_row.addWidget(classic_label("重力参考姿态"))
        imu_row.addStretch()
        imu_row.addWidget(self.imu_button)
        b.addLayout(imu_row)
        view_row = QHBoxLayout()
        view_row.addWidget(oblique_view)
        view_row.addWidget(home_view)
        b.addLayout(view_row)
        self.imu_status = classic_label("等待 IMU 重力数据")
        self.imu_status.setWordWrap(True)
        b.addWidget(self.imu_status)
        body.addWidget(board_card, 48)
        outer.addLayout(body, 1)
        self.footer = classic_label("等待连接。先接 USB，再保持笔头空载，点击 Recalibration。")
        self.record_status = classic_label("")
        footer_row = QHBoxLayout()
        footer_row.addWidget(self.footer, 1)
        footer_row.addWidget(self.record_status)
        outer.addLayout(footer_row)

    def set_sample_rate(self, index):
        if not self.serial:
            self.footer.setText("请先连接，再选择采集频率")
            return
        if self.calibrator or self.imu_calibrator or self.field_poses is not None:
            self.footer.setText("校准完成后再切换频率")
            return
        try:
            self.serial.write(f"r{[20, 50, 100, 200, 333][index]}\n".encode())
            self.footer.setText("频率请求已发送，等待固件回报")
        except (serial.SerialException, OSError) as exc:
            self.footer.setText(f"频率设置失败：{exc}")

    def refresh_ports(self):
        current = self.port_box.currentText()
        ports = [p.device for p in list_ports.comports()]
        ports.sort(key=lambda p: ("usbmodem" not in p, p))
        self.port_box.clear()
        self.port_box.addItems(ports)
        if current in ports:
            self.port_box.setCurrentText(current)

    def toggle_recording(self):
        if not self.serial:
            return
        stopping = self.recording is not None
        try:
            # Process bytes already queued on the host under the previous mode.
            self.buffer += self.serial.read(self.serial.in_waiting)
            self._consume_serial_buffer(time.monotonic())
        except (serial.SerialException, OSError) as exc:
            self.disconnect()
            self.footer.setText(f"串口断开：{exc}")
            return
        if stopping:
            self._finish_recording("manual")
            return
        if not self.serial:  # The backlog guard may have disconnected the port.
            return
        try:
            self.recording = Recording(self.log_dir)
        except OSError as exc:
            self.record_status.setText(f"无法开始保存：{exc.strerror or exc}")
            return
        self.skip_partial_record = bool(self.buffer)
        self.record_button.setText("停止采集")
        self.record_status.setText("正在保存 · 0 帧")
        self.record_status.setToolTip(str(self.recording.path))
        self.log_event(
            "recording_started",
            source=self.selected_port(),
            rate=self.rate_box.currentText(),
            calibration_id=self.calibration_count if self.baseline else None,
            baseline=self.baseline.as_dict() if self.baseline else None,
            field_profile=self.field_profile.as_dict() if self.field_profile else None,
            imu_calibrated=self.imu_calibrated,
            gyro_bias=self.attitude.bias.tolist(),
            attitude=self.attitude.q.tolist(),
            pose_mode="重力参考姿态",
            heading_reference_deg=self.heading_reference,
            ink_threshold_ut=self.prefs.ink_threshold if hasattr(self, "prefs") else None,
        )

    def _finish_recording(self, reason, error=None):
        recording = self.recording
        if recording is None:
            return
        self.recording = None
        self.skip_partial_record = False
        try:
            if error is None:
                recording.event("recording_stopped", reason=reason, frames=recording.frames)
        except OSError as exc:
            error = exc
        try:
            recording.close()
        except OSError as exc:
            error = exc
        self.record_button.setText("开始采集")
        self.record_status.setText(f"保存中断：{error}" if error else f"已保存 {recording.frames:,} 帧")
        self.record_status.setToolTip(str(recording.path))

    def log_event(self, kind, **data):
        if self.recording is not None:
            try:
                self.recording.event(kind, **data)
            except OSError as exc:
                self._finish_recording("error", exc)

    def _reset_session(self):
        self.board_view.paper.lift()
        self.heading_reference = self.heading_change = None
        self.heading_button.setEnabled(False)
        self.baseline = None
        self.calibrator = None
        self.last = None
        self.attitude = Attitude(SENSOR_TO_BOARD)
        self.buffer = b""
        self.history.clear()
        self.arrivals.clear()
        self.host_arrivals.clear()
        self.imu_calibrator = None
        self.imu_calibrated = False
        self.board_view.matrix = self.attitude.world_matrix
        self.imu_status.setText("等待 IMU 重力数据")
        self.imu_button.setText("IMU 均值校准")
        self.last_arrival = 0
        self.received = self.gaps = self.malformed = 0
        self.latest_delta = None
        self.tip_direction = None
        self.calibration_label.setText("未归零 · 请先将笔头空载静置")
        self.field_poses = self.pose_capture = None
        self.field_cancel.hide()
        self.field_button.setText("三姿态标定")
        self.field_button.setEnabled(False)
        self.field_profile = None
        if self.device_key:
            try:
                profile = load_profile(self.profile_dir, self.device_key)
            except (ValueError, OSError) as exc:
                self.field_status.setText(f"无法读取地磁标定，请重新标定 · {exc}")
            else:
                if profile is not None:
                    self.apply_field_profile(profile)
                else:
                    self.field_status.setText("地磁补偿未标定 · 笔头悬空停稳后可采第一姿态")
        else:
            self.field_status.setText(
                "串口无设备序列号 · 无法绑定地磁标定" if self.serial else "地磁补偿 · 待连接"
            )

    def apply_field_profile(self, profile):
        self.field_profile = profile
        self.baseline = profile.baseline()
        self.history.clear()
        self.board_view.paper.lift()
        self.calibration_label.setText("已使用三姿态空载零点")
        self.calibration_label.setStyleSheet("color:#46dfcb")
        self.calibration_label.setToolTip("此空载零点随安装偏角保存；可按笔头归零来微调本次连接的零点。")
        self.field_status.setText(self.field_summary())

    def field_summary(self):
        if self.field_profile is None:
            return "地磁补偿未标定"
        return (
            f"地磁补偿已启用 · 安装偏角 {self.field_profile.angle:+.1f}°"
            f" · 第三姿态残差 {self.field_profile.validation_error:.1f} µT"
        )

    def cancel_field(self):
        self.field_poses = self.pose_capture = None
        self.field_cancel.hide()
        self.field_button.setText("三姿态标定")
        self.field_status.setText(self.field_summary())
        self.board_view.paper.lift()

    def capture_field_pose(self):
        if (
            self.pose_capture
            or self.calibrator
            or self.imu_calibrator
            or not self.device_key
            or not self.last
            or not (self.last.board_ok and self.last.pen_ok)
            or time.monotonic() - self.last_arrival > 0.4
        ):
            return
        if self.field_poses is None:
            self.field_poses = []
            self.field_cancel.show()
        self.pose_capture = PoseCapture(time.monotonic())
        self.board_view.paper.lift()
        self.field_button.setEnabled(False)
        self.field_status.setText(f"第 {len(self.field_poses) + 1}/3 姿态 · 笔头悬空，保持不动 2 秒")

    def retry_field_pose(self, reason):
        self.pose_capture = None
        number = len(self.field_poses) + 1
        self.field_button.setText(f"重采第 {number} 姿态")
        self.field_status.setText(f"第 {number}/3 姿态 · {reason}")

    def accept_field_pose(self, sample, now):
        try:
            pose = self.pose_capture.feed(sample, now)
            if pose is None:
                return
            self.pose_capture = None
            if len(self.field_poses) == 2:
                profile = FieldProfile.fit(*self.field_poses, pose)
                save_profile(self.profile_dir, self.device_key, profile)
                self.apply_field_profile(profile)
                self.calibration_count += 1
                self.cancel_field()
                self.log_event(
                    "field_calibrated",
                    calibration_id=self.calibration_count,
                    field_profile=profile.as_dict(),
                    baseline=self.baseline.as_dict(),
                )
                return
            if self.field_poses:
                first = self.field_poses[0]
                check_prediction(first, pose, tip_matrix(estimate_angle(first, pose)))
            self.field_poses.append(pose)
            self.field_button.setText(f"采第 {len(self.field_poses) + 1} 姿态")
            instruction = (
                "绕笔轴转约四分之一圈"
                if len(self.field_poses) == 1
                else "再同向转约四分之一圈，并略微倾斜"
            )
            self.field_status.setText(f"已采 {len(self.field_poses)}/3 · {instruction}，悬空停稳后点击")
        except CalibrationError as exc:
            self.retry_field_pose(str(exc))
        except OSError as exc:
            self.retry_field_pose(f"保存失败 · {exc.strerror or exc}")

    def selected_port(self):
        """保留可编辑串口输入，只将纯端口名传给 pyserial 与录制模块。"""
        box = self.port_box
        if box.currentData() and box.currentText() == box.itemText(box.currentIndex()):
            return box.currentData()
        return box.currentText().split("  ·  ", 1)[0].strip()

    def toggle_connection(self):
        if self.serial:
            self.disconnect()
            return
        try:
            port = self.selected_port()
            if not port:
                raise ValueError("请在左侧选择笔杆串口，或插入 USB 后重试")
            s = serial.Serial(port=None, baudrate=115200, timeout=0, write_timeout=0.2)
            s.dtr = False
            s.rts = False
            s.port = port
            s.open()
            self.serial = s
            s.reset_input_buffer()
            s.write(b"\nr100\n")
            self.device_key = device_key(port, list_ports.comports())
            self.rate_box.setCurrentText("100 Hz")
            self._reset_session()
            self.port_box.setEnabled(False)
            self.refresh.setEnabled(False)
            self.record_button.setEnabled(True)
            self.record_status.setText("仅预览")
            self.record_status.setToolTip("")
            self.connect_button.setText("断开")
            self.connection.setText("●  已连接 · 等待数据")
        except (serial.SerialException, OSError, ValueError) as e:
            self.disconnect()
            self.footer.setText(f"连接失败：{e}")

    def disconnect(self):
        if self.serial:
            self.serial.close()
            self.serial = None
        self.log_event("disconnect", received=self.received, gaps=self.gaps)
        self._finish_recording("disconnect")
        self.record_button.setEnabled(False)
        if self.record_status.text() == "仅预览":
            self.record_status.clear()
        self.device_key = None
        self._reset_session()
        self.port_box.setEnabled(True)
        self.refresh.setEnabled(True)
        self.connect_button.setText("连接")
        self.connection.setText("○  未连接")
        self.cal_button.setEnabled(False)
        self.cal_button.setText("Recalibration · 笔头归零")
        self.imu_button.setEnabled(False)
        self.health.setText("笔头 —   板载磁传感器 —   IMU —")

    def cancel_calibration(self, reason):
        if self.calibrator:
            self.calibrator = None
            self.calibration_label.setText(
                reason + (" · 保留旧零点" if self.baseline else " · 尚未归零")
            )
            self.calibration_label.setStyleSheet("color:#ffbe70")
            self.cal_button.setText("Recalibration · 笔头归零")
            self.log_event("calibration_cancelled", reason=reason)
        if self.imu_calibrator:
            self.imu_calibrator = None
            self.imu_status.setText(reason + (" · 保留旧 IMU 校准" if self.imu_calibrated else ""))
            self.imu_button.setText("IMU 均值校准")
            self.log_event("imu_calibration_cancelled", reason=reason)

    def can_zero(self, s, fresh):
        return bool(
            fresh
            and s
            and s.pen_ok
            and (not self.field_profile or s.board_ok)
            and self.calibrator is None
            and self.imu_calibrator is None
            and self.field_poses is None
        )

    def start_calibration(self):
        if not self.can_zero(self.last, time.monotonic() - self.last_arrival < 0.4):
            return
        self.board_view.paper.lift()
        self.tip_direction = None
        self.imu_button.setEnabled(False)
        self.field_button.setEnabled(False)
        self.calibrator = Calibrator(time.monotonic(), mode="pen")
        self.cal_button.setEnabled(False)
        self.calibration_label.setText("笔头归零采集中 · 保持空载约 2 秒…")
        self.calibration_label.setStyleSheet("color:#ffbe70")
        self.log_event("calibration_started")

    def start_imu_calibration(self):
        if (
            self.calibrator
            or self.imu_calibrator
            or self.field_poses is not None
            or not self.last
            or not self.last.imu_ok
            or time.monotonic() - self.last_arrival > 0.4
        ):
            return
        self.cal_button.setEnabled(False)
        self.imu_calibrator = SettledImuCalibrator(time.monotonic())
        self.imu_button.setEnabled(False)
        self.imu_status.setText("请保持笔杆静止约 2 秒")
        self.log_event("imu_calibration_started")

    def align_usb_heading(self):
        if self.heading_change is None or time.monotonic() - self.last_arrival > 0.5:
            return
        self.heading_reference = brush_heading(self.attitude.world_matrix)
        self.heading_change = 0.0
        self.board_view.paper.lift()
        self.log_event("usb_heading_aligned", heading_reference_deg=self.heading_reference)
        # Re-evaluate the direction on the next sensor sample.

    def accept(self, s, now, raw=""):
        if self.last and (s.t <= self.last.t or s.seq <= self.last.seq):
            self.log_event("device_restart")
            self.cancel_calibration("设备重启，请重新归零")
            self._reset_session()
        elif self.last and s.seq != self.last.seq + 1:
            self.board_view.paper.lift()
            self.gaps += max(1, s.seq - self.last.seq - 1)
            self.history.append((s.t - 0.001, np.full(3, np.nan)))
        if self.last and (s.t - self.last.t > 0.15 or now - self.last_arrival > 0.3):
            self.board_view.paper.lift()
        self.last = s
        self.last_arrival = now
        self.arrivals.append(s.t)
        self.host_arrivals.append(now)
        self.received += 1
        if self.recording is not None and raw:
            try:
                self.recording.sample(raw)
            except OSError as exc:
                self._finish_recording("error", exc)
        if self.pose_capture:
            self.accept_field_pose(s, now)
        if self.calibrator:
            try:
                zero_sample = s
                if self.field_profile:
                    if not s.board_ok:
                        raise CalibrationError("板载霍尔数据中断，请重试")
                    board_anchor = self.field_profile.board
                    normalized = s.pen - self.field_profile.matrix @ (s.board - board_anchor)
                    zero_sample = replace(s, pen=normalized, board=board_anchor)
                result = self.calibrator.feed(zero_sample, now)
                self.cal_button.setText(f"采集中 {self.calibrator.progress * 100:.0f}%")
                if result:
                    self.board_view.paper.lift()
                    self.baseline = result
                    self.calibrator = None
                    self.calibration_count += 1
                    self.history.clear()
                    self.calibration_label.setText(
                        f"笔头归零成功 · {result.count} 点 · {datetime.now():%H:%M:%S}"
                    )
                    self.calibration_label.setStyleSheet("color:#46dfcb")
                    self.calibration_label.setToolTip(
                        result.warning or "已使用本次两秒有效数据的均值归零"
                    )
                    if result.warning:
                        self.calibration_label.setText(
                            f"笔头归零成功 · {result.count} 点 · 采样有变化，确认空载"
                        )
                    self.cal_button.setText("Recalibration · 笔头归零")
                    self.log_event(
                        "calibrated",
                        calibration_id=self.calibration_count,
                        pen=result.pen.tolist(),
                        sigma=result.sigma.tolist(),
                        count=result.count,
                        warning=result.warning,
                        board=result.board.tolist() if result.board is not None else None,
                    )
            except CalibrationError as e:
                self.cancel_calibration(str(e))
        if self.imu_calibrator:
            try:
                result = self.imu_calibrator.feed(s, now)
                self.imu_button.setText(f"均值采样 {self.imu_calibrator.progress * 100:.0f}%")
                if self.imu_calibrator.waiting_for_still:
                    self.imu_button.setText("等待静止…")
                    remaining = max(0, 15 - (now - self.imu_calibrator.started))
                    self.imu_status.setText(f"检测到转动 · 请放稳 · 剩余 {remaining:.0f} 秒")
                if result:
                    self.imu_calibrator = None
                    self.board_view.paper.lift()
                    # A gyro calibration resets the IMU's yaw origin. Carry the
                    # paper heading across that change of coordinate frame.
                    old_heading = brush_heading(self.attitude.world_matrix)
                    self.attitude.calibrate(result.gyro, result.accel)
                    new_heading = brush_heading(self.attitude.world_matrix)
                    if (
                        self.heading_reference is not None
                        and old_heading is not None
                        and new_heading is not None
                    ):
                        self.heading_reference += new_heading - old_heading
                    self.imu_calibrated = True
                    self.imu_status.setText(
                        f"IMU 已校准 · {result.count} 点"
                        + (
                            " · 轻微运动，建议放稳复核"
                            if result.warning
                            else f" · {datetime.now():%H:%M:%S}"
                        )
                    )
                    self.imu_status.setToolTip(result.warning)
                    self.imu_button.setText("IMU 均值校准")
                    self.log_event(
                        "imu_calibrated",
                        heading_reference_deg=self.heading_reference,
                        gyro=result.gyro.tolist(),
                        accel=result.accel.tolist(),
                        count=result.count,
                        warning=result.warning,
                    )
            except CalibrationError as e:
                self.cancel_calibration(str(e))
        was_initialized = self.attitude.initialized
        self.attitude.update(s)
        if not was_initialized and self.attitude.initialized:
            self.imu_status.setText("已按重力初始化")
        heading = (
            brush_heading(self.attitude.world_matrix) if self.attitude.initialized and s.imu_ok else None
        )
        if self.heading_reference is None and heading is not None:
            self.heading_reference = heading
        self.heading_change = heading - self.heading_reference if heading is not None else None
        delta = s.pen - self.baseline.pen if self.baseline else s.pen.copy()
        valid = s.pen_ok and (self.field_profile is None or s.board_ok)
        if self.field_profile and valid:
            delta = delta - self.field_profile.matrix @ (s.board - self.baseline.board)
        self.latest_delta = delta if valid else None
        self.tip_direction = None
        if (
            self.baseline
            and valid
            and self.field_poses is None
            and not self.calibrator
            and self.heading_change is not None
        ):
            self.local_bend = delta[:2] * [1.0, -1.0]
            self.tip_direction = direction(
                delta, self.baseline.sigma, invert_y=True, angle=self.heading_change, snap_to_zero=False
            )
            if self.auto_scale.isChecked():
                _, _, magnitude, noise = self.tip_direction
                scale = expanded_scale(self.full_scale.value(), magnitude, noise)
                if scale != self.full_scale.value():
                    self.full_scale.setValue(scale)
        reference = self.baseline.board if self.baseline else None
        if (
            self.tip_direction is not None
            and s.imu_ok
            and self.attitude.initialized
            and (reference is None or s.board_ok)
        ):
            ambient_change = (
                np.linalg.norm(s.board - reference)
                if reference is not None and self.field_profile is None
                else 0.0
            )
            self.board_view.paper.update(
                s.t, delta, self.baseline.sigma,
                PRESSURE_REFERENCE_UT if hasattr(self, "prefs") else self.full_scale.value(),
                ambient_change=ambient_change,
            )
        else:
            self.board_view.paper.lift()
        self.history.append((s.t, delta if valid else np.full(3, np.nan)))
        while self.history and self.history[0][0] < s.t - 30.0:
            self.history.popleft()

    def _consume_serial_buffer(self, now):
        if not self.buffer:
            return
        if len(self.buffer) > 1048576:
            self.cancel_calibration("串口积压超过 1 MB，请重新连接")
            self.disconnect()
            return
        lines = self.buffer.split(b"\n")
        self.buffer = lines.pop()
        if len(self.buffer) > 4096:
            self.buffer = b""
            self.malformed += 1
        for data in lines:
            skip_record = self.skip_partial_record
            self.skip_partial_record = False
            raw = data.decode("ascii", errors="replace").strip()
            s = parse_sample(raw)
            if s:
                self.accept(s, now, "" if skip_record else raw)
            elif raw and raw[0].isdigit() and len(raw.split(",")) != 4:
                self.malformed += 1
            elif raw.startswith("#") and not raw.startswith(("# sensor,", "# imu,")):
                if not skip_record:
                    self.log_event("firmware", text=raw)
                if raw.startswith("# RATE "):
                    self.rate_box.setCurrentText(raw[7:].strip() + " Hz")

    def tick(self):
        now = time.monotonic()
        if now - self.last_tick > 0.3:
            self.cancel_calibration("界面采样中断，请重试")
            self.attitude.last_t = None
        self.last_tick = now
        if self.serial:
            try:
                # macOS CDC can expose only a small chunk per in_waiting read.
                # Drain successive chunks instead of imposing one-chunk/25ms cap.
                started = time.monotonic()
                while self.serial.in_waiting and time.monotonic() - started < 0.008:
                    self.buffer += self.serial.read(min(self.serial.in_waiting, 65536))
                now = time.monotonic()
                self._consume_serial_buffer(now)
            except (serial.SerialException, OSError) as e:
                self.disconnect()
                self.footer.setText(f"串口断开：{e}")
        elif self.replay_frames:
            elapsed = now - self.replay_started
            while self.replay_index < len(self.replay_frames):
                s = self.replay_frames[self.replay_index]
                if s.t - self.replay_frames[0].t > elapsed:
                    break
                self.accept(s, now)
                self.replay_index += 1
        if self.calibrator and (now - self.last_arrival > 0.3 or now - self.calibrator.started > 3):
            self.cancel_calibration("未收到连续新数据，请重试")
        if self.pose_capture and (now - self.last_arrival > 0.3 or now - self.pose_capture.started > 3):
            self.retry_field_pose("未收到连续新数据，请重采")
        if self.imu_calibrator and now - self.last_arrival > 0.3:
            self.cancel_calibration("未收到连续新数据，请重试")
        elif self.imu_calibrator and now - self.imu_calibrator.started > 15:
            self.cancel_calibration("IMU 未校准：15 秒内未获得连续静止数据")

    def present_latest(self):
        # Process every sample in accept(); present only the newest one per frame.
        now = time.monotonic()
        fresh = self.last is not None and now - self.last_arrival < 0.5
        state = (
            self.received,
            self.last_arrival,
            fresh,
            self.full_scale.value(),
            bool(self.calibrator),
            bool(self.imu_calibrator),
            self.field_poses is not None,
            self.pose_capture is not None,
        )
        if state == self._presented_state:
            if self._readout_pending and now >= self._next_readout:
                self.update_readouts(self.last, fresh)
                self._readout_pending = False
                self._next_readout = now + 0.05
            return
        readouts_due = (
            now >= self._next_readout
            or self._presented_state is None
            or state[2:] != self._presented_state[2:]
        )
        self._presented_state = state
        self._readout_pending = not readouts_due
        if readouts_due:
            self._next_readout = now + 0.05
        self.render_data(readouts_due)

    def render_data(self, with_readouts=True):
        s = self.last
        fresh = s is not None and time.monotonic() - self.last_arrival < 0.5
        self.dial.usb_heading = (
            (270.0 + self.heading_change) % 360.0 if fresh and self.heading_change is not None else None
        )
        self.dial.active = bool(fresh and self.tip_direction is not None and not self.calibrator)
        self.dial.vector = -self.tip_direction[0] if self.dial.active else np.zeros(2)
        self.dial.full_scale = self.full_scale.value()
        self.board_view.tip_active = self.dial.active
        self.board_view.vector = self.local_bend if self.dial.active else np.zeros(2)
        self.board_view.paper_vector = self.tip_direction[0] if self.dial.active else np.zeros(2)
        self.board_view.full_scale = self.full_scale.value()
        self.dial.update()
        self.board_view.active = bool(fresh and s.imu_ok and self.attitude.initialized)
        if self.board_view.active:
            self.board_view.matrix = self.attitude.world_matrix
        if not (self.dial.active and self.board_view.active):
            self.board_view.paper.lift()
        self.board_view.update()
        if with_readouts:
            self.update_readouts(s, fresh)

    def update_readouts(self, s, fresh):
        if self.recording is not None:
            self.record_status.setText(f"正在保存 · {self.recording.frames:,} 帧")
        busy = self.calibrator is not None or self.imu_calibrator is not None
        self.cal_button.setEnabled(self.can_zero(s, fresh))
        self.imu_button.setEnabled(bool(fresh and s.imu_ok and not busy and self.field_poses is None))
        self.field_button.setEnabled(
            bool(
                self.device_key
                and fresh
                and s.pen_ok
                and s.board_ok
                and not busy
                and not self.pose_capture
            )
        )
        if s:
            prefix = "●  文件回放" if self.replay_path else "●  USB 实时"
            hz = (
                (len(self.arrivals) - 1) / (self.arrivals[-1] - self.arrivals[0])
                if len(self.arrivals) > 1 and self.arrivals[-1] > self.arrivals[0]
                else 0
            )
            host_hz = (
                (len(self.host_arrivals) - 1) / (self.host_arrivals[-1] - self.host_arrivals[0])
                if len(self.host_arrivals) > 1 and self.host_arrivals[-1] > self.host_arrivals[0]
                else 0
            )
            self.connection.setText(
                f"{prefix} · 采样 {hz:.0f} / 接收 {host_hz:.0f} Hz" if fresh else "○  数据已中断"
            )
            self.health.setText(
                "   ".join(
                    f"{name} {'正常' if fresh and ok else '无数据'}"
                    for name, ok in [("笔头", s.pen_ok), ("板载磁传感器", s.board_ok), ("IMU", s.imu_ok)]
                )
            )
            zero_note = (
                "安装标定已保存 · 手动归零仅本次有效" if self.field_profile else "手动归零仅本次连接有效"
            )
            self.footer.setText(
                f"已接收 {self.received:,} 帧   ·   丢帧 {self.gaps}   ·   无效行 {self.malformed}   ·   固件错误计数 笔头/板载/IMU：{s.errors}   ·   {zero_note}"
            )
        self.curve_caption.setText(
            (
                "地磁补偿后 ΔB"
                if self.field_profile
                else "归零后 ΔB"
                if self.baseline
                else "未归零 · 原始磁场 B"
            )
            + " · µT  /  最近 30 秒"
        )
        if self.history:
            arr = list(self.history)
            t = np.array([x[0] for x in arr], dtype=float)
            y = np.array([x[1] for x in arr])
            t -= t[-1]
            for i, curve in enumerate(self.curves):
                curve.setData(t, y[:, i])
        else:
            for curve in self.curves:
                curve.setData([], [])
        for i, value in enumerate(self.values):
            value.setText(
                f"{self.latest_delta[i]:+.2f} µT" if fresh and self.latest_delta is not None else "— µT"
            )
        self.heading_button.setEnabled(self.dial.usb_heading is not None)
        self.heading_label.setText(
            f"纸面方向 · USB 面 {self.dial.usb_heading:.0f}°"
            if self.dial.usb_heading is not None
            else "纸面方向 · 等待有效 IMU 姿态"
        )
        if fresh and self.baseline and self.latest_delta is not None and not self.calibrator:
            # The number is read against the rotating sensor scale, even if the
            # IMU is momentarily unavailable for drawing in the paper frame.
            _, deg, mag, dead = direction(self.latest_delta, self.baseline.sigma, snap_to_zero=False)
            self.deadzone_label.setText(f"噪声参考 {dead:.1f} µT")
            self.direction_value.setText(
                f"{round(deg, 1) % 360:05.1f}° (Bx, By)  ·  {mag:.1f} µT  ·  {mag / self.dial.full_scale:.0%} 满量程"
                + ("  超量程" if mag > self.full_scale.value() else "")
                if mag > 0
                else "中心 · 0.0 µT"
            )
        else:
            self.direction_value.setText(
                "归零采集中…"
                if self.calibrator
                else "等待纸面朝向"
                if fresh and s.pen_ok and self.baseline
                else "请先空载归零"
                if fresh and s.pen_ok
                else "等待笔头有效数据"
            )
            self.deadzone_label.setText("噪声参考 —")
        if self.board_view.active:
            r, p, y = matrix_angles(self.board_view.matrix)
            self.angle_label.setText(f"Roll {r:+.1f}°    Pitch {p:+.1f}°    Yaw {y:+.1f}°")
        else:
            self.angle_label.setText("Roll —    Pitch —    Yaw —")
        state = (
            (
                f"落笔 · 相对挤压 {self.board_view.paper.pressure:.0%}"
                if self.board_view.paper.down
                else "抬笔"
            )
            if self.dial.active and self.board_view.active
            else "等待有效笔头与姿态"
            if self.baseline
            else "等待笔头归零"
        )
        if fresh and self.baseline and self.baseline.board is not None and not s.board_ok:
            state = "等待板载磁场参考"
            if self.field_profile:
                self.direction_value.setText("等待板载霍尔 · 补偿暂停")
        self.paper_status.setText("纸面接触 · " + state)

    def closeEvent(self, event):
        self.timer.stop()
        self.repaint_timer.stop()
        self.disconnect()
        event.accept()


# %% 10  白点跟踪算法（V3，原始图像坐标）


def marker_limit(width, height):
    # 实物近距离俯拍时，白点直径可能超过旧版固定的 160 像素。
    return max(160, min(480, round(0.30 * min(width, height))))


def lock_region(width, height):
    side = min(max(250, round(1.65 * marker_limit(width, height))), width, height)
    x, y = (width - side) // 2, (height - side) // 2
    return x, y, x + side, y + side


def crop(gray, center, side):
    height, width = gray.shape
    side = min(side, height, width)
    x = max(0, min(width - side, round(float(center[0])) - side // 2))
    y = max(0, min(height - side, round(float(center[1])) - side // 2))
    return gray[y : y + side, x : x + side], np.float32([x, y])


ANGLES = np.linspace(0, 2 * math.pi, 24, endpoint=False)
UNIT_CIRCLE = np.column_stack((np.cos(ANGLES), np.sin(ANGLES)))


@dataclass(frozen=True)
class DotHit:
    center: tuple[float, float]
    corners: tuple[tuple[float, float], ...]
    source: str
    dot_minor_px: float = 0.0
    contrast: float = 0.0


@dataclass(frozen=True)
class DotCandidate:
    center: np.ndarray
    outline: np.ndarray
    minor: float
    major: float
    bright: float
    dark: float
    quality: float


def ellipse_samples(axes, angle):
    radians = math.radians(angle)
    c, s = math.cos(radians), math.sin(radians)
    return (UNIT_CIRCLE * (np.asarray(axes) / 2)) @ np.array([[c, s], [-s, c]])


def sample_tones(gray, center, offsets):
    inside = np.rint(center + 0.50 * offsets).astype(np.int32)
    around = np.rint(center + 1.31 * offsets).astype(np.int32)
    if np.any(around < 0) or np.any(around >= gray.shape[::-1]):
        return None
    white = float(np.median(gray[inside[:, 1], inside[:, 0]]))
    ring = gray[around[:, 1], around[:, 0]]
    dark = float(np.median(ring))
    support = float(np.mean(white - ring >= 29))
    return white, dark, support


def candidates(gray, threshold, major_limits, *, adaptive=False):
    _, bright_mask = cv2.threshold(gray, threshold, 255, cv2.THRESH_BINARY)
    if gray.size > 250_000:
        # 高分辨率下先去孤立噪点，避免空桌面上产生海量细小轮廓。精定位仍取原灰度。
        bright_mask = cv2.medianBlur(bright_mask, 3)
    contours, hierarchy = cv2.findContours(bright_mask, cv2.RETR_TREE, cv2.CHAIN_APPROX_SIMPLE)
    if hierarchy is None:
        return
    min_major, max_major = major_limits
    min_contrast, min_support = (25.0, 0.61) if adaptive else (34.0, 0.70)
    height, width = gray.shape
    for index, contour in enumerate(contours):
        if len(contour) < 5:
            continue
        x, y, w, h = cv2.boundingRect(contour)
        if (
            min(w, h) < 6
            or max(w, h) > max_major * 1.12
            or max(w, h) < min_major * 0.69
            or x < 2
            or y < 2
            or x + w > width - 2
            or y + h > height - 2
        ):
            continue
        area = cv2.contourArea(contour)
        if not 18 <= area <= max_major**2:
            continue
        (cx, cy), axes, angle = cv2.fitEllipse(contour)
        minor, major = sorted(axes)
        if not (min_major <= major <= max_major and minor >= 5.5 and minor / major >= 0.30):
            continue
        fill = area / (math.pi * minor * major / 4)
        if not 0.69 <= fill <= 1.20:
            continue
        ellipse_center = np.array([cx, cy])
        offsets = ellipse_samples(axes, angle)
        tones = sample_tones(gray, ellipse_center, offsets)
        if tones is None:
            continue
        white, dark, support = tones
        if white - dark < min_contrast or support < min_support:
            continue
        moments = cv2.moments(contour)
        center = np.array([moments["m10"], moments["m01"]]) / moments["m00"]
        if np.linalg.norm(center - ellipse_center) > max(1.5, 0.08 * major):
            continue
        parent = hierarchy[0, index, 3]
        # On pale paper the dark plate often appears as the surrounding contour.
        backing = parent >= 0 and 1.55 <= cv2.contourArea(contours[parent]) / area <= 4.6
        quality = support + (white - dark) / 255 + 0.15 * backing - 0.4 * abs(1 - fill)
        yield DotCandidate(center, ellipse_center + offsets, minor, major, white, dark, quality)


def odd_size(value):
    return max(3, round(value) | 1)


def center_surround_peaks(image, diameter, expected, limit):
    core = odd_size(0.29 * diameter)
    neighborhood = odd_size(1.19 * diameter)
    narrow = cv2.boxFilter(image, cv2.CV_32F, (core, core))
    broad = cv2.boxFilter(image, cv2.CV_32F, (neighborhood, neighborhood))
    response = narrow - broad
    allowed = np.zeros(image.shape, np.uint8)
    aim = tuple(np.rint(expected).astype(int))
    cv2.circle(allowed, aim, round(limit), 255, cv2.FILLED)
    for _ in range(3):
        _, value, _, point = cv2.minMaxLoc(response, mask=allowed)
        if value < 9:
            return
        yield np.array(point, dtype=float)
        cv2.circle(allowed, point, max(8, round(0.53 * diameter)), 0, cv2.FILLED)


class DotTracker:
    def __init__(self, width, height, *, enhanced=False):
        self.width = width
        self.height = height
        self.phase = "aim"
        self.enhanced = enhanced
        self.reference_major = None
        self.last = None
        self.last_major = None
        self.last_time = 0.0
        self.velocity = np.zeros(2)
        self.threshold = 127.0
        self.pending_search = None

    def acquire(self, frame, stamp, point=None):
        x0, y0, x1, y1 = lock_region(self.width, self.height)
        # 保留原始的居中学习，也允许直接点击图中任意白点。
        center = np.array([(x0 + x1) / 2, (y0 + y1) / 2] if point is None else point, dtype=float)
        if point is not None:
            side = x1 - x0
            x0 = int(np.clip(round(center[0]) - side // 2, 0, self.width - side))
            y0 = int(np.clip(round(center[1]) - side // 2, 0, self.height - side))
            x1, y1 = x0 + side, y0 + side
        image = cv2.cvtColor(frame[y0:y1, x0:x1], cv2.COLOR_BGR2GRAY)
        origin = np.array([x0, y0])
        level, _ = cv2.threshold(image, 0, 255, cv2.THRESH_BINARY | cv2.THRESH_OTSU)
        for threshold in (level, level + 28, level - 21):
            match = self.find(
                image, origin, threshold, expected=center, max_distance=92.0 if point is None else 42.0
            )
            if match is not None:
                self.reference_major = match.major
                self.threshold = (match.bright + match.dark) / 2
                return self.accept(match, stamp, "dot-learn")
        self.phase = "try_again"
        return None

    def find(self, image, origin, level, expected=None, max_distance=None, *, adaptive=False):
        limits = (
            (8.0, marker_limit(self.width, self.height))
            if self.reference_major is None
            else (
                max(7.0, self.reference_major * 0.49),
                min(max(220.0, marker_limit(self.width, self.height)), self.reference_major * 1.89),
            )
        )
        ranked = []
        lower = 16 if adaptive else 35
        for candidate in candidates(image, np.clip(level, lower, 221), limits, adaptive=adaptive):
            center = candidate.center + origin
            score = candidate.quality
            if self.reference_major is not None:
                score -= 0.44 * abs(math.log(candidate.major / self.reference_major))
            if expected is not None:
                distance = float(np.linalg.norm(center - expected))
                if distance > max_distance:
                    continue
                score -= 1.16 * distance / max_distance
            if not self.candidate_allowed(image, origin, candidate, expected):
                continue
            ranked.append((score, candidate))
        ranked.sort(key=lambda item: item[0], reverse=True)
        if not ranked:
            return None
        if len(ranked) > 1 and ranked[0][0] - ranked[1][0] < 0.06:
            return None
        best = ranked[0][1]
        return DotCandidate(
            best.center + origin,
            best.outline + origin,
            best.minor,
            best.major,
            best.bright,
            best.dark,
            best.quality,
        )

    def candidate_allowed(self, image, origin, candidate, expected):
        return True

    def adaptive_match(self, image, origin, expected, distance):
        diameter = self.last_major
        for peak in center_surround_peaks(image, diameter, expected - origin, distance):
            patch, offset = crop(image, peak, round(diameter * 2 + 10))
            center = peak - offset
            core = cv2.getRectSubPix(patch, (odd_size(0.25 * diameter),) * 2, tuple(center))
            bright = float(np.median(core))
            dark = float(np.percentile(patch, 24))
            span = bright - dark
            if span < 23:
                continue
            max_offset = max(6.0, 0.44 * diameter)
            full_origin = origin + offset
            search_center = peak + origin
            low = self.find(
                patch, full_origin, dark + 0.38 * span, search_center, max_offset, adaptive=True
            )
            high = self.find(
                patch, full_origin, dark + 0.54 * span, search_center, max_offset, adaptive=True
            )
            if low is None or high is None:
                continue
            agreement = np.linalg.norm(low.center - high.center) <= max(2.3, 0.10 * diameter)
            plausible_size = 0.70 <= low.major / high.major <= 1.36
            if agreement and plausible_size and np.linalg.norm(high.center - expected) <= distance:
                return high
        return None

    def confirm_search(self, match, stamp):
        elapsed = stamp - self.last_time
        expected = self.last + np.clip(self.velocity * min(elapsed, 0.14), -195, 195)
        jump = np.linalg.norm(match.center - expected)
        radius = max(120.0, 2.6 * self.reference_major)
        if elapsed > 0.16 or jump <= radius:
            return True
        pending = self.pending_search
        self.pending_search = (stamp, match)
        if pending is None:
            return False
        gap = stamp - pending[0]
        prior = pending[1]
        return (
            0 < gap <= 0.12
            and np.linalg.norm(match.center - prior.center) <= radius
            and 0.64 <= match.major / prior.major <= 1.58
        )

    def recover_local(self, image, origin, expected, distance, stamp):
        match = self.adaptive_match(image, origin, expected, distance)
        return self.accept(match, stamp, "dot-adaptive") if match is not None else None

    def locate(self, frame, stamp, *, global_search=True):
        if self.reference_major is None:
            return None
        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
        elapsed = stamp - self.last_time
        if elapsed <= 0.23:
            expected = self.last + np.clip(self.velocity * min(elapsed, 0.10), -88, 88)
            distance = max(89.0, 2.1 * self.reference_major)
            image, origin = crop(gray, expected, round(2 * distance + 64))
            for level in (self.threshold, self.threshold + 24, self.threshold - 24):
                match = self.find(image, origin, level, expected, distance)
                if match is not None:
                    return self.accept(match, stamp, "dot-local")
            if self.enhanced:
                recovered = self.recover_local(image, origin, expected, distance, stamp)
                if recovered is not None:
                    return recovered
        if not global_search:
            self.phase = "searching"
            return None
        for level in (self.threshold, self.threshold + 27, self.threshold - 27):
            match = self.find(gray, np.zeros(2), level)
            if match is not None:
                if self.enhanced and not self.confirm_search(match, stamp):
                    self.phase = "searching"
                    return None
                return self.accept(match, stamp, "dot-search")
        self.pending_search = None
        self.phase = "searching"
        return None

    def accept(self, match, stamp, source):
        elapsed = stamp - self.last_time
        if (
            self.phase == "locked"
            and 0 < elapsed <= 0.12
            and source in ("dot-local", "dot-adaptive", "dot-template")
        ):
            self.velocity = (match.center - self.last) / elapsed
        else:
            self.velocity.fill(0)
        self.phase = "locked"
        self.pending_search = None
        self.last = match.center
        self.last_major = match.major
        self.last_time = stamp
        midpoint = (match.bright + match.dark) / 2
        self.threshold = 0.90 * self.threshold + 0.10 * midpoint
        center = tuple(map(float, match.center))
        outline = tuple(tuple(map(float, p)) for p in match.outline)
        return DotHit(
            center, outline, source=source, dot_minor_px=match.minor, contrast=match.bright - match.dark
        )


TEMPLATE_MAX_AGE = 0.145


def ellipse_template(axes, angle):
    # The backing extends at least 10/7 times the white disk radius on both axes.
    # Mask everything beyond the backing so the desk texture cannot anchor a match.
    a, b = np.asarray(axes) / 2
    radians = math.radians(angle)
    cosine, sine = math.cos(radians), math.sin(radians)
    rx = math.ceil(1.36 * math.hypot(a * cosine, b * sine)) + 1
    ry = math.ceil(1.36 * math.hypot(a * sine, b * cosine)) + 1
    yy, xx = np.mgrid[-ry : ry + 1, -rx : rx + 1]
    u = (xx * cosine + yy * sine) / a
    v = (-xx * sine + yy * cosine) / b
    radius = np.hypot(u, v)
    mask = (radius <= 1.36).astype(np.uint8)
    white = 230 * (1 - np.clip((radius - 0.83) / 0.28, 0, 1)) + 13
    return white.astype(np.uint8), mask, np.array([rx, ry])


def footprint_score(gray, outline):
    center, axes, angle = cv2.fitEllipse(outline.astype(np.float32))
    template, mask, _ = ellipse_template(axes, angle)
    observed = cv2.getRectSubPix(gray, template.shape[::-1], center)
    return float(cv2.matchTemplate(observed, template, cv2.TM_CCOEFF_NORMED, mask=mask)[0, 0])


def peak_center(response, point):
    x, y = point
    center = np.array([x, y], dtype=float)
    height, width = response.shape
    if not (0 < x < width - 1 and 0 < y < height - 1):
        return center
    pairs = ((response[y, x - 1], response[y, x + 1]), (response[y - 1, x], response[y + 1, x]))
    for axis, (before, after) in enumerate(pairs):
        slope = float(before) + float(after) - 2 * response[y, x]
        if slope < -1.0e-4 and min(before, after) > -1:
            center[axis] += np.clip(0.5 * (before - after) / slope, -0.5, 0.5)
    return center


def radial_contrast(gray, center, offsets):
    inside = np.rint(center + 0.62 * offsets).astype(np.int32)
    outside = np.rint(center + 1.30 * offsets).astype(np.int32)
    if np.any(outside < 0) or np.any(outside >= gray.shape[::-1]):
        return None
    light = gray[inside[:, 1], inside[:, 0]].astype(float)
    dark = gray[outside[:, 1], outside[:, 0]].astype(float)
    supported = light - dark >= 27
    half = len(supported) // 2
    if supported.sum() < 15 or (supported[:half] & supported[half:]).sum() < 5:
        return None
    white, black = float(np.median(light)), float(np.median(dark))
    return (white, black) if white - black >= 29 else None


class DotTrackerV3(DotTracker):
    def __init__(self, width, height):
        super().__init__(width, height, enhanced=True)
        self.anchor_outline = None
        self.anchor_time = None
        self.seed_image = None
        self.seed_center = None
        self.seed_contrast = None
        self.last_minor = None
        self.search_min_score = 0.87

    def acquire(self, frame, stamp, point=None):
        hit = super().acquire(frame, stamp, point)
        if hit:
            self.remember(frame, hit)
        return hit

    def remember(self, frame, hit):
        self.seed_image = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
        self.seed_center = np.asarray(hit.center)
        self.seed_contrast = hit.contrast
        self.search_min_score = 0.87
        seed_score = footprint_score(self.seed_image, self.anchor_outline)
        if math.isfinite(seed_score):
            self.search_min_score = float(np.clip(seed_score - 0.083, 0.855, 0.91))

    def candidate_allowed(self, image, origin, candidate, expected):
        if expected is not None:
            # 遮挡后，邻近的小反光点可能先于真正白点进入局部搜索框。
            # 只有短轴骤减、对比度弱且远离预测位置同时出现时，才放弃该候选。
            if self.last_minor and self.seed_contrast and candidate.minor < 0.63 * self.last_minor:
                weak = candidate.bright - candidate.dark < 0.80 * self.seed_contrast
                far = np.linalg.norm(candidate.center + origin - expected) > max(12, self.last_minor)
                if weak and far:
                    return False
            return True
        if self.seed_image is None:
            return True
        # Far-away search needs stronger evidence than the region we are already tracking.
        if candidate.bright - candidate.dark < max(42.0, 0.52 * self.seed_contrast):
            return False
        score = footprint_score(image, candidate.outline)
        if not math.isfinite(score) or score < self.search_min_score:
            return False
        center = candidate.center + origin
        if np.linalg.norm(center - self.seed_center) < 1.4 * self.reference_major:
            return True
        offsets = candidate.outline - candidate.center
        old_tones = radial_contrast(self.seed_image, center, offsets)
        if old_tones is None:
            return True
        width = max(9, round(1.12 * candidate.major)) | 1
        image_patch = cv2.getRectSubPix(image, (width, width), tuple(candidate.center))
        old_patch = cv2.getRectSubPix(self.seed_image, (width + 6, width + 6), tuple(center))
        similarity = cv2.matchTemplate(old_patch, image_patch, cv2.TM_CCOEFF_NORMED)
        return float(similarity.max()) < 0.84

    def accept(self, match, stamp, source):
        self.last_minor = match.minor
        old_threshold = self.threshold
        hit = super().accept(match, stamp, source)
        if source == "dot-template":
            self.threshold = old_threshold
        elif self.seed_contrast is None or match.bright - match.dark >= max(
            38.0, 0.36 * self.seed_contrast
        ):
            self.anchor_outline = match.outline.astype(np.float32)
            self.anchor_time = stamp
        return hit

    def recover_local(self, image, origin, expected, distance, stamp):
        recovered = super().recover_local(image, origin, expected, distance, stamp)
        if recovered is not None:
            return recovered
        if self.anchor_time is None or stamp - self.anchor_time > TEMPLATE_MAX_AGE:
            return None
        _, axes, angle = cv2.fitEllipse(self.anchor_outline)
        if not all(map(math.isfinite, axes)) or min(axes) < 6:
            return None
        radius = min(distance, max(43.0, min(92.0, 24.0 + 0.80 * max(axes))))
        view, offset = crop(image, expected - origin, round(2 * radius + 1.6 * max(axes) + 8))
        view_origin = origin + offset
        guess = expected - view_origin
        angles = ellipse_samples(axes, angle)
        matches = []
        for scale in (1.0, 0.88, 1.12):
            template, mask, center_offset = ellipse_template(np.asarray(axes) * scale, angle)
            if np.any(np.array(template.shape) > view.shape):
                continue
            response = cv2.matchTemplate(view, template, cv2.TM_CCOEFF_NORMED, mask=mask)
            response[(~np.isfinite(response)) | (response > 1.001)] = -1
            allowed = np.zeros(response.shape, np.uint8)
            point = tuple(np.rint(guess - center_offset).astype(int))
            cv2.circle(allowed, point, round(radius), 255, cv2.FILLED)
            for _ in range(3):
                _, score, _, peak = cv2.minMaxLoc(response, mask=allowed)
                if score < 0.73:
                    break
                cv2.circle(allowed, peak, max(5, round(0.49 * min(axes))), 0, cv2.FILLED)
                center = peak_center(response, peak) + center_offset
                fit = radial_contrast(view, center, angles * scale)
                if fit is None:
                    continue
                white, dark = fit
                quality = score - 0.13 * np.linalg.norm(center - guess) / radius - 0.15 * abs(scale - 1)
                candidate = DotCandidate(
                    center + view_origin,
                    center + view_origin + angles * scale,
                    min(axes) * scale,
                    max(axes) * scale,
                    white,
                    dark,
                    quality,
                )
                matches.append(candidate)
        if not matches:
            return None
        matches.sort(key=lambda match: match.quality, reverse=True)
        best = matches[0]
        if any(
            best.quality - alternative.quality < 0.048
            and np.linalg.norm(best.center - alternative.center) > max(7.0, 0.43 * best.minor)
            for alternative in matches[1:]
        ):
            return None
        return self.accept(best, stamp, "dot-template")


# %% 10.1  自动寻找黑底白圆，保留原图像素。只在初次捕获或丢失后做全局识别。


def find_white_marker(frame, bounds, previous=None):
    """返回最清晰的白圆与搜索状态。相近的两个独立候选留给用户选择。"""
    left, top, right, bottom = bounds
    height, width = frame.shape[:2]
    # 框边保留一圈上下文用于验证黑底，只有圆心在选区内才可锁定。
    limit = marker_limit(width, height)
    margin = round(0.72 * limit)
    x0, y0 = max(0, left - margin), max(0, top - margin)
    area = frame[y0 : min(height, bottom + margin), x0 : min(width, right + margin)]
    gray = cv2.cvtColor(area, cv2.COLOR_BGR2GRAY)
    origin = np.array((x0, y0))
    options = []
    # 同时适应偏暗的黑底白圆和曝光较高的白点。多阈值所得同一目标只算一次。
    for level in (152, 88, 193):
        for c in candidates(gray, level, (8.0, limit)):
            x, y = c.center + origin
            if not (left <= x < right and top <= y < bottom):
                continue
            # 初始学习要能看清白圆周围的底板。靠近传感器边缘的小亮斑常只有半圈暗边。
            if min(x, y, width - 1 - x, height - 1 - y) < 0.78 * c.major:
                continue
            contrast = c.bright - c.dark
            if (
                c.minor < 6.5
                or c.minor / c.major < 0.37
                or c.bright < 96
                or contrast < WHITE_DOT_CONTRAST
            ):
                continue
            # 只比较圆心附近的颜色，避开黑底与边缘的混色。
            u, v = map(round, c.center)
            d = max(1, round(0.17 * c.minor))
            color = area[v - d : v + d + 1, u - d : u + d + 1].mean(axis=(0, 1))
            if np.ptp(color) > max(54.0, 0.28 * c.bright):
                continue
            fit = footprint_score(gray, c.outline)
            # 浅色桌面上的反光也可能近圆。暗边不明显时要求更完整的白圆轮廓。
            strong_backing = c.dark < 60 and contrast >= 90 and c.minor >= 0.50 * c.major
            if not math.isfinite(fit) or fit < (0.82 if strong_backing else 0.90):
                continue
            if fit < 0.94 and contrast < max(90.0, 0.40 * c.bright):
                continue
            # 找回目标时继续用原始学习帧排除已经存在的固定亮斑。
            if previous is not None and not previous.candidate_allowed(gray, origin, c, None):
                continue
            score = c.quality + 1.35 * fit + 0.10 * min(1, c.minor / 18.0) - 0.16 * np.ptp(color) / 255
            options.append((score, c))
        # 单一、高对比度圆形候选已经具备完整暗边和轮廓时，不再重复扫描两个阈值。
        if len(options) == 1:
            _, candidate = options[0]
            if (
                candidate.bright >= 175
                and candidate.dark < 85
                and candidate.bright - candidate.dark >= 100
                and candidate.minor >= 0.50 * candidate.major
                and footprint_score(gray, candidate.outline) >= 0.90
            ):
                break
    if not options:
        return None, "auto"
    options.sort(key=lambda p: p[0], reverse=True)
    score, best = options[0]
    for quality, other in options[1:]:
        if score - quality > 0.10:
            break
        if np.linalg.norm(other.center - best.center) > max(4.0, best.minor * 0.45):
            return None, "ambiguous"
    return replace(best, center=best.center + origin, outline=best.outline + origin), "auto"


class WhiteDotTracker(DotTrackerV3):
    """在后台自动获取初始位置。锁定后沿用 V3 的局部搜索、遮挡恢复和速度估计。"""

    def __init__(self, width, height):
        super().__init__(width, height)
        self.bounds = (0, 0, width, height)
        self.phase = "auto"

    def inside(self, point):
        l, t, r, b = self.bounds
        return l <= point[0] < r and t <= point[1] < b

    def candidate_allowed(self, image, origin, candidate, expected):
        if not self.inside(candidate.center + origin):
            return False
        return super().candidate_allowed(image, origin, candidate, expected)

    def scan(self, frame, stamp):
        # 当前工作区白点单一。每张新图都可参与搜索，单帧验证通过即可锁定。
        # 丢点后不使用旧学习图来否决新位置，也不会延用上一帧坐标。
        match, phase = find_white_marker(frame, self.bounds)
        self.phase = phase
        if match is None:
            return None
        self.reference_major = match.major
        self.threshold = (match.dark + match.bright) * 0.5
        self.seed_contrast = None
        hit = self.accept(match, stamp, "dot-auto")
        self.remember(frame, hit)
        return hit

    def follow(self, frame, stamp):
        if self.phase in ("manual", "try_again"):
            return None
        if self.reference_major is not None and self.phase == "locked":
            # 优先局部跟踪。局部失败后在同一帧内重新搜索裁剪区，避免全图重复找点。
            hit = self.locate(frame, stamp, global_search=False)
            if hit is not None and self.inside(hit.center):
                return hit
        return self.scan(frame, stamp)


class LegacyMarkerSession:
    """原模拟显示的白圆跟踪。"""

    def __init__(self):
        self.tracker = None

    def process(self, frame, bounds=None, command=None):
        seed, point, manual = command or (None, None, False)
        w, h = frame.image.shape[1::-1]
        region = crop_pixels(bounds, w, h)
        t = self.tracker
        if t is None or command is not None or (t.width, t.height) != (w, h):
            t = self.tracker = WhiteDotTracker(w, h)
        if t.bounds != region:
            t.bounds = region
            if t.last is not None and not t.inside(t.last):
                t.reference_major = None
        if manual:
            t.phase = "manual"
        if seed is not None and seed.image.shape == frame.image.shape:
            hit = t.acquire(seed.image, seed.received, point)
            if frame.number <= seed.number:
                return replace(seed, phase=t.phase, hit=hit)
        hit = t.follow(frame.image, frame.received)
        return replace(frame, phase=t.phase, hit=hit)


# %% 10.2  独立白点测试中验证过的自适应质心检测
DEFAULT_ROI = (0.0, 0.0, 1.0, 1.0)
WHITE_TRACKING_DEFAULTS = dict(
    threshold=165,
    contrast=40,
    min_diameter=4,
    max_diameter=140,
    digital_gain=1.0,
    fallback=True,
    background=True,
)


def white_settings(raw=None):
    """验证保存的白点参数，保留用户在独立测试中使用的单位。"""
    raw = raw if isinstance(raw, dict) else {}
    result = dict(WHITE_TRACKING_DEFAULTS)
    for key, lo, hi in (
        ("threshold", 0, 255),
        ("contrast", 0, 255),
        ("min_diameter", 3, 500),
        ("max_diameter", 4, 700),
        ("digital_gain", 0.5, 3.0),
    ):
        val = raw.get(key)
        if type(val) in (int, float) and math.isfinite(val) and lo <= val <= hi:
            result[key] = float(val) if key == "digital_gain" else int(val)
    for key in ("fallback", "background"):
        if type(raw.get(key)) is bool:
            result[key] = raw[key]
    result["max_diameter"] = max(result["min_diameter"], result["max_diameter"])
    return result


CIRCLE = np.column_stack(
    (
        np.cos(np.linspace(0, 2 * np.pi, 24, endpoint=False)),
        np.sin(np.linspace(0, 2 * np.pi, 24, endpoint=False)),
    )
)


def roi_pixels(roi, width, height):
    # 检测与预览及纸面标定共用同一份原图裁剪边界。
    return crop_pixels(valid_crop(roi), width, height)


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


class MarkerSession:
    """每路真实相机/录像独享自适应质心测量和全图静态背景。"""

    def __init__(self):
        self.tracker = CentroidDetector()
        self.manual = False
        self.locked = False

    @property
    def background_ready(self):
        return self.tracker.background is not None

    def background(self, action, frame=None):
        if action == "record" and frame is not None:
            self.tracker.remember_background(frame.image)
        else:
            self.tracker.clear_background()
        self.locked = False

    @staticmethod
    def hit(result, source):
        d = result.dot
        if d is None:
            return None
        # 圆环用于显示定位和对比度，坐标始终为完整原图质心。
        contour = tuple(tuple(map(float, p)) for p in CIRCLE * (d.diameter / 2) + [d.x, d.y])
        return DotHit((d.x, d.y), contour, source, d.diameter, d.contrast)

    def process(self, frame, bounds=None, command=None, settings=None):
        options = {**white_settings(settings), "roi": bounds or DEFAULT_ROI, "mask": False}
        if (
            self.tracker.background is not None
            and self.tracker.background.shape != frame.image.shape[:2]
        ):
            self.tracker.clear_background()
            self.locked = False
        learned = False
        if command is not None:
            seed, point, manual = command
            self.tracker.reset_tracking()
            self.locked = False
            self.manual = manual
            if seed is not None and point is not None and seed.image.shape == frame.image.shape:
                w, h = seed.image.shape[1::-1]
                x, y = point
                l, t, r, b = options["roi"]
                span = max(36.0, min(95.0, options["max_diameter"] * 0.65))
                local = (
                    max(l, (x - span) / w),
                    max(t, (y - span) / h),
                    min(r, (x + span) / w),
                    min(b, (y + span) / h),
                )
                chosen = None
                if local[2] - local[0] >= 0.015 and local[3] - local[1] >= 0.015:
                    result = self.tracker.detect(seed.image, {**options, "roi": local}, seed.received)
                    if result.dot and math.hypot(result.dot.x - x, result.dot.y - y) <= span:
                        chosen = self.hit(result, "dot-learn")
                        # 手动点选只用于建立初始参考，下一帧恢复整块工作区。
                        self.tracker.geometry = (
                            w,
                            h,
                            roi_pixels(options["roi"], w, h),
                            float(options["min_diameter"]),
                            float(options["max_diameter"]),
                            float(options["digital_gain"]),
                            options["fallback"],
                            options["background"],
                        )
                if chosen is None:
                    self.manual = True
                    return replace(frame, phase="try_again", hit=None)
                self.locked = True
                self.manual = False
                learned = True
                if frame.number <= seed.number:
                    return replace(
                        seed,
                        phase="locked",
                        hit=chosen,
                        detection_ms=result.work_ms,
                        used_threshold=result.threshold,
                        detection_method="手动重选",
                    )
        if self.manual:
            return replace(frame, phase="manual", hit=None)
        result = self.tracker.detect(frame.image, options, frame.received)
        previous = self.locked
        self.locked = result.dot is not None
        source = (
            "dot-local"
            if result.method == "局部自适应" and previous
            else ("dot-search" if previous else "dot-auto")
        )
        if learned:
            source = "dot-learn"
        phase = "locked" if self.locked else ("ambiguous" if result.state == "候选冲突" else "searching")
        return replace(
            frame,
            phase=phase,
            hit=self.hit(result, source),
            detection_ms=result.work_ms,
            used_threshold=result.threshold,
            detection_method=result.method,
        )


# %% 10A  Windows 摄像头与笔杆识别（只列设备，扫描时不取流、不读写串口）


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


# %% 10B  设备首选项与异步枚举


@dataclass(frozen=True)
class CaptureMode:
    size: tuple = CAMERA_SIZE  # (0,0) 交给设备
    fps: int = CAMERA_FPS  # 0 交给设备


CAMERA_SIZES = tuple(
    dict.fromkeys(
        (
            (0, 0),
            (640, 480),
            (1280, 720),
            (1920, 1080),
            (2048, 1536),
            (2560, 1440),
            (2592, 1944),
            (3840, 2160),
            CAMERA_SIZE,
        )
    )
)
CAMERA_RATES = tuple(dict.fromkeys((0, 15, 24, 30, 60, CAMERA_FPS)))


class DevicePreferences:
    """把偏好留在脚本旁的 configs 下。只存设备标识的摘要，不写原始序列号。"""

    def __init__(self, path):
        self.path = path
        self.warning = ""
        try:
            raw = json.loads(path.read_text(encoding="utf-8"))
        except (OSError, ValueError):
            raw = {}
        raw = raw if isinstance(raw, dict) else {}
        self.camera_key = str(raw.get("camera", ""))
        self.usb_key = str(raw.get("usb", ""))
        threshold = raw.get("ink_threshold_ut", INK_THRESHOLD_UT)
        self.ink_threshold = (
            float(threshold) if type(threshold) in (int, float) and 1 <= threshold <= 50000
            else INK_THRESHOLD_UT
        )
        self.crops = {}
        if isinstance(raw.get("crops"), dict):
            self.crops = {k: valid_crop(v) for k, v in raw["crops"].items() if valid_crop(v)}
        # 可选的本机驱动能力表，以设备摘要为键。相同名称的其他镜头互不影响。
        self.camera_modes = {}
        if isinstance(raw.get("camera_modes"), dict):
            for key, rows in raw["camera_modes"].items():
                if not isinstance(rows, list):
                    continue
                modes = [
                    tuple(r)
                    for r in rows
                    if isinstance(r, list)
                    and len(r) == 3
                    and all(type(n) is int and 0 < n <= 32768 for n in r)
                    and r[2] <= 1000
                ]
                if modes:
                    self.camera_modes[key] = modes
        vision_raw = raw.get("white_tracking")
        if not isinstance(vision_raw, dict):
            try:
                independent = json.loads(path.with_name("白点识别测试设置.json").read_text(encoding="utf-8"))
            except (OSError, ValueError):
                independent = {}
            if isinstance(independent, dict):
                vision_raw = independent
                if (self.camera_key and independent.get("camera_key") == self.camera_key
                        and independent.get("size") == raw.get("size")):
                    migrated = valid_crop(independent.get("roi"))
                    if migrated:
                        self.crops[self.camera_key] = migrated
                    elif independent.get("roi") == [0.0, 0.0, 1.0, 1.0]:
                        self.crops.pop(self.camera_key, None)
        self.white_tracking = white_settings(vision_raw)
        sizes = set(CAMERA_SIZES)
        rates = set(CAMERA_RATES)
        for modes in self.camera_modes.values():
            sizes.update((w, h) for w, h, _ in modes)
            rates.update(hz for _, _, hz in modes)
        size = next((s for s in sizes if list(s) == raw.get("size")), CAMERA_SIZE)
        rate = next((r for r in rates if r == raw.get("fps")), CAMERA_FPS)
        self.mode = CaptureMode(size, rate)
        self.rotation = next((r for r in (0, 90, 180, 270) if r == raw.get("rotation")), 0)
        self.mirror = raw.get("mirror") is True
        dims = raw.get("tip_mm")
        # 笔尖定位按（毛笔长度，相机高度）读取，优先使用界面手动保存的尺寸。
        self.tip_size = (DEFAULT_BRUSH_LENGTH_MM, DEFAULT_CAMERA_HEIGHT_MM)
        if (
            isinstance(dims, list)
            and len(dims) == 2
            and all(type(v) in (int, float) for v in dims)
            and 0 < dims[0] < dims[1] <= 10000
        ):
            self.tip_size = tuple(dims)

    def sizes_for(self, key):
        modes = self.camera_modes.get(key, ())
        if not modes:
            return CAMERA_SIZES
        return ((0, 0), *sorted({(w, h) for w, h, _ in modes}, key=lambda s: s[0] * s[1]))

    def rates_for(self, key, size):
        modes = self.camera_modes.get(key, ())
        if not modes:
            return CAMERA_RATES
        if size == (0, 0):
            return (0,)
        return (0, *sorted({r for w, h, r in modes if (w, h) == size}))

    def compatible(self, key, mode):
        """只约束已有驱动实查记录的相机。未匹配的设备仍能使用通用请求档位。"""
        sizes = self.sizes_for(key)
        if key not in self.camera_modes:
            return CaptureMode(
                mode.size if mode.size in sizes else CAMERA_SIZE,
                mode.fps if mode.fps in CAMERA_RATES else CAMERA_FPS,
            )
        size = mode.size if mode.size in sizes else sizes[-1]
        rates = self.rates_for(key, size)
        return CaptureMode(size, mode.fps if mode.fps in rates else rates[-1])

    def save(self):
        fields = dict(
            camera=self.camera_key,
            usb=self.usb_key,
            size=self.mode.size,
            fps=self.mode.fps,
            rotation=self.rotation,
            mirror=self.mirror,
            crops=self.crops,
            tip_mm=self.tip_size,
            camera_modes=self.camera_modes,
            ink_threshold_ut=self.ink_threshold,
            white_tracking=self.white_tracking,
        )
        try:
            self.path.parent.mkdir(exist_ok=True, parents=True)
            with NamedTemporaryFile(mode="w", encoding="utf-8", dir=self.path.parent, delete=False) as f:
                json.dump(fields, f, ensure_ascii=False, indent=2)
            os.replace(f.name, self.path)
            self.warning = ""
        except OSError:
            self.warning = "设备偏好无法写入，本次设置仍然有效"


class DeviceScan:
    """工作线程不访问 Qt。扫描完成后由界面定时器收取结果。"""

    def __init__(self, fetch):
        self.fetch = fetch
        self.thread = None
        self.result = None
        self.error = ""
        self.next_due = 0.0

    def start(self, interval):
        if self.thread is not None:
            return
        self.next_due = time.monotonic() + interval
        self.thread = Thread(target=self._work, name="PenScope.device_scan", daemon=True)
        self.thread.start()

    def _work(self):
        try:
            self.result = list(self.fetch())
            self.error = ""
        except Exception as exc:
            self.result = []
            self.error = str(exc)

    def take(self):
        if self.thread is None or self.thread.is_alive():
            return None
        self.thread = None
        return self.result


def usb_token(device_id):
    return sha256(device_id.encode("utf-8")).hexdigest() if device_id else ""


# %% 10C  按笔杆保存陀螺仪零偏，绝不从上次连接恢复空间姿态
GYRO_FORMAT = "penscope/raw-gyro-dps/v1"


def steady_gyro_bias(samples):
    """只保存连续、静止、未重复的 IMU 数据。无法确认时保留已有校准。"""
    unique = []
    for s in samples:
        t = s.t if s.imu_t is None else s.imu_t
        if not s.imu_ok or not math.isfinite(t) or abs(s.t - t) > 0.15:
            return None
        if unique:
            dt = t - unique[-1][0]
            if dt < 0 or dt > 0.15:
                return None
            if dt == 0:
                continue
        unique.append((t, s))
    if len(unique) < 35 or unique[-1][0] - unique[0][0] < 1.8:
        return None
    a = np.array([s.accel for _, s in unique])
    g = np.array([s.gyro for _, s in unique])
    if not np.isfinite(a).all() or not np.isfinite(g).all():
        return None
    mean = g.mean(0)
    if (
        not 0.85 < np.linalg.norm(a.mean(0)) < 1.15
        or a.std(0).max() > 0.025
        or g.std(0).max() > 0.8
        or np.linalg.norm(mean) > 8
        or np.linalg.norm(g, axis=1).max() > 12
    ):
        return None
    return mean


def load_gyro_bias(path, token):
    info = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(info, dict) or info.get("format") != GYRO_FORMAT or info.get("device") != token:
        raise ValueError("IMU 校准记录不匹配")
    values = info.get("bias_dps")
    if (
        not isinstance(values, list)
        or len(values) != 3
        or not all(type(x) in (float, int) and -8 <= x <= 8 for x in values)
        or math.hypot(*values) > 8
    ):
        raise ValueError("IMU 校准记录无效")
    return np.array(values, dtype=float)


def save_gyro_bias(path, token, bias):
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = None
    try:
        with NamedTemporaryFile("w", dir=path.parent, delete=False, encoding="utf-8") as f:
            tmp = Path(f.name)
            json.dump(dict(format=GYRO_FORMAT, device=token, bias_dps=bias.tolist()), f, allow_nan=False)
        os.replace(tmp, path)
    finally:
        if tmp is not None:
            tmp.unlink(missing_ok=True)


def port_choices(items, remembered):
    """识别只用于排序。枚举、刷新均不打开串口。"""
    out = []
    for info in items:
        port = info.device
        desc = getattr(info, "description", "") or ""
        vid, pid = getattr(info, "vid", None), getattr(info, "pid", None)
        serial_number = getattr(info, "serial_number", None)
        token = (
            usb_token(f"usb:{vid:04x}:{pid:04x}:{serial_number}")
            if serial_number and vid is not None and pid is not None
            else ""
        )
        if token and token == remembered:
            rank, label = 0, "上次连接"
        elif any(s in desc.lower() for s in ("penscope", "brushbot")):
            rank, label = 1, "PenScope"
        elif (vid, pid) == (0x303A, 0x1001) or "esp32" in desc.lower():
            rank, label = 2, "ESP32 候选"
        elif vid is not None:
            rank, label = 3, "USB 串口"
        else:
            rank, label = 4, "串口"
        out.append((rank, port, label, desc))
    return sorted(out, key=lambda r: (r[0], len(r[1]), r[1]))


def choose_camera(devices, remembered):
    """上次成功连接的相机优先，否则使用脚本首选编号，最后取第一台设备。"""
    if not devices:
        return None
    return next(
        (d for d in devices if remembered and d.key == remembered),
        next((d for d in devices if d.index == CAMERA_INDEX), devices[0]),
    )


# %% 11  相机采集、最新帧跟踪和白点模拟


@dataclass(frozen=True)
class VisionFrame:
    source: str  # camera / video / demo
    number: int
    received: float  # 主机 perf_counter 读取完成时刻，非曝光时刻
    image: np.ndarray  # 原始 BGR，发布后只读
    fps: float
    phase: str = "aim"
    hit: DotHit | None = None
    detection_ms: float = 0.0
    used_threshold: int | None = None
    detection_method: str = ""


def open_capture(source, stop, mode=CaptureMode(), key=""):
    """Windows 优先用视觉项目的 MSMF 后端。选择录像时只接受本地文件。"""
    if isinstance(source, Path):
        if not source.is_file():
            raise RuntimeError("找不到录像文件")
        cap = cv2.VideoCapture(str(source))
        if cap.isOpened():
            return cap
        cap.release()
        raise RuntimeError("无法解码这段录像")
    backends = (cv2.CAP_MSMF, cv2.CAP_DSHOW) if os.name == "nt" else (cv2.CAP_ANY,)
    if key:
        # 热插拔可能重排编号。只按同一后端的稳定设备标识重查，避免误开另一台相机。
        match = next((d for d in camera_list() if d.key == key), None)
        if match is None:
            raise RuntimeError("相机已断开，请重新扫描或切换镜头")
        source = match.index
        backends = (cv2.CAP_MSMF,)
    for backend in backends:
        if stop.is_set():
            return None
        cap = cv2.VideoCapture(source, backend)
        if not cap.isOpened():
            cap.release()
            continue
        try:
            if mode.size[0]:
                w, h = mode.size
                cap.set(cv2.CAP_PROP_FRAME_WIDTH, w)
                cap.set(cv2.CAP_PROP_FRAME_HEIGHT, h)
                # MSMF 每改一个维度就会重新选择邻近规格。4:3 与 16:9 之间可能停在中间档。
                if backend == cv2.CAP_MSMF and hasattr(cap, "get") and not stop.is_set():
                    if round(cap.get(cv2.CAP_PROP_FRAME_WIDTH)) != w:
                        cap.set(cv2.CAP_PROP_FRAME_WIDTH, w)
                    if round(cap.get(cv2.CAP_PROP_FRAME_HEIGHT)) != h:
                        cap.set(cv2.CAP_PROP_FRAME_HEIGHT, h)
            if mode.fps:
                cap.set(cv2.CAP_PROP_FPS, mode.fps)
            return cap
        except Exception:
            cap.release()
            raise
    raise RuntimeError(f"相机 {source} 无法打开，请检查编号、权限或占用")


# 直接运行脚本时，Windows 相机驱动在独立子进程中打开。阻塞的原生 read 不会卡死下一次打开。
# 嵌入其他应用时由宿主决定是否可使用 spawn。录像文件仍在原有线程解码。
ISOLATE_CAMERA = os.name == "nt" and __name__ == "__main__"
CAMERA_FIRST_TIMEOUT = 7.0
CAMERA_READ_TIMEOUT = 1.8
CAMERA_RETRIES = 2


def camera_property_codes():
    return {
        "exposure": cv2.CAP_PROP_EXPOSURE,
        "gain": cv2.CAP_PROP_GAIN,
        "auto": cv2.CAP_PROP_AUTO_EXPOSURE,
    }


def read_camera_properties(cap):
    values = {}
    for name, code in camera_property_codes().items():
        try:
            value = float(cap.get(code))
            values[name] = value if math.isfinite(value) else None
        except Exception:
            values[name] = None
    return values


def camera_control_operations(cap, commands=()):
    reports = []
    for name, value in commands:
        if name == "read":
            continue
        if name not in camera_property_codes():
            continue
        code = camera_property_codes()[name]
        try:
            accepted = bool(cap.set(code, float(value)))
            actual = float(cap.get(code))
            actual = actual if math.isfinite(actual) else None
        except Exception:
            accepted, actual = False, None
        reports.append(dict(name=name, request=float(value), accepted=accepted, readback=actual))
    return dict(properties=read_camera_properties(cap), reports=reports)


def camera_worker(channel, buffer, source, mode, key, opener):
    """单帧共享内存，收到复制完成的确认才覆写。只传图像尺寸和时间戳，不写文件。"""
    cap = None
    try:
        cap = opener(source, Event(), mode, key)
        dst = np.frombuffer(buffer, dtype=np.uint8)
        feedback = camera_control_operations(cap) if cap is not None else None
        failures = 0
        while cap is not None:
            if channel.poll() and not channel.recv():
                break
            ok, image = cap.read()
            stamp = time.perf_counter()
            if not ok or image is None or not image.size:
                failures += 1
                if failures >= 12:
                    raise RuntimeError("相机连续返回空帧")
                time.sleep(0.03)
                continue
            failures = 0
            if (
                image.ndim != 3
                or image.shape[2] != 3
                or image.dtype != np.uint8
                or image.size > dst.size
            ):
                raise RuntimeError("相机输出格式不支持，请降低分辨率")
            np.copyto(dst[: image.size].reshape(image.shape), image)
            channel.send((image.shape, stamp, feedback))
            feedback = None
            if not channel.poll(3):
                break
            ack = channel.recv()
            if not ack:
                break
            if isinstance(ack, tuple) and ack[0] == "properties":
                feedback = camera_control_operations(cap, ack[1])
    except Exception as exc:
        try:
            channel.send(str(exc) if isinstance(exc, RuntimeError) else "相机驱动读取失败")
        except (OSError, EOFError):
            pass
    finally:
        if cap is not None:
            cap.release()
        channel.close()


class CameraReader:
    """只管理本次打开的取流子进程。关闭或超时先通知释放，驱动无响应时再终止它。"""

    def __init__(self, source, stop, mode, key, opener=open_capture):
        import multiprocessing as mp

        ctx = mp.get_context("spawn")
        self.stop = stop
        self.stamp = None
        self.controls = []
        self.feedback = None
        self.buffer = ctx.RawArray("B", 4096 * 2160 * 3)
        self.pipe, child = ctx.Pipe()
        self.process = ctx.Process(
            target=camera_worker,
            args=(child, self.buffer, source, mode, key, opener),
            name="PenScope.Camera",
            daemon=True,
        )
        try:
            self.process.start()
        finally:
            child.close()

    def read(self):
        timeout = CAMERA_FIRST_TIMEOUT if self.stamp is None else CAMERA_READ_TIMEOUT
        end = time.perf_counter() + timeout
        try:
            while not self.stop.is_set():
                if self.pipe.poll(0.04):
                    payload = self.pipe.recv()
                    if isinstance(payload, str):
                        raise RuntimeError(payload)
                    shape, self.stamp, self.feedback = payload
                    image = (
                        np.frombuffer(self.buffer, dtype=np.uint8, count=math.prod(shape))
                        .reshape(shape)
                        .copy()
                    )
                    ack = ("properties", self.controls) if self.controls else True
                    self.controls = []
                    self.pipe.send(ack)
                    return True, image
                if not self.process.is_alive():
                    raise RuntimeError("相机取流意外退出")
                if time.perf_counter() >= end:
                    raise RuntimeError("相机打开超时" if self.stamp is None else "相机读取超时")
        except (OSError, EOFError) as exc:
            raise RuntimeError("相机通信中断") from exc
        return False, None

    def release(self):
        try:
            self.pipe.send(False)
        except (OSError, EOFError):
            pass
        self.pipe.close()
        self.process.join(0.40)
        if self.process.is_alive():
            self.process.terminate()
            self.process.join(0.50)
        if not self.process.is_alive():
            self.process.close()


class VisionStream:
    """两个后台线程只交换最新帧。慢速检测不阻塞读图，界面不积压旧帧。"""

    def __init__(self, source, mode=CaptureMode(), key="", readers=()):
        self.source = source
        self.mode = mode
        self.key = key
        self.readers = readers
        self.confirmed = False
        self.kind = "video" if isinstance(source, Path) else "camera"
        self.stop = Event()
        self.changed = Condition()
        self.pending = None
        self.latest = None
        self.command = None
        self.crop_box = None
        self.tracking_settings = white_settings()
        self.background_command = None
        self.background_ready = False
        self.property_commands = deque()
        self.property_feedback = {}
        self.property_feedback_id = 0
        self.detection_times = deque(maxlen=240)
        self.generation = 0
        self.message = ""
        self.raw = None
        self.number = self.attempts = 0
        self.marks = deque(maxlen=48)  # UI 暂忙时仅缓存识别结果，不保留历史图像
        self.retry_note = self.tracking_error = ""
        self.manual = False
        self.reader = Thread(target=self._read, name="PenScope.capture", daemon=True)
        self.detector = Thread(target=self._detect, name="PenScope.tracking", daemon=True)

    def start(self):
        self.detector.start()
        self.reader.start()

    def close(self, message=""):
        with self.changed:
            if message and not self.stop.is_set():
                self.message = message
            self.stop.set()
            self.raw = self.latest = self.pending = self.command = None
            self.marks.clear()
            self.changed.notify_all()

    def join(self, timeout=1.5):
        end = time.monotonic() + timeout
        for thread in (self.detector, self.reader):
            if thread.is_alive():
                thread.join(max(0.0, end - time.monotonic()))

    def set_crop(self, bounds):
        with self.changed:
            self.crop_box = bounds
            self.generation += 1
            self.marks.clear()
            self.latest = None

    def set_tracking(self, settings):
        with self.changed:
            self.tracking_settings = white_settings(settings)
            self.generation += 1
            self.latest = None
            self.marks.clear()
            self.changed.notify_all()

    def set_background(self, action, frame=None):
        with self.changed:
            self.generation += 1
            self.latest = None
            self.marks.clear()
            self.background_ready = False
            self.background_command = (action, self.raw if frame is None else frame)
            self.changed.notify_all()

    def request_property(self, name, value=None):
        if self.kind == "camera":
            with self.changed:
                self.property_commands.append((name, value))

    def take_property_commands(self):
        with self.changed:
            commands = list(self.property_commands)
            self.property_commands.clear()
            return commands

    def update_property_feedback(self, feedback):
        if not feedback:
            return
        with self.changed:
            self.property_feedback = feedback
            self.property_feedback_id += 1
            if any(r["accepted"] for r in feedback["reports"]):
                # 曝光或增益调整后，空场像素参考失效。重新记录由用户发起。
                self.generation += 1
                self.background_ready = False
                self.background_command = ("clear", None)
                self.latest = None
                self.marks.clear()
                self.changed.notify_all()

    def request(self, frame=None, point=None, *, manual=False):
        """点选、暂停等候点选、恢复自动找点。丢弃发出命令之前的旧识别结果。"""
        with self.changed:
            self.generation += 1
            self.manual = manual
            self.marks.clear()
            self.command = (frame, point, manual)
            self.latest = None
            self.changed.notify()

    def take_marks(self, stamp):
        items = []
        with self.changed:
            while self.marks and self.marks[0][0] <= stamp:
                items.append(self.marks.popleft())
        return items

    def preview_frame(self, now):
        """锁定时显示与坐标对应的帧。查找中继续出新图，绝不把旧坐标画到新图上。"""
        with self.changed:
            raw, marked = self.raw, self.latest
        if raw is None or self.kind != "camera":
            return marked
        if marked is not None and raw.number <= marked.number:
            return marked
        if marked is not None and now - marked.received < 0.15:
            return marked
        # 尚未完成识别的新原图只用于预览，不能被误作已测量的丢点。
        return replace(raw, phase="processing")

    def _read(self):
        # 切换镜头时，旧读图线程退出后才允许下一个驱动打开。
        for reader in self.readers:
            while reader.is_alive():
                if self.stop.wait(0.025):
                    return
        self.readers = ()
        retries = 0
        while not self.stop.is_set():
            cap = None
            self.attempts += 1
            before = self.number
            self.first_valid = None
            try:
                if self.kind == "camera" and ISOLATE_CAMERA:
                    cap = CameraReader(self.source, self.stop, self.mode, self.key)
                else:
                    cap = open_capture(self.source, self.stop, self.mode, self.key)
                if cap is None:
                    return
                self._frames(cap)
                return
            except Exception as exc:
                message = (
                    str(exc)
                    if isinstance(exc, RuntimeError)
                    else f"读取画面失败（{type(exc).__name__}）"
                )
            finally:
                if cap is not None:
                    try:
                        cap.release()
                    except Exception:
                        pass
            if self.stop.is_set():
                return
            # 仅重试用户选中的同一台具名相机。编号可能已被其他设备占用。
            newest = self.raw
            if (
                self.number - before >= 30
                and newest is not None
                and self.first_valid is not None
                and newest.received - self.first_valid >= 5
            ):
                retries = 0
            if self.kind != "camera" or not self.key or retries >= CAMERA_RETRIES:
                self.close(message + "，请检查占用或重新扫描" if self.kind == "camera" else message)
                return
            retries += 1
            with self.changed:
                self.retry_note = f"{message} · 正在重连 {retries}/{CAMERA_RETRIES}"
                self.generation += 1
                self.raw = self.pending = self.latest = None
                self.marks.clear()
                self.command = (None, None, self.manual)
                self.background_command = ("clear", None)
                self.background_ready = False
                self.property_feedback = {}
                self.property_feedback_id += 1
                self.confirmed = False
            if self.stop.wait(0.35 * retries):
                return

    def _frames(self, cap):
        video = self.kind == "video"
        fps = cap.get(cv2.CAP_PROP_FPS) if video else 0
        period = 1 / fps if 1 <= fps <= 240 else 1 / 30
        arrivals = deque(maxlen=45)
        failures = 0
        due = time.perf_counter()
        if not video and not isinstance(cap, CameraReader):
            self.update_property_feedback(camera_control_operations(cap))
        while not self.stop.is_set():
            if video and self.stop.wait(max(0, due - time.perf_counter())):
                return
            if not video:
                commands = self.take_property_commands()
                if isinstance(cap, CameraReader):
                    cap.controls = commands
                elif commands:
                    self.update_property_feedback(camera_control_operations(cap, commands))
            ok, image = cap.read()
            now = cap.stamp if isinstance(cap, CameraReader) else time.perf_counter()
            if isinstance(cap, CameraReader):
                self.update_property_feedback(cap.feedback)
            if self.stop.is_set():
                return
            if not ok or image is None or not image.size:
                if video:
                    self.close("录像结束" if self.number else "录像没有可读取的画面")
                    return
                failures += 1
                if failures >= 12:
                    raise RuntimeError("相机连续返回空帧")
                self.stop.wait(0.03)
                continue
            if image.ndim != 3 or image.shape[2] != 3:
                raise RuntimeError("相机未返回彩色画面")
            failures = 0
            if self.first_valid is None:
                self.first_valid = now
            self.number += 1
            if video:
                due = max(due + period, now)
            arrivals.append(now)
            span = arrivals[-1] - arrivals[0]
            rate = (len(arrivals) - 1) / span if span > 0.1 else 0.0
            frame = VisionFrame(self.kind, self.number, now, image, rate)
            with self.changed:
                if self.stop.is_set():
                    return
                self.retry_note = ""
                self.raw = self.pending = frame
                self.changed.notify()

    def _detect(self):
        session = MarkerSession()
        while not self.stop.is_set():
            with self.changed:
                self.changed.wait_for(
                    lambda: (
                        self.stop.is_set()
                        or self.pending is not None
                        or self.background_command is not None
                        or (self.command is not None and self.command[0] is not None)
                    )
                )
                if self.stop.is_set():
                    return
                frame, command, generation = self.pending, self.command, self.generation
                bounds = self.crop_box
                settings = self.tracking_settings.copy()
                background = self.background_command
                self.pending = self.command = self.background_command = None
            if background is not None:
                session.background(*background)
                with self.changed:
                    if generation == self.generation:
                        self.background_ready = session.background_ready
            if frame is None:
                frame = command[0] if command is not None else None
            if frame is None:
                continue
            try:
                result = session.process(frame, bounds, command, settings)
            except Exception as exc:
                # 损坏的一帧、模板或局部区域异常只使跟踪失效，不能停掉摄像头。
                session = MarkerSession()
                self.tracking_error = type(exc).__name__
                result = replace(frame, phase="recovering", hit=None)
                with self.changed:
                    if self.manual and generation == self.generation and self.command is None:
                        self.command = (None, None, True)
            else:
                self.tracking_error = ""
            with self.changed:
                if not self.stop.is_set() and generation == self.generation:
                    self.latest = result
                    self.background_ready = session.background_ready
                    if result.detection_ms:
                        self.detection_times.append(result.detection_ms)
                    if self.kind == "camera":
                        h, w = result.image.shape[:2]
                        self.marks.append((result.received, (w, h), result.hit))
                    if result.phase in ("manual", "try_again"):
                        self.manual = True
                    elif result.hit is not None:
                        self.manual = False


# %% 11a  直笔尖定位 · 设备时钟、姿态插值和定点摆动校准
POSE_HISTORY_SECONDS = 12.0  # 仅为实时插值留存近期姿态，校准另存每个白点附近的同步样本
TIP_MAX_BRACKET = 0.065  # 不跨越 IMU 长缺口插值，秒
TIP_MAX_AGE = 0.32  # 主机收到图像后，最多等这么久
TIP_DELAY_RANGE = (-0.20, 0.70)  # 图像读完时刻 - 同一动作的 IMU 主机时刻，秒
DEMO_LENGTH, DEMO_HEIGHT = 100.0, 480.0  # 只用于模拟镜头


class ImuTimeline:
    """用快照时间估计设备到主机的时钟映射。姿态用独立的采样时间入队。"""

    def __init__(self):
        self.samples = deque(maxlen=6000)
        self.blocks = deque(maxlen=32)
        self.offset = None
        self.device_time = self.arrival = -math.inf

    def append(self, sample, now, quat):
        t = sample.t if sample.imu_t is None else sample.imu_t
        if t <= self.device_time or abs(sample.t - t) > 0.20:
            return
        # 一次 USB 读取可能含多个快照。取各时间窗内排队最少的包，抑制串口排队和 UI 抖动。
        delay = now - sample.t
        block = int(sample.t * 2)
        if not self.blocks or self.blocks[-1][0] != block:
            self.blocks.append((block, sample.t, delay))
        elif delay < self.blocks[-1][2]:
            self.blocks[-1] = (block, sample.t, delay)
        if self.offset is None:
            self.offset = delay
        target = min(item[2] for item in self.blocks)
        if len(self.blocks) >= 8:
            # 允许设备晶振缓慢漂移。只用已结束的窗口估算斜率，忽略迟到的包。
            _, times, offsets = np.array(list(self.blocks)[:-1]).T
            keep = offsets < min(offsets) + 0.006
            if keep.sum() >= 5:
                x = times[keep] - times[keep].mean()
                drift = np.clip(x @ offsets[keep] / (x @ x + 1e-9), -0.0005, 0.0005)
                target = min(offsets + drift * (t - times))
        # 平滑更新，保持已入队的姿态时间不变。
        self.offset += max(-0.001, min(0.0001, target - self.offset))
        stamp = t + self.offset
        if self.samples and stamp <= self.samples[-1][0]:
            return
        self.device_time, self.arrival = t, now
        self.samples.append((stamp, *quat))
        while self.samples[0][0] < stamp - POSE_HISTORY_SECONDS:
            self.samples.popleft()

    def axis_at(self, stamp):
        i = bisect.bisect_left(self.samples, stamp, key=lambda a: a[0])
        if i == len(self.samples):
            return None
        if self.samples[i][0] == stamp:
            return -rotation(self.samples[i][1:])[:, 1]
        if not i or self.samples[i][0] - self.samples[i - 1][0] > TIP_MAX_BRACKET:
            return None
        return shaft_at(np.asarray((self.samples[i - 1], self.samples[i])), np.array([stamp]))[0]


def shaft_at(poses, stamps):
    """批量 SLERP，四元数顺序 wxyz。取板坐标 -Y（从笔尖指向顶端白点）。"""
    t = poses[:, 0]
    i = np.searchsorted(t, stamps).clip(1, len(t) - 1)
    gap = t[i] - t[i - 1]
    f = ((stamps - t[i - 1]) / gap)[:, None]
    a, b = poses[i - 1, 1:], poses[i, 1:]
    cosine = (a * b).sum(axis=1, keepdims=True)
    b = np.where(cosine < 0, -b, b)
    theta = np.arccos(np.clip(abs(cosine), 0, 1))
    q = a * np.sin((1 - f) * theta) + b * np.sin(f * theta)
    q = np.where(theta < 1.0e-6, a * (1 - f) + b * f, q)
    w, x, y, z = (q / np.linalg.norm(q, axis=1, keepdims=True)).T
    u = np.column_stack((2 * (w * z - x * y), 2 * (x * x + z * z) - 1, -2 * (y * z + w * x)))
    u[(stamps < t[0]) | (stamps > t[-1]) | (gap > TIP_MAX_BRACKET)] = np.nan
    return u


@dataclass
class TipCalibration:
    """假定纸面水平、相机垂直俯拍、白点居中、笔毫直且轻触纸面。"""

    length: float
    height: float
    center: np.ndarray
    matrix: np.ndarray
    pivot: np.ndarray
    lag: float
    residual: float
    count: int

    @cached_property
    def inverse(self):
        return np.linalg.inv(self.matrix)

    @cached_property
    def axes(self):
        # 保留相机方向（含反射），剔除像素尺度与轻微剪切。
        left, _, right = np.linalg.svd(self.matrix)
        return left @ right

    def solve(self, px, u):
        # 把白点按其离纸高度投到纸面比例，再减去笔杆的水平分量。
        q = (np.asarray(px) - self.center) * (1 - self.length / self.height * u[2])
        xy = self.length * ((q - self.pivot) @ self.inverse - u[:2])
        return xy @ self.axes  # 以固定支点为原点，原图向右、向下，单位 mm


def pivot_requirements(quick):
    """最少有效帧数和同步时间跨度（秒），并非采集倒计时。"""
    return (36, 1.6) if quick else (60, 3.5)


class PivotTimingError(ValueError):
    """时差不可靠时不给出笔尖坐标；保留可用于补采的原因。"""

    def __init__(self, delay, kind):
        self.delay = delay
        self.kind = kind
        if kind == "edge":
            lead = "相机" if delay > 0 else "IMU "
            note = f"{lead}延迟接近搜索边界（{delay * 1000:+.0f} ms）"
        elif kind == "drift":
            note = "画面与姿态的时差不稳定，请稍停再摆"
        else:
            note = "时差还不明确，请沿直线往返，中途停一下"
        super().__init__(note)


class PivotTiming:
    """利用短间隔位移独立核对时差。固定支点的平移在作差时消去。
    相机、IMU 的水平轴可相差旋转或镜像，因此在两种手性下取最吻合的结果。
    """

    def __init__(self, times):
        # 比较约 0.12 秒的位移，略过遮挡、间断和压缩后相隔很远的样本。
        end = np.arange(len(times))
        start = np.searchsorted(times, times - 0.12).clip(0, len(times) - 1)
        prev = np.maximum(0, start - 1)
        start = np.where(
            abs(times[end] - times[prev] - 0.12) < abs(times[end] - times[start] - 0.12), prev, start
        )
        span = times[end] - times[start]
        ok = (span >= 0.075) & (span <= 0.165)
        self.i, self.j = start[ok], end[ok]
        self.spans = span[ok]
        self.varied = set()
        self.errors = []

    def add(self, lag, u, pixels, ratio):
        if len(self.i) < 16:
            return
        p = (pixels[:, 0] + 1j * pixels[:, 1]) * (1 - ratio * u[:, 2])
        a = u[:, 0] + 1j * u[:, 1]
        x = a[self.j] - a[self.i]
        y = p[self.j] - p[self.i]
        usable = np.isfinite(x) & np.isfinite(y)
        if usable.sum() < max(16, 0.90 * len(x)):
            return
        x, y = x[usable], y[usable]
        # 削弱孤立的白点跳变。所有候选共用真实相机时间，不按帧号猜时间。
        ax, ay = abs(x), abs(y)
        if np.count_nonzero(ax > 0.015) < 10 or np.count_nonzero(ay > 0.65) < 10:
            return
        # 单次起步、偶发跳变不能代替持续的速度变化。等速画圈缺少时间参照。
        speed = ax / self.spans[usable]
        slow, fast = np.percentile(speed, [20, 80])
        if fast > 0.10 and fast - slow > 0.24 * fast:
            self.varied.add(lag)
        x *= np.minimum(1.0, 1.5 * np.percentile(ax, 90) / np.maximum(ax, 1e-8))
        y *= np.minimum(1.0, 1.5 * np.percentile(ay, 90) / np.maximum(ay, 1e-8))
        power = np.vdot(x, x).real * np.vdot(y, y).real
        if power < 1e-10:
            return
        corr = max(abs(np.vdot(x, y)), abs(np.dot(x, y)))
        err = math.sqrt(max(0.0, 1.0 - min(1.0, corr * corr / power)))
        self.errors.append((err, lag))

    def best(self):
        if len(self.errors) < 12:
            return None, False
        err, lag = min(self.errors)
        competitors = [v for v, t in self.errors if abs(t - lag) >= 0.065]
        clear = (
            lag in self.varied
            and bool(competitors)
            and err < 0.40
            and min(competitors) >= err + max(0.035, 0.12 * err)
        )
        return lag, clear

    @staticmethod
    def at_edge(lag):
        low, high = TIP_DELAY_RANGE
        return not low + 0.006 < lag < high - 0.006

    def verify(self, lag, spatial_clear):
        if self.at_edge(lag):
            raise PivotTimingError(lag, "edge")
        motion_lag, clear = self.best()
        if clear and abs(motion_lag - lag) > 0.065:
            raise PivotTimingError(lag, "drift")
        if not spatial_clear and not (clear and abs(motion_lag - lag) <= 0.025):
            raise PivotTimingError(lag, "ambiguous")


def fit_pivot(length, height, size, frames, poses, prior=None, verify_sides=False):
    """从同一次定点摆动中求空间映射与相对延时。输入为不可变的数组快照。"""
    if not 0 < length < height:
        raise ValueError("相机高度必须大于白点到直笔尖的长度")
    quick = prior is not None
    frame_need, span_need = pivot_requirements(quick)
    if len(frames) < frame_need or len(poses) < (45 if quick else 80):
        raise ValueError("有效帧不足，请保持白点可见并检查 USB")
    center = np.array(size) * 0.5
    low, high = TIP_DELAY_RANGE
    # 所有延时用相同的相机时间范围，避免边界上仅凭少量帧取得较低误差。
    t = frames[:, 0]
    # 与 pair 使用同一时间表达式，避免反向加减在边界处因舍入丢掉第一帧或最后一帧。
    shared = (t - high >= poses[0, 0]) & (t - low <= poses[-1, 0])
    times, pixels = t[shared], frames[shared, 1:] - center
    if len(times) < (32 if quick else 55) or np.ptp(times) < span_need:
        raise ValueError("同步数据不足，请确保两个设备持续工作")

    # 先比较运动，空间比例不合格的候选也参与时差判别。
    clock = PivotTiming(times)
    faults = {}

    rejected = {}

    def reject(lag, reason):
        rejected[lag] = reason
        faults[reason] = faults.get(reason, 0) + 1
        return None

    ref_inverse = np.linalg.inv(prior) if quick else None

    def trial(lag, measure=False):
        u = shaft_at(poses, times - lag)
        if measure:
            clock.add(lag, u, pixels, length / height)
        ok = u[:, 2] > 0.20
        if ok.sum() < max(28 if quick else 50, 0.8 * len(times)):
            return reject(lag, "姿态不连续，请竖起笔杆，确认 USB 连接稳定")
        u = u[ok]
        p = pixels[ok] * (1 - length / height * u[:, 2:])
        # 对同一支点，补偿后的像素 q = u_xy @ A + b。用两轮重加权减弱错检影响。
        design = np.column_stack((u[:, :2], np.ones(len(u))))
        weights = np.ones((len(u), 1))
        for _ in range(3):
            if quick:
                # 旧标定只提供像素尺度与镜头轴间关系。此次重新确定偏航、支点和时差。
                # 固定尺度的正交配准禁止翻转手性，仅需一组相反方向即可解出平面旋转。
                w = weights[:, 0] ** 2
                w /= w.sum()
                a = u[:, :2]
                ac = w @ a
                pc = w @ p
                x = a - ac
                y = (p - pc) @ ref_inverse
                cross = (x * w[:, None]).T @ y
                left, _, right = np.linalg.svd(cross)
                if np.linalg.det(left @ right) < 0:
                    left[:, -1] *= -1
                turn = left @ right
                gain = np.sum((x @ turn) * y * w[:, None]) / max(1.0e-9, np.sum(x * x * w[:, None]))
                transform = turn @ prior
                matrix = np.vstack((transform, pc - ac @ transform))
            else:
                matrix = np.linalg.lstsq(design * weights, p * weights, rcond=None)[0]
            err = np.linalg.norm(design @ matrix - p, axis=1)
            cutoff = max(0.6, 2.5 * np.median(err))
            weights = np.minimum(1, cutoff / np.maximum(err[:, None], 1.0e-6))
        A, b = matrix[:2], matrix[2]
        spread = np.linalg.svd((u[:, :2] - u[:, :2].mean(0)) * weights, compute_uv=False) / math.sqrt(
            len(u)
        )
        if quick:
            if spread[0] < 0.065:
                return reject(lag, "请沿同一方向多做一次往返，经过竖直位置")
            if not 0.92 <= gain <= 1.08:
                return reject(lag, "与已存比例不符，请核对尺寸并补齐四向")
        elif spread[-1] < 0.055:
            return reject(lag, "两个方向的变化还不够，请交替横摆和纵摆")
        scale = np.linalg.svd(A, compute_uv=False)
        if scale[-1] < 12 or scale[0] > 1.50 * scale[-1]:
            return reject(lag, "图像和倾角比例不符，请检查白点与尺寸")
        mm = length * np.linalg.norm((design @ matrix - p) @ np.linalg.inv(A), axis=1)
        score = float(np.sqrt(np.mean(np.minimum(mm, np.percentile(mm, 90)) ** 2)))
        return score, TipCalibration(
            length, height, center, A, b, lag, float(np.percentile(mm, 95)), len(mm)
        )

    coarse = [trial(ms / 1000, True) for ms in range(round(low * 1000), round(high * 1000) + 1, 10)]
    valid = [r for r in coarse if r is not None]
    if not valid:
        motion_lag, clear = clock.best()
        if clear and clock.at_edge(motion_lag):
            raise PivotTimingError(motion_lag, "edge")
        if clear and motion_lag in rejected:
            raise ValueError(rejected[motion_lag])
        raise ValueError(max(faults, key=faults.get) if faults else "请补充不同方向的摆动")
    start = min(valid, key=lambda r: r[0])[1].lag
    fine = [trial(start + i / 1000) for i in range(-9, 10) if low <= start + i / 1000 <= high]
    score, result = min((r for r in fine if r is not None), key=lambda r: r[0])
    # 比较远离最优值的候选。若空间误差曲线分不出时差，再由启停和换向来交叉验证。
    other = [v for v, fit in valid if abs(fit.lag - result.lag) >= 0.065]
    spatial_clear = bool(other) and min(other) >= score + max(0.12, 0.12 * score)
    # 若运动已清楚定位到某个时差，却在那里未通过几何检查，提示对应的几何原因。
    motion_lag, clear = clock.best()
    if clear and abs(motion_lag - result.lag) > 0.065 and motion_lag in rejected:
        if clock.at_edge(motion_lag):
            raise PivotTimingError(motion_lag, "edge")
        raise ValueError(rejected[motion_lag])
    clock.verify(result.lag, spatial_clear)
    limit = max(3.0, min(6.0, 0.025 * length))
    if result.residual > limit:
        raise ValueError(f"支点偏差 {result.residual:.1f} mm 超过 {limit:g} mm，请轻抵同一点再摆")
    if verify_sides:
        # 用确定的时差复核方向。进度只负责引导，最终验收还要看耦合误差与时差辨识度。
        u = shaft_at(poses, times - result.lag)
        keep = np.isfinite(u).all(axis=1) & (u[:, 2] > 0.2)
        u = u[keep]
        q = pixels[keep] * (1 - length / height * u[:, 2:])
        optical = (q - result.pivot) @ result.inverse
        agree = np.linalg.norm(optical - u[:, :2], axis=1) * length <= limit
        levels = sweep_levels(((u[agree, :2] + optical[agree]) * 0.5) @ result.axes)
        if not (np.all(levels == 100) or quick and np.all(levels.reshape(2, 2) == 100, axis=1).any()):
            # 校验坐标为原始画面，交由界面按当前旋转及镜像换算成操作方向。
            raise SideCoverageError(levels)
    return result


# %% 11b  自由摆动。方向采用预览画面的上下左右，不预设 IMU 开机时的航向。
SWEEP_DIRECTIONS = np.array([[0.0, 1.0], [0.0, -1.0], [-1.0, 0.0], [1.0, 0.0]])
SWEEP_NAMES = ("前 ↑", "后 ↓", "左 ←", "右 →")
SWEEP_TARGET = math.sin(math.radians(6.5))  # 进度按倾角在各方向的分量计算
SWEEP_HITS = 5
SWEEP_LAGS = np.linspace(*TIP_DELAY_RANGE, 46)  # 仅用于指示方向。最终校准另做毫秒级搜索。


SWEEP_REFERENCE = int(np.argmin(abs(SWEEP_LAGS - 0.10)))  # 只用于静止去重


def sweep_levels(vectors):
    """每侧至少五个独立样本达到目标才满格。单帧反光、静止等待都不能刷满四向。"""
    reach = np.clip(vectors @ SWEEP_DIRECTIONS.T / SWEEP_TARGET, 0, 1)
    best = np.sort(reach, axis=0)[-SWEEP_HITS:]
    return np.floor(100 * best.sum(0) / SWEEP_HITS + 1e-7).astype(int)


def estimate_swing(angles, pixels, ratio):
    """初始参考不限于第一帧。对各候选时差拟合相似变换，去掉固定笔尖在图像中的平移。
    在只摆过一个方向时也能显示进度。相机预览的镜像或旋转在绘制前统一处理。
    """
    # 每列是一个时差。复数乘法表示平面旋转和等比缩放，正反两种手性都试。
    u = angles[:, :, 0] + 1j * angles[:, :, 1]
    p = (pixels[:, 0] + 1j * pixels[:, 1])[:, None] * (1 - ratio * angles[:, :, 2])
    x = u - u.mean(0)
    y = p - p.mean(0)
    power = (abs(x) ** 2).mean(0)
    if power.max() < 0.012**2:
        return None
    candidates = []
    for reflect in (False, True):
        a = x.conj() if reflect else x
        gain = (a.conj() * y).mean(0) / np.maximum(power, 1.0e-9)
        err = abs(y - a * gain)
        score = np.mean(err**2, axis=0) / np.maximum((abs(y) ** 2).mean(0), 0.01)
        score[(power < 0.012**2) | (abs(gain) < 12)] = np.inf
        k = int(np.argmin(score))
        candidates.append((score[k], k, reflect, gain[k]))
    cost, k, reflect, slope = min(candidates, key=lambda item: item[0])
    if not math.isfinite(cost) or cost > 0.52:
        return None
    z = u[:, k].conj() if reflect else u[:, k]
    # 大偏差只影响当前样本。用中位数估计支点，再交叉检查白点和 IMU 的方向与幅度。
    base = p[:, k] - z * slope
    offset = np.median(base.real) + 1j * np.median(base.imag)
    observed = (p[:, k] - offset) / abs(slope)
    predicted = z * slope / abs(slope)
    delta = abs(observed - predicted)
    accepted = delta < np.maximum(0.042, 0.36 * abs(predicted))
    v = np.where(accepted, (predicted + observed) * 0.5, 0)
    return np.c_[v.real, v.imag]


class SideCoverageError(ValueError):
    def __init__(self, levels):
        super().__init__("同步后部分方向的有效样本不足")
        self.levels = levels

    def hint(self, view, quick):
        order = np.argmax((SWEEP_DIRECTIONS @ view.T) @ SWEEP_DIRECTIONS.T, axis=1)
        values = self.levels[order]
        choices = range(4)
        if quick:
            start = int(np.argmax(values.reshape(2, 2).sum(axis=1))) * 2
            choices = range(start, start + 2)
        missing = "、".join(SWEEP_NAMES[i] for i in choices if values[i] < 100)
        return f"同步后还缺 {missing} 的有效样本，请再往返一次"


def fit_sweep(length, height, size, frames, poses, prior, repeat):
    """首次校验用完整数据。反复补采时也检查最近一段，避免旧时差长期影响结果。"""
    if repeat and len(frames):
        quick = prior is not None
        needed, span = pivot_requirements(quick)
        recent = frames[frames[:, 0] >= frames[-1, 0] - (3.6 if quick else 6.0)]
        if len(recent) >= needed and len(frames) - len(recent) >= 12 and np.ptp(recent[:, 0]) >= span:
            try:
                # 只在近期数据独立通过所有验收条件时启用；方向不全时继续利用之前的数据。
                return fit_pivot(length, height, size, recent, poses, prior, True)
            except (ValueError, np.linalg.LinAlgError, ArithmeticError):
                pass
    return fit_pivot(length, height, size, frames, poses, prior, True)


def save_pivot_diagnostic(folder, report):
    """只保留最近一次校验摘要。无图像、位置序列、原始 IMU 或硬件标识。"""
    tmp = None
    try:
        folder.mkdir(parents=True, exist_ok=True)
        with NamedTemporaryFile("w", encoding="utf8", dir=folder, delete=False) as f:
            tmp = Path(f.name)
            json.dump(report, f, allow_nan=False, ensure_ascii=False, indent=2)
        os.replace(tmp, folder / "PenScope-定位校验.json")
    except (OSError, ValueError):
        pass
    finally:
        if tmp is not None:
            try:
                tmp.unlink(missing_ok=True)
            except OSError:
                pass


class PivotSweep:
    """只保留每个方向有代表性的白点与配套姿态。没有截止时间，静止等待不会挤掉旧方向。"""

    def __init__(self, dimensions, size, prior=None):
        self.dimensions = dimensions
        self.center = np.asarray(size) * 0.5
        self.prior = prior
        self.incoming = deque(maxlen=80)
        self.bank = []
        self.total = self.last_trial = self.scored = 0
        self.seen = self.last_stamp = self.last_check = self.attempt = -math.inf
        self.levels = np.zeros(4, int)
        self.pointer = None
        self.hint = ""
        self.axes = None
        self.retry = ""
        self.two_axes = False
        self.verifying_prior = False
        self.timing_issue = None
        self.attempt_count = 0
        self.freeze = 0
        self.last_motion = None

    def offer(self, frame):
        if frame.received - self.seen >= 0.022:
            self.seen = frame.received
            self.incoming.append((frame.received, *frame.hit.center))

    def pair(self, history):
        # 等齐整个时差搜索区间，再从滚动队列复制这个白点附近的 IMU。没有保存图像。
        if not history:
            return
        lo, hi = TIP_DELAY_RANGE
        while self.incoming and self.incoming[0][0] - lo <= history[-1][0]:
            frame = self.incoming.popleft()
            stamp = frame[0]
            i = bisect.bisect_right(history, stamp - hi, key=lambda s: s[0]) - 1
            j = bisect.bisect_left(history, stamp - lo, key=lambda s: s[0])
            if i < 0 or j >= len(history):
                continue
            poses = np.asarray([history[k] for k in range(i, j + 1)])
            if len(poses) < 2 or np.diff(poses[:, 0]).max() > TIP_MAX_BRACKET:
                continue
            axes = shaft_at(poses, stamp - SWEEP_LAGS)
            if not np.isfinite(axes).all() or axes[:, 2].min() <= 0.2:
                continue
            self.last_stamp = stamp
            # 留足短暂停顿的同步点，长时间不动时不重复采相同姿态。
            n = axes[SWEEP_REFERENCE]
            if self.last_motion is not None and np.linalg.norm(n - self.last_motion) < 0.006:
                self.freeze += 1
            else:
                self.last_motion = n.copy()
                self.freeze = 0
            if self.freeze >= 9 and np.ptp(axes[:, :2], axis=0).max() < 0.012:
                # 四向已够时，手停稳仍有真实相机帧和同步姿态。按需补足样本数，
                # 并保留跨过最小跨度的那一帧，不把静止帧堆满样本库或伪造时间。
                kind = self.fit_kind()
                if not kind or not self.bank:
                    continue
                count, span = pivot_requirements(kind == "quick")
                crosses = self.span < span <= stamp - self.bank[0][0][0]
                if len(self.bank) >= count and not crosses:
                    continue
            self.bank.append((frame, poses, axes))
            self.total += 1

    def evaluate(self, now, view):
        rotated = self.axes is None or not np.array_equal(view, self.axes)
        if not rotated and (
            self.scored == self.total or now - self.last_check < 0.12 and len(self.bank) < 400
        ):
            return
        self.scored = self.total
        self.last_check = now
        self.axes = view.copy()
        if len(self.bank) < 5:
            return
        pixels = np.asarray([r[0][1:] for r in self.bank]) - self.center
        angles = np.asarray([r[2] for r in self.bank])
        length, height = self.dimensions
        v = estimate_swing(angles, pixels, length / height)
        if v is None:
            self.pointer = None
            self.hint = "固定笔尖，向任意方向轻摆再回正"
        else:
            visible = v @ view
            self.pointer = visible[-1]
            self.levels = sweep_levels(visible)
            # 斜向的单次往返可能同时覆盖四个投影，仍然只能用来复核。
            self.two_axes = np.linalg.svd(v - v.mean(0), compute_uv=False)[-1] > 0.046 * math.sqrt(
                len(v)
            )
            self.hint = ""
        if len(self.bank) >= 360:
            # 每方向分别保留最近的充分倾斜和沿途变化，中心附近单独限额。
            # 某个方向长时间没再经过时，仍保留它之前的样本与相邻姿态。
            vectors = v if v is not None else angles[:, SWEEP_REFERENCE, :2]
            reach = vectors @ SWEEP_DIRECTIONS.T
            bins = np.argmax(reach, axis=1)
            bins[reach.max(1) < 0.05] = 4
            keep = set()
            for side in range(5):
                idx = np.flatnonzero(bins == side)
                keep.update(idx[-44:])
                if side < 4:
                    keep.update(idx[reach[idx, side] >= SWEEP_TARGET][-18:])
            self.bank = [self.bank[i] for i in sorted(keep)]

    def fit_kind(self):
        if np.all(self.levels == 100) and (self.prior is None or self.two_axes):
            return "full"
        if self.prior is not None and np.any(np.all(self.levels.reshape(2, 2) == 100, axis=1)):
            return "quick"
        return ""

    @property
    def span(self):
        return self.bank[-1][0][0] - self.bank[0][0][0] if self.bank else 0.0

    def requirements(self):
        kind = self.fit_kind()
        return pivot_requirements(kind == "quick" or not kind and self.prior is not None)

    def enough_samples(self):
        count, span = self.requirements()
        return bool(self.fit_kind()) and len(self.bank) >= count and self.span >= span

    def ready_to_test(self, now):
        if not self.enough_samples():
            return False
        if not self.last_trial or self.verifying_prior and self.fit_kind() == "full":
            return True
        # 连续摆动时批量检查。停笔后即便最后只多了一帧，也要检查最终快照。
        added = self.total - self.last_trial
        return (
            added > 0
            and now - self.attempt >= 0.8
            and (added >= 12 or now - self.last_stamp > 0.65 or self.freeze >= 9)
        )

    def snapshot(self, now):
        self.last_trial = self.total
        self.attempt = now
        self.verifying_prior = self.fit_kind() == "quick"
        frames = np.array([r[0] for r in self.bank])
        poses = np.concatenate([r[1] for r in self.bank])
        # 按时间排序并去掉相邻窗口重复收录的同一条姿态，原始时间间隔始终保留。
        poses = poses[np.unique(poses[:, 0], return_index=True)[1]]
        return frames, poses, self.prior if self.fit_kind() == "quick" else None

    def guide(self):
        if self.hint:
            return self.hint
        if self.retry and self.fit_kind():
            return self.retry
        if self.fit_kind():
            return "方向已覆盖，请再变速往返，补充同步样本"
        if not self.levels.any():
            return (
                "任选一组相反方向往返摆动"
                if self.prior is not None
                else "固定笔尖，向任意方向轻摆再回正"
            )
        if self.prior is not None:
            first = 2 * int(np.argmax(self.levels.reshape(2, 2).sum(axis=1)))
            choices = range(first, first + 2)
        else:
            choices = range(4)
        missed = [i for i in choices if self.levels[i] < 100]
        missing = "、".join(SWEEP_NAMES[i] for i in missed)
        return "还需采集 " + missing + "  ·  向未满方向摆动后回正"


def pen_down(pressure):
    return pressure is not None and math.isfinite(pressure) and pressure >= INK_PRESSURE


class PressureHistory:
    """每个传感器快照都参与断笔判定，避免两帧图像之间的短暂提笔被忽略。"""

    def __init__(self):
        self.samples = deque(maxlen=1024)
        self.baseline = self.seq = None
        self.stroke = 0

    def add(self, stamp, seq, baseline, pressure, *, ink=None):
        if self.baseline is not baseline:
            self.samples.clear()
            self.baseline = baseline
        if self.samples and stamp <= self.samples[-1][0]:
            return
        if not self.samples or seq != self.seq + 1 or stamp - self.samples[-1][0] > 0.08:
            self.stroke += 1
        self.seq = seq
        down = pen_down(pressure) if ink is None else ink and math.isfinite(pressure)
        if baseline is None or not down:
            self.stroke += 1
            pressure = None
        self.samples.append((stamp, pressure, self.stroke))

    def at(self, stamp):
        i = bisect.bisect_right(self.samples, stamp + 1e-8, key=lambda item: item[0])
        if i and stamp - self.samples[i - 1][0] <= 0.08:
            return self.samples[i - 1][1:]
        return None, None


class BxyContacts:
    """BXY 只负责首次接触定零。是否落墨由独立的相对挤压历史决定。"""

    def __init__(self):
        self.baseline = None
        self.history = deque(maxlen=1024)
        self.last_up = -math.inf

    def add(self, stamp, baseline, delta):
        if baseline is not self.baseline:
            self.baseline = baseline
            self.history.clear()
            self.last_up = -math.inf
        if self.history and stamp <= self.history[-1][0]:
            return
        down = None
        if baseline is not None and delta is not None:
            strength = math.hypot(delta[0], delta[1])
            if math.isfinite(strength):
                down = strength > TIP_CONTACT_UT
        if down is False:
            self.last_up = stamp
        # 即便上一帧 IMU 被 USB 重发，本次磁读数仍然有独立的快照时间。
        start = stamp
        if self.history:
            previous, level, since, _ = self.history[-1]
            if level is down and stamp - previous <= 0.08:
                start = since
        self.history.append((stamp, down, start, self.last_up))

    def at(self, stamp):
        i = bisect.bisect_right(self.history, stamp + 1.0e-8, key=lambda item: item[0])
        if i and stamp - self.history[i - 1][0] <= 0.08:
            return self.history[i - 1][1:]
        return None, None, -math.inf

    def first_touch(self, t0, t1, armed_at, wait_lift):
        """两帧之间的短促落笔也能触发定零，无需等下一帧仍按着笔。"""
        start = bisect.bisect_right(self.history, t0, key=lambda v: v[0])
        for i in range(start, len(self.history)):
            stamp, down, since, last_up = self.history[i]
            if stamp > t1 + 1.0e-8:
                break
            if down and since == stamp and since >= armed_at and (not wait_lift or last_up >= armed_at):
                return since
        return None


class RulerMap:
    """直尺在纸面上。纸面 X 从 A 到 B，俯视时 Y 在 X 的左侧。像素始终用未裁剪的原图。"""

    def __init__(self, size, a, b, distance, height):
        self.size = tuple(size)
        self.a, self.b = (np.asarray(v, dtype=float) for v in (a, b))
        self.distance, self.height = float(distance), float(height)
        if not (0 < self.distance <= 10000 and 0 < self.height <= 10000):
            raise ValueError("请检查直尺间距和相机高度")
        for pt in (self.a, self.b):
            if pt.shape != (2,) or not ((pt >= 0) & (pt < self.size)).all():
                raise ValueError("两点都要在图内")
        v = self.b - self.a
        span = np.linalg.norm(v)
        if span < 30:
            raise ValueError("两点太近，请在直尺上选更远的刻度")
        self.scale = self.distance / span
        x, y = v / span
        self.image_axes = np.array([[x, y], [y, -x]])  # 原图的 y 轴向下
        self.center = (np.asarray(size, dtype=float) - 1) / 2
        self.forward = None

    def solve(self, pixel, axis, length):
        """针孔近似，主点取整幅图中心。先沿视线求白点水平投影，再减去笔杆水平分量。"""
        if self.forward is None or not 0 < length < self.height:
            return None
        u = np.asarray(axis, dtype=float)
        if not np.isfinite(u).all() or not 0.15 < u[2] <= 1.00001:
            return None
        depth_ratio = 1 - length * u[2] / self.height
        marker = (np.asarray(pixel) - self.center) * depth_ratio
        # A 是纸面刻度，不能对 A 或 A 到白点的差直接作高度缩放。
        projected = (marker - (self.a - self.center)) @ self.image_axes * self.scale
        x, y = self.forward
        shaft = length * (u[:2] @ np.array([[x, -y], [y, x]]))
        tip = projected - shaft
        return tip if np.isfinite(tip).all() else None


class FlatAlignment:
    """笔尖朝 A，笔尾白点朝 B。只采集连续、近水平的静止 IMU 样本。"""

    def __init__(self):
        self.clear("请将毛笔平放，保持静止")

    def clear(self, hint):
        self.start = self.last = None
        self.progress = 0
        self.vectors = []
        self.hint = hint

    def add(self, stamp, sample, attitude):
        if self.last is not None:
            if stamp <= self.last:
                return
            if stamp - self.last > 0.15:
                self.clear("采样中断，请继续放稳")
        u = -rotation(attitude.q)[:, 1]
        if not np.isfinite(u).all() or abs(u[2]) > sin(math.radians(6)):
            self.clear("笔杆未水平，请沿直尺平放")
            return
        if not (
            np.linalg.norm(sample.gyro - attitude.bias) < 4
            and 0.90 < np.linalg.norm(sample.accel) < 1.10
        ):
            self.clear("检测到移动，放稳后自动重计")
            return
        v = u[:2] / np.linalg.norm(u[:2])
        if self.start is None:
            self.start = stamp
        elif v @ self.vectors[0] < cos(math.radians(1.0)):
            self.clear("方向仍在变化，请保持静止")
            return
        self.last = stamp
        self.vectors.append(v)
        self.progress = int(100 * min(1, (stamp - self.start) / 2, len(self.vectors) / 30))
        self.hint = f"平放采集中   {self.progress}%    请勿移动"
        if self.progress >= 100:
            mean = np.mean(self.vectors, axis=0)
            return mean / np.linalg.norm(mean)


# %% 11c  自由移动对时。只保留短时的数字序列，不保存画面。
def motion_delay(frames, imu, length, height):
    """比较笔尾的实测移动与 IMU 预测移动。返回读完画面相对 IMU 的延迟（秒）及相关度。

    IMU 与白点在同一根笔杆上。白点位置 = IMU 位置 + 未知臂长 × 笔杆单位向量。
    对加速度二次积分仅用于短时对时，不拿积分位置代替白点定位。
    """
    low, high = TIP_DELAY_RANGE
    if len(frames) < 44 or len(imu) < 90:
        raise ValueError("保持白点可见，继续变速平移")
    if not np.isfinite(frames).all() or not np.isfinite(imu).all():
        raise ValueError("等待连续有效的传感器数据")
    t = imu[:, 0]
    cam_t = frames[:, 0]
    dt = np.diff(t)
    if (
        not ((dt > 0) & (dt <= TIP_MAX_BRACKET)).all()
        or not ((np.diff(cam_t) > 0) & (np.diff(cam_t) < 0.14)).all()
    ):
        raise ValueError("中途有丢帧，请保持白点在画面内")
    start = max(cam_t[0], t[0] + high)
    end = min(cam_t[-1], t[-1] + low)
    if end - start < 2.65:
        raise ValueError("保持白点可见，继续变速平移")
    if np.max(np.ptp(frames[:, 1:], axis=0)) * (1 - length / height) < 12:
        raise ValueError("移动太少，沿纸面来回平移几厘米")
    # 所有候选共用完全相同的画面区间。积分使用 IMU 的实际时间间隔。
    grid = np.arange(start, end, 0.02)
    camera = np.column_stack([np.interp(grid, cam_t, col) for col in frames[:, 1:].T])

    def integral(v):
        avg = (v[1:] + v[:-1]) * 0.5
        return np.vstack((np.zeros((1, 2)), np.cumsum(avg * dt[:, None], axis=0)))

    translation = integral(integral(imu[:, 1:3] - imu[:, 1:3].mean(0)))

    # 对称的两种跨度取二阶差分，消去未知初速度、位置、重力偏置和缓慢漂移。
    def band(a):
        mid = a[:, 15:-15]
        short = a[:, 9:-21] + a[:, 21:-9] - 2 * mid
        long = a[:, :-30] + a[:, 30:] - 2 * mid
        return short - (0.12 / 0.30) ** 2 * long

    def scores(delays):
        q = grid[None, :] - delays[:, None]
        travel = np.stack([np.interp(q, t, c) for c in translation.T], axis=-1)
        axis = np.stack([np.interp(q, t, c) for c in imu[:, 3:6].T], axis=-1)
        observed = band(camera[None, :, :] * (1 - length / height * axis[:, :, 2:3]))
        trans, turn = band(travel), band(axis[:, :, :2])

        def dot2(a, b):
            return np.einsum("ijk,ijk->i", a, b)

        # IMU 在笔杆上的确切安装距离可以未知，不用固定笔尖。
        arm = np.clip(dot2(observed - trans, turn) / (dot2(turn, turn) + 1e-7), 0, length)
        predicted = trans + turn * arm[:, None, None]

        def match(section):
            x, y = observed[:, section], predicted[:, section]
            return 2 * dot2(x, y) / (dot2(x, x) + dot2(y, y) + 1e-6)

        middle = observed.shape[1] // 2
        strength = np.sqrt(dot2(observed, observed) / observed.shape[1])
        return match(slice(None)), match(slice(middle)), match(slice(middle, None)), strength

    # 先粗搜，只有清晰的峰才做毫秒级细搜，拒绝重复节奏形成的多解。
    delays = np.linspace(low, high, 151)
    score, first, second, energy = scores(delays)
    i = int(np.argmax(score))
    best = delays[i]
    if energy[i] < 1.6:
        raise ValueError("动作偏慢，试试快速平移后停顿")
    if score[i] < 0.82 or min(first[i], second[i]) < 0.70:
        raise ValueError("保持笔杆近竖直，在纸面上方快速来回移动")
    if best - low < 0.015 or high - best < 0.015:
        raise ValueError("延迟接近搜索边界，请检查相机帧率")
    if score[i] - np.max(score[np.abs(delays - best) > 0.10]) < 0.075:
        raise ValueError("节奏重复，换个速度再平移几次")
    if max(abs(delays[int(np.argmax(part))] - best) for part in (first, second)) > 0.026:
        raise ValueError("两段时差还不一致，请再交替快慢移动")
    fine = best + np.arange(-6, 7) * 0.001
    refined = scores(fine)[0]
    j = int(np.argmax(refined))
    return float(fine[j]), float(refined[j])


def advance_gyro(q, rate, dt):
    """按设备采样间隔积分一个陀螺仪样本，rate 为笔杆坐标系角速度（°/s）。"""
    omega = np.radians(rate)
    amount = np.linalg.norm(omega)
    if amount < 1e-10:
        return q.copy()
    half = amount * dt * 0.5
    result = multiply(q, np.r_[cos(half), omega * (sin(half) / amount)])
    return result / np.linalg.norm(result)


class MotionSync:
    """只处理同一次直尺和 IMU 对齐后的数据。后台线程永远不接触 Qt 和实时容器。"""

    def __init__(self, ruler, length):
        self.ruler = ruler
        self.length = length
        self.imu = deque(maxlen=2200)
        self.frames = deque(maxlen=650)
        self.reset()

    def reset(self):
        self.imu.clear()
        self.frames.clear()
        self.job = None
        self.trial = None
        self.last_fit = -math.inf
        self.message = "白点入镜，握笔近竖直，快慢交替平移"
        self.q = None

    def motion(self, stamp, s, attitude):
        if self.imu:
            dt = stamp - self.imu[-1][0]
            if dt <= 0:
                return
            if dt > TIP_MAX_BRACKET:
                self.reset()
        if self.q is None:
            self.q = np.asarray(attitude.q, dtype=float).copy()
        else:
            # 快速运动按陀螺仪传播，缓慢拉回姿态参考，防止长时间待测时累计漂移。
            self.q = advance_gyro(self.q, SENSOR_TO_BOARD @ (s.gyro - attitude.bias), dt)
            ref = attitude.q if self.q @ attitude.q >= 0 else -attitude.q
            self.q += (1 - math.exp(-dt / 12)) * (ref - self.q)
            self.q /= np.linalg.norm(self.q)
        rot = rotation(self.q)
        u = -rot[:, 1]
        acc = rot @ (SENSOR_TO_BOARD @ s.accel)
        x, y = self.ruler.forward
        axes = np.array([[x, -y], [y, x]])
        self.imu.append((stamp, *(acc[:2] @ axes * 9806.65), *(u[:2] @ axes), u[2]))
        while self.imu and stamp - self.imu[0][0] > 9:
            self.imu.popleft()

    def offer(self, stamp, px):
        if self.frames:
            dt = stamp - self.frames[-1][0]
            if dt <= 0:
                return
            if dt >= 0.14:
                self.reset()
        v = (np.asarray(px) - self.ruler.center) @ self.ruler.image_axes * self.ruler.scale
        self.frames.append((stamp, *v))
        while self.frames and stamp - self.frames[0][0] > 9:
            self.frames.popleft()

    def check(self):
        if self.job is not None:
            if self.job.empty():
                return
            result = self.job.get()
            self.job = None
            if isinstance(result, str):
                self.message = result
                self.trial = None
            else:
                dt, score = result
                if self.trial is not None and abs(self.trial - dt) <= 0.014:
                    return 0.5 * (self.trial + dt), score
                self.trial = dt
                self.message = f"候选 {dt * 1000:+.0f} ms，继续平移以复核"
        if not self.frames or not self.imu or len(self.frames) < 44:
            return
        end = self.frames[-1][0]
        if end - self.last_fit < 0.90 or end - max(self.frames[0][0], self.imu[0][0]) < 3.6:
            return
        self.last_fit = end
        self.job = out = SimpleQueue()
        args = np.array(self.frames), np.array(self.imu), self.length, self.ruler.height

        def estimate():
            try:
                out.put(motion_delay(*args))
            except ValueError as exc:
                out.put(str(exc))
            except Exception as exc:
                out.put(f"对时计算中断（{type(exc).__name__}），请重试")

        Thread(target=estimate, daemon=True, name="PenScope-MotionSync").start()


class RulerTiming:
    """分开保存空间和时间标定。0 ms 是未测量时的读帧时间基准，不代表驱动无延迟。"""

    def __init__(self, locator):
        self.delay = 0.0
        self.source = ""
        self.note = ""
        self.path = None
        self.measuring = True
        self.reset_stream()
        path = locator.ruler_file()
        if path is None or not locator.pen_key or not getattr(locator.camera[0], "key", ""):
            return
        key = usb_token("sync-v1/" + path.stem + "/" + str(locator.pen_key))
        self.path = path.parent / f"sync-{key}.json"
        try:
            data = json.loads(self.path.read_text(encoding="utf-8"))
            if (
                not isinstance(data, dict)
                or data.get("id") != self.path.stem
                or data.get("version") != 1
                or type(data.get("delay_ms")) not in (int, float)
            ):
                raise ValueError
            delay = data["delay_ms"] * 0.001
            if not TIP_DELAY_RANGE[0] <= delay <= TIP_DELAY_RANGE[1]:
                raise ValueError
        except FileNotFoundError:
            return
        except (OSError, ValueError, TypeError, OverflowError):
            self.note = "同步记录无效，等待重新测量"
            return
        self.delay = delay
        self.source = "已复用"
        self.measuring = False

    def reset_stream(self):
        self.previous = None
        self.writing_q = None
        self.motion = None
        self.proposal = None
        self.last_when = -math.inf
        self.not_before = -math.inf
        self.frame_time = None
        self.last_observation = -math.inf
        self.ink_after = -math.inf
        self.waiting = False
        self.paired = 0
        self.skipped = 0

    def writing_pose(self, s, attitude, dt):
        """保留陀螺仪的快速转动，只对重力校正项作低通，避免平移被误当成笔杆倾角。"""
        ref = attitude.q
        if dt <= 0:
            return ref
        if self.writing_q is None or dt > TIP_MAX_BRACKET or not hasattr(attitude, "sensor_to_body"):
            self.writing_q = np.asarray(ref, dtype=float).copy()
        else:
            pred = advance_gyro(self.writing_q, attitude.sensor_to_body @ (s.gyro - attitude.bias), dt)
            # 最短弧归一化混合。1 秒的时间常数仅作用于校正残差，角速度本身无滑动平均。
            if pred @ ref < 0:
                ref = -ref
            adjusted = pred + (1 - math.exp(-dt)) * (ref - pred)
            self.writing_q = adjusted / np.linalg.norm(adjusted)
        return self.writing_q

    def set_measuring(self, enabled):
        self.measuring = enabled
        self.motion = self.proposal = None
        self.note = "" if enabled else "已停止测量，当前补偿保持不变"

    def save(self):
        if self.path is None:
            self.note = "缺少设备唯一标识，仅本次生效"
            return
        tmp = None
        try:
            self.path.parent.mkdir(parents=True, exist_ok=True)
            data = dict(
                version=1,
                id=self.path.stem,
                delay_ms=round(self.delay * 1000, 3),
                method=self.source,
                saved=datetime.now().isoformat(timespec="seconds"),
            )
            with NamedTemporaryFile("w", encoding="utf-8", dir=self.path.parent, delete=False) as f:
                tmp = Path(f.name)
                json.dump(data, f, indent=2, ensure_ascii=False, allow_nan=False)
            os.replace(tmp, self.path)
            self.note = "已保存，下次同一笔和相机档位自动复用"
        except OSError:
            self.note = "写入失败，仅本次连接可用"
        finally:
            if tmp is not None:
                try:
                    tmp.unlink(missing_ok=True)
                except OSError:
                    pass

    def label(self):
        if not self.source:
            return "自动测时差" if self.measuring else "读帧对时"
        return f"同步 {self.delay * 1000:+.1f} ms"


class TipLocator:
    """主线程维护时钟、校准状态、原点和轨迹。后台只拟合一次采集的数组副本。"""

    def __init__(self, prefs):
        self.prefs = prefs
        self.demo_map = TipCalibration(
            DEMO_LENGTH,
            DEMO_HEIGHT,
            np.array([480, 270]),
            np.diag([164.0, -164.0]),
            np.array([0.0, -83.0]),
            0.0,
            0.0,
            0,
        )
        self.axes = np.diag([1.0, -1.0])
        self.reset()

    def reset(self):
        self.timeline = ImuTimeline()
        self.contacts = BxyContacts()
        self.pressures = PressureHistory()
        self.camera = None
        self.pen_key = self.saved_matrix = None
        self.ruler = None
        self.resume_ruler = None
        self.ruler_note = ""
        self.show_paper = True
        self.sync = RulerTiming(self)
        self.last_hit = -math.inf
        self.imu_good = False
        self.invalidate()

    @property
    def static(self):
        return isinstance(self.calibration, RulerMap)

    @property
    def paper_mode(self):
        return self.static and self.show_paper

    def ruler_file(self):
        if not self.camera or not hasattr(self.prefs, "path"):
            return None
        stream, size, _ = self.camera
        key = getattr(stream, "key", "")
        if not key:
            index = getattr(stream, "source", None)
            if not isinstance(index, int):
                return None
            key = f"index-{index}"
        mode = getattr(stream, "mode", CaptureMode())
        identity = ["ruler-v1", key, size, mode.size, mode.fps]
        token = usb_token(json.dumps(identity, separators=(",", ":")))
        return self.prefs.path.parent / f"ruler-{token}.json"

    def load_ruler(self):
        self.ruler = None
        self.ruler_note = ""
        path = self.ruler_file()
        if path is None or not path.is_file():
            return
        try:
            data = json.loads(path.read_text(encoding="utf-8"))
            if not isinstance(data, dict) or data.get("id") != path.stem or data.get("version") != 1:
                raise ValueError
            if data["height_mm"] != self.prefs.tip_size[1]:
                self.ruler_note = "相机高度已变，请重新取两点"
                return
            self.ruler = RulerMap(
                self.camera[1], data["A"], data["B"], data["distance_mm"], data["height_mm"]
            )
            # 重力只能恢复倾角。旧航向留档，绝不直接套到新初始化的 IMU 上。
            self.ruler_note = "已恢复直尺，需本次平放对齐"
            if not getattr(self.camera[0], "key", ""):
                self.ruler_note = "按相机编号恢复，请确认镜头未变"
        except (OSError, ValueError, TypeError, KeyError, OverflowError):
            self.ruler_note = "直尺记录无效，请重新取两点"

    def store_ruler(self):
        path = self.ruler_file()
        if path is None:
            self.ruler_note = "无法识别相机，仅本次可用"
            return
        r = self.ruler
        tmp = None
        try:
            data = dict(
                version=1,
                id=path.stem,
                size=list(r.size),
                A=r.a.tolist(),
                B=r.b.tolist(),
                distance_mm=r.distance,
                height_mm=r.height,
                length_mm=self.prefs.tip_size[0],
                heading_xy=None if r.forward is None else r.forward.tolist(),
                saved=datetime.now().isoformat(timespec="seconds"),
            )
            path.parent.mkdir(parents=True, exist_ok=True)
            with NamedTemporaryFile("w", encoding="utf-8", dir=path.parent, delete=False) as f:
                tmp = Path(f.name)
                json.dump(data, f, indent=2, allow_nan=False)
            os.replace(tmp, path)
            self.ruler_note = "直尺和对齐方向已保存" if r.forward is not None else "直尺已保存"
            if not getattr(self.camera[0], "key", ""):
                self.ruler_note += " · 按相机编号"
        except (OSError, ValueError, TypeError):
            self.ruler_note = "写入失败，仅本次可用"
        finally:
            if tmp is not None:
                try:
                    tmp.unlink(missing_ok=True)
                except OSError:
                    pass

    def install_ruler(self, r, length):
        if (
            not self.camera
            or r.size != self.camera[1]
            or self.sweep is not None
            or not 0 < length < r.height
        ):
            return False
        self.invalidate()
        self.show_paper = True
        self.ruler = r
        self.prefs.tip_size = (length, r.height)
        self.prefs.save()
        self.load_profile()
        self.store_ruler()
        return True

    def align_ready(self, now):
        if self.ruler is None or self.camera is None:
            return "请先完成直尺两点标定"
        if not self.imu_good or now - self.timeline.arrival > 0.20:
            return "等待有效 IMU"
        return ""

    def start_flat(self, now):
        if self.sweep is not None or self.align_ready(now) or self.flat is not None:
            return
        self.flat = FlatAlignment()
        self.drop(self.flat.hint)
        self.pending.clear()

    def finish_flat(self, forward, now):
        self.invalidate()
        self.ruler.forward = forward
        self.calibration = self.ruler
        self.set_origin(now)
        self.store_ruler()

    def set_delay(self, delay, source, now):
        """切换时差不清空已写笔画、几何或原点，也不重放已用过的图像或 IMU。"""
        if not self.static or not TIP_DELAY_RANGE[0] <= delay <= TIP_DELAY_RANGE[1]:
            return
        sync = self.sync
        sync.delay = float(delay)
        sync.source = source
        sync.measuring = False
        sync.motion = sync.proposal = None
        sync.not_before = max(sync.not_before, sync.last_when)
        sync.waiting = False
        sync.frame_time = None
        sync.paired = sync.skipped = 0
        sync.last_observation = max(sync.last_observation, now)
        self.pending.clear()
        self.drop("补偿已更新，等待下一帧")
        sync.save()

    def sync_progress(self, now):
        sync = self.sync
        if not sync.measuring:
            return
        if sync.proposal is None and sync.motion is not None:
            sync.proposal = sync.motion.check()
        if sync.proposal is not None:
            # 自动测量通过也不改动正在画的这一笔。需要画面时刻和最新压力都已经提笔。
            latest = self.pressures.samples
            if self.stroke_id is None and (not latest or latest[-1][1] is None):
                delay, score = sync.proposal
                self.set_delay(delay, "自动测量", now)

    def update_ruler(self, now):
        """把每帧的采集时刻映射到 IMU 时间轴。只用相邻有效姿态，不外推或补用最新读数。"""
        self.axes = np.eye(2)
        sync = self.sync
        problem = self.align_ready(now)
        if not problem and now - self.last_hit > TIP_MAX_AGE:
            problem = "等待白点锁定"
        if problem:
            self.pending.clear()
            self.drop(problem)
            sync.waiting = False
            job = sync.motion
            if not self.imu_good or (job is not None and job.frames and now - job.frames[-1][0] >= 0.14):
                sync.motion = sync.proposal = None
            return
        timeline = self.timeline
        sync.waiting = False
        while self.pending:
            received, px = self.pending[0]
            when = received - sync.delay
            if now - received > TIP_MAX_AGE or when <= max(sync.not_before, sync.last_when):
                self.pending.popleft()
                sync.skipped += 1
                self.drop("等待新的同步帧")
                continue
            # USB 可能比这幅图晚到一个或几个采样周期。保留顺序，下一轮再拿插值右端点。
            if not timeline.samples or when > timeline.samples[-1][0] + 1e-8:
                if now - received < max(0.0, -sync.delay) + 0.085:
                    sync.waiting = True
                    if self.cursor_xy is None:
                        self.status = "等待对应的 IMU 样本"
                    break
                self.pending.popleft()
                sync.skipped += 1
                self.drop("IMU 样本延迟，已断笔")
                continue
            self.pending.popleft()
            # 只吸收浮点舍入误差，毫秒级缺口不沿用最后姿态。
            when = min(when, timeline.samples[-1][0])
            axis = timeline.axis_at(when)
            if axis is None or not np.isfinite(axis).all():
                sync.skipped += 1
                self.drop("姿态缺帧，已断笔")
                continue
            point = self.ruler.solve(px, axis, self.prefs.tip_size[0])
            if point is None:
                self.drop("请让笔尖朝下轻触纸面")
                continue
            if when < self.armed_at:
                continue
            if when - sync.last_when > 0.105:
                self.break_stroke()
                self.previous_tip = None
            sync.last_when = when
            sync.frame_time = now - when
            sync.paired += 1
            self.record(point, received, when)
            if self.readings and received - self.readings[-1][0] > 0.2:
                self.readings.clear()
            self.readings.append((received, point))
            while self.readings and received - self.readings[0][0] > 0.5:
                self.readings.popleft()
            self.paper_xy = point
            if self.paper_mode:
                spread = self.xy_spread()
                self.status = (
                    "定位中" if spread is None else "移动中" if spread > 2 else f"波动 {spread:.1f} mm"
                )
        self.sync_progress(now)

    def ruler_observation(self, received, hit):
        sync = self.sync
        if received <= sync.last_observation:
            return
        sync.last_observation = received
        if hit is None:
            self.last_hit = -math.inf
            self.pending.clear()
            self.drop("等待白点锁定")
            # 写字板立即断笔。对时允许偶发漏检，较长间断由 offer 和 update_ruler 重置。
            return
        if hit.source in ("dot-learn", "dot-auto"):
            self.pending.clear()
            self.drop("重新锁定白点")
            if hit.source == "dot-learn":
                sync.motion = sync.proposal = None
            sync.not_before = max(sync.not_before, received - sync.delay - 0.000001)
        self.last_hit = received
        if self.imu_good and self.flat is None:
            self.pending.append((received, hit.center))
            if sync.measuring and sync.proposal is None:
                if sync.motion is None:
                    sync.motion = MotionSync(self.ruler, self.prefs.tip_size[0])
                sync.motion.offer(received, hit.center)

    def xy_spread(self):
        """约半秒内相对均值的最大距离，仅反映短期波动，并非绝对误差。"""
        if len(self.readings) < 4 or self.readings[-1][0] - self.readings[0][0] < 0.30:
            return None
        points = np.array([v for _, v in self.readings])
        return float(np.max(np.linalg.norm(points - np.mean(points, axis=0), axis=1)))

    def invalidate(self, reason=""):
        self.sync.reset_stream()
        self.flat = self.paper_xy = None
        self.readings = deque(maxlen=125)
        self.calibration = None
        self.started = self.work = None
        self.feedback = reason
        self.sweep = self.return_to = None
        self.profile_note = ""
        self.completed = (0, 0, 0, 0)
        self.pending = deque(maxlen=48)
        self.demo = False
        self.trail = []
        self.cursor_xy = self.stroke_id = None
        self.set_origin()
        self.status = reason or "等待相机和 IMU"

    @property
    def busy(self):
        return self.started is not None or self.work is not None

    @property
    def xy(self):
        """直尺模式沿 A→B，模拟和摆动模式按预览方向。缺测时返回 None。"""
        if self.paper_mode:
            return self.paper_xy
        return (
            None if self.point is None or self.origin is None else (self.point - self.origin) @ self.axes
        )

    def set_origin(self, after=None):
        """清除本轮坐标，待实际落笔再定原点。排除校准期间及重设之前的帧。"""
        self.origin = None
        self.origin_time = None
        self.armed_at = -math.inf if after is None else after
        self.wait_lift = bool(
            after is not None and self.contacts.history and self.contacts.history[-1][1] is True
        )
        self.point = self.previous_tip = None
        self.last_point = -math.inf
        self.pending.clear()
        self.cursor_xy = None
        self.clear_ink()
        self.status = self.wait_message()

    def wait_message(self):
        if self.contacts.baseline is None:
            return "请先点击笔头归零"
        if self.wait_lift:
            return "请先提笔，再落笔"
        return f"等待定零 · BXY > {TIP_CONTACT_UT:g} µT"

    def clear_ink(self):
        self.trail = []
        self.stroke_id = None
        self.held_stroke = None
        self.sync.previous = None

    def rearm(self, stamp):
        """按住笔时重设原点，等这一次提笔再开始新的笔画。"""
        self.set_origin(stamp)
        pressure, stroke = self.pressures.at(stamp)
        if pressure is not None:
            self.held_stroke = stroke

    def break_stroke(self):
        self.stroke_id = None
        if self.trail and self.trail[-1] is not None:
            self.trail.append(None)

    def drop(self, message):
        self.paper_xy = self.cursor_xy = None
        self.sync.previous = None
        self.readings.clear()
        self.point = self.previous_tip = None
        self.status = message
        self.break_stroke()

    def fill_pressure_edges(self, point, when, stroke):
        """两张有效图像之间若有短按或提笔，用真实压力样本补上落墨边界。仅在短区间内插值。"""
        previous = self.sync.previous
        if previous is None or not 0 < when - previous[0] <= 0.080:
            return
        start, p0 = previous
        history = self.pressures.samples
        i = bisect.bisect_right(history, start + 1e-8, key=lambda item: item[0])
        while i < len(history):
            ts, load, sid = history[i]
            if ts >= when - 1e-8:
                break
            if load is not None and sid != self.held_stroke:
                # 只添加起、止和跨帧短笔画。两端同属一笔时按相机实测位置连线。
                if sid != self.stroke_id or (
                    sid != stroke and (i + 1 == len(history) or history[i + 1][2] != sid)
                ):
                    if sid != self.stroke_id:
                        self.break_stroke()
                    xy = p0 + (point - p0) * ((ts - start) / (when - start))
                    self.stroke_id = sid
                    self.trail.append((float(xy[0]), float(xy[1]), float(load)))
            i += 1

    def record(self, point, stamp, when):
        """光标跟随有效坐标。BXY 定零和压力落墨独立，切换原点不会平移纸上的墨迹。"""
        if when < self.armed_at:
            return
        if not 0 < stamp - self.last_point < 0.20:
            self.drop("")
        self.last_point = stamp
        self.cursor_xy = point
        pressure, stroke = self.pressures.at(when)
        if self.static:
            if when < self.sync.ink_after:
                pressure = stroke = None
            else:
                self.fill_pressure_edges(point, when, stroke if pressure is not None else None)
                self.sync.previous = (when, point)
        if self.held_stroke is not None:
            if self.held_stroke == stroke:
                pressure = None
            else:
                self.held_stroke = None
        if pressure is None or stroke != self.stroke_id:
            self.break_stroke()
        if pressure is not None:
            self.stroke_id = stroke
            self.trail.append((float(point[0]), float(point[1]), float(pressure)))
        # BXY 只用来建立数值原点。未达到定零门限也可看光标并书写。
        down, changed, last_up = self.contacts.at(when)
        previous = self.previous_tip
        self.previous_tip = (when, point) if down is not None else None
        if self.origin is None and self.demo and self.armed_at == -math.inf:
            self.origin = point.copy()
            self.origin_time = when
        if self.origin is None and down is not None:
            crossing = None
            if previous and 0 < when - previous[0] <= 0.10:
                crossing = self.contacts.first_touch(previous[0], when, self.armed_at, self.wait_lift)
            if last_up >= self.armed_at:
                self.wait_lift = False
            if crossing is not None:
                t0, p0 = previous
                self.origin = p0 + (point - p0) * ((crossing - t0) / (when - t0))
                self.origin_time = crossing
            elif down:
                if changed < self.armed_at or when - changed > 0.10:
                    self.wait_lift = True
                elif not self.wait_lift:
                    self.origin = point.copy()
                    self.origin_time = when
        self.point = point
        if self.origin is None:
            self.status = self.wait_message()
        else:
            self.status = (
                "模拟"
                if self.demo
                else self.sync.label()
                if self.static
                else f"时差 {self.calibration.lag * 1000:+.0f} ms"
            )

    def sample(self, s, now, attitude):
        """只接收实时 USB。姿态失效时不以旧读数补点。"""
        line = self.timeline
        t = s.imu_t if s.imu_t is not None else s.t
        if line.samples and (
            t < line.device_time
            or t - line.device_time > 0.20
            # 主机界面偶尔阻塞，但连续的设备时间仍能保持姿态积分。
            or (now - line.arrival > 0.30 and not (self.static or self.resume_ruler is not None))
        ):
            if self.ruler is not None:
                self.ruler.forward = None
                self.ruler_note = "IMU 中断，请重新平放对齐"
            self.resume_ruler = None
            self.invalidate("IMU 中断，请重新校准或复核")
            self.timeline = line = ImuTimeline()
            self.contacts = BxyContacts()
            self.pressures = PressureHistory()
        self.imu_good = s.imu_ok and attitude.initialized and abs(t - s.t) <= 0.2
        if not self.imu_good:
            self.pending.clear()
            self.drop("等待有效 IMU")
            if self.static:
                self.sync.not_before = now
                self.sync.writing_q = None
                self.sync.motion = self.sync.proposal = None
            if self.flat is not None:
                self.flat.clear("等待有效 IMU")
            return
        last = line.device_time
        pose = (
            self.sync.writing_pose(s, attitude, t - last)
            if self.static and self.flat is None
            else attitude.q
        )
        line.append(s, now, pose)
        if (
            self.static
            and self.sync.motion is not None
            and self.sync.proposal is None
            and line.device_time > last
        ):
            self.sync.motion.motion(line.samples[-1][0], s, attitude)
        if self.flat is not None and line.device_time > last:
            forward = self.flat.add(t, s, attitude)
            if forward is not None:
                self.finish_flat(forward, now)

    def video(self, window, panel, frame):
        # 相同取流会话短暂迟帧只断线，不抹掉几何、原点和时间差。真正重开后检查会话与规格。
        if (
            frame is None
            and self.camera
            and panel.stream is not None
            and self.camera[0] is panel.stream
            and window.mode == "usb"
        ):
            self.last_hit = -math.inf
            self.pending.clear()
            self.drop("等待相机恢复")
            return
        source = frame.source if frame else None
        camera = None
        if source == "camera" and window.mode == "usb":
            h, w = frame.image.shape[:2]
            camera = (panel.stream, (w, h), getattr(panel.stream, "attempts", 1))
        demo = source == "demo" and window.mode == "demo"
        if camera != self.camera or demo != self.demo:
            # 仅相机重开且 IMU 姿态参考连续时，同一具名镜头同一档位可恢复当前方向。
            if self.static and getattr(self.camera[0], "key", ""):
                file = self.ruler_file()
                if file is not None:
                    self.resume_ruler = (file, self.ruler, self.ruler_note)
            changed = self.sweep is not None or self.calibration is not None
            self.invalidate("相机已改变，请重新校准或复核" if changed else "")
            self.camera = camera
            self.pen_key = getattr(window, "device_key", None) if camera else None
            self.sync = RulerTiming(self)
            if (
                camera
                and self.resume_ruler is not None
                and self.ruler_file() == self.resume_ruler[0]
                and self.prefs.tip_size[1] == self.resume_ruler[1].height
            ):
                _, self.ruler, self.ruler_note = self.resume_ruler
                self.calibration = self.ruler
                self.set_origin(frame.received - self.sync.delay)
            else:
                self.load_ruler()
            if camera or demo:
                self.resume_ruler = None
            self.load_profile()
            self.demo = demo
            self.last_hit = -math.inf
        if camera and self.static and frame is not None:
            # 预览只画最新图，但检测线程在两次界面刷新之间产出的白点都可以参与书写。
            if isinstance(panel.stream, VisionStream):
                for stamp, size, hit in panel.stream.take_marks(frame.received):
                    if size == camera[1]:
                        self.ruler_observation(stamp, hit)
            if frame.phase != "processing" or frame.hit:
                self.ruler_observation(frame.received, frame.hit)
            return
        if not frame or frame.hit is None or (not camera and not demo):
            self.last_hit = -math.inf
            self.pending.clear()
            if source == "video" or window.mode == "replay":
                self.drop("回放无同步数据")
            elif source == "camera" and window.mode != "usb":
                self.drop("请切换至 USB 实时")
            else:
                self.drop("等待白点锁定" if frame else "等待相机")
            return
        if demo:
            axis = -window.scene.pose[:, 1]
            if not window.scene.active or axis[2] <= 0:
                self.drop("等待模拟姿态")
            else:
                self.record(self.demo_map.solve(frame.hit.center, axis), window.last.t, window.last.t)
            return
        if frame.received <= self.last_hit:
            return
        if frame.hit.source in ("dot-learn", "dot-auto") and self.calibration is not None:
            self.pending.clear()
            self.drop("重新锁定白点")
        self.last_hit = frame.received
        if self.started is not None and frame.received >= self.started:
            self.sweep.offer(frame)
        elif self.calibration is not None and self.imu_good:
            self.pending.append((frame.received, frame.hit.center))

    def readiness(self, now):
        if self.camera is None:
            return "请打开实时相机"
        if not self.imu_good or now - self.timeline.arrival > 0.20:
            return "等待有效 IMU"
        if now - self.last_hit > TIP_MAX_AGE:
            return "等待白点锁定"
        if len(self.timeline.samples) < 20:
            return "正在对齐设备时钟"
        return ""

    def profile(self):
        """借用相同笔、相机、采集档位和物理尺寸的空间尺度。永不复用原点、方向或延时。"""
        if not self.camera or not self.pen_key or not hasattr(self.prefs, "path"):
            return None
        stream, size, _ = self.camera
        key = getattr(stream, "key", "")
        if not key:
            return None
        mode = stream.mode
        identity = [
            "pivot-v1",
            self.pen_key,
            key,
            list(map(int, size)),
            mode.size,
            mode.fps,
            list(map(float, self.prefs.tip_size)),
        ]
        token = usb_token(json.dumps(identity, separators=(",", ":")))
        return self.prefs.path.parent / f"pivot-{token}.json", token

    def load_profile(self):
        self.saved_matrix = None
        location = self.profile()
        if location is None:
            return
        path, key = location
        try:
            data = json.loads(path.read_text(encoding="utf-8"))
            if not isinstance(data, dict) or data.get("key") != key:
                return
            matrix = np.asarray(data.get("matrix"), dtype=float)
            if matrix.shape != (2, 2) or not np.isfinite(matrix).all() or abs(matrix).max() > 1e6:
                return
            scale = np.linalg.svd(matrix, compute_uv=False)
            if scale[1] >= 12 and scale[0] <= 1.50 * scale[1]:
                self.saved_matrix = matrix
        except (OSError, ValueError, TypeError, OverflowError, np.linalg.LinAlgError):
            return

    def store_profile(self):
        location = self.profile()
        if location is None:
            return "本次连接可用"
        path, key = location
        tmp = None
        try:
            path.parent.mkdir(parents=True, exist_ok=True)
            with NamedTemporaryFile("w", encoding="utf-8", dir=path.parent, delete=False) as f:
                tmp = Path(f.name)
                json.dump(dict(key=key, matrix=self.calibration.matrix.tolist()), f, allow_nan=False)
            os.replace(tmp, path)
            self.saved_matrix = self.calibration.matrix.copy()
            return "比例已保存，下次可快速复核"
        except (OSError, ValueError):
            return "保存失败，仅本次连接可用"
        finally:
            if tmp is not None and tmp.exists():
                try:
                    tmp.unlink()
                except OSError:
                    pass

    def begin(self, now, quick=False):
        if self.flat is not None or self.busy or self.readiness(now) or not self.prefs.tip_size:
            return False
        if quick and self.saved_matrix is None:
            return False
        previous = (self.calibration, self.profile_note, self.completed)
        self.invalidate()
        self.return_to = previous
        self.started = now
        self.sweep = PivotSweep(
            self.prefs.tip_size, self.camera[1], self.saved_matrix if quick else None
        )
        return True

    def pause_sweep(self):
        """窗口收起时停止接收新点。已入队的图像仍可配对，已提交的校验仍可完成。"""
        if self.sweep is not None:
            self.started = None
            self.sweep.pointer = None

    def resume_sweep(self, now):
        if self.sweep is not None and not self.busy and not self.readiness(now):
            self.started = now
            self.sweep.freeze = 0
            self.sweep.last_motion = None

    def cancel_sweep(self):
        if self.sweep is None:
            return
        old, note, levels = self.return_to
        self.invalidate("已放弃本轮，未生成新标定")
        if old is not None:
            self.calibration = old
            self.profile_note = note
            self.completed = levels
            self.set_origin(time.perf_counter())

    def _fit(self, now):
        # 拟合在后台检查快照。仍可接收新样本，取消、重连或重置后丢弃过期结果。
        frames, poses, prior = self.sweep.snapshot(now)
        self.work = result = SimpleQueue()
        self.sweep.attempt_count += 1
        args = (*self.prefs.tip_size, self.camera[1], frames, poses, prior, self.sweep.attempt_count > 1)
        self.sweep.report = dict(
            attempt=self.sweep.attempt_count,
            mode="quick" if prior is not None else "full",
            frames=len(frames),
            span_s=round(float(np.ptp(frames[:, 0])), 3),
            search_ms=[round(v * 1000) for v in TIP_DELAY_RANGE],
        )

        def run():
            try:
                outcome = fit_sweep(*args)
            except (PivotTimingError, SideCoverageError) as exc:
                outcome = exc
            except (ValueError, np.linalg.LinAlgError, ArithmeticError) as exc:
                outcome = str(exc) or "校验数据异常，请补充一组变速往返"
            except Exception as exc:
                outcome = f"校验出错（{type(exc).__name__}），已保留本轮数据"
            result.put(outcome)

        Thread(target=run, daemon=True, name="PenScope-Pivot").start()

    def collect_sweep(self, now):
        sweep = self.sweep
        sweep.pair(self.timeline.samples)
        sweep.evaluate(now, self.axes)
        if self.work is not None and not self.work.empty():
            result = self.work.get()
            self.work = None
            valid = isinstance(result, TipCalibration)
            sweep.timing_issue = result if isinstance(result, PivotTimingError) else None
            if isinstance(result, SideCoverageError):
                sweep.retry = result.hint(self.axes, sweep.verifying_prior)
            elif not valid:
                sweep.retry = str(result)
            # 只为当前有效的采集保存摘要。取消或切换设备后，旧线程的结果已被弃用。
            path = getattr(self.prefs, "path", None)
            if path is not None:
                summary = sweep.report
                summary.update(
                    time=datetime.now().isoformat(timespec="seconds"),
                    passed=valid,
                    message="已通过" if valid else sweep.retry,
                )
                if valid:
                    summary.update(
                        used=result.count,
                        lag_ms=round(float(result.lag) * 1000),
                        pivot_p95_mm=round(float(result.residual), 3),
                    )
                elif sweep.timing_issue is not None:
                    summary.update(reason=result.kind, candidate_ms=round(float(result.delay) * 1000))
                save_pivot_diagnostic(path.parent, summary)
            if valid:
                self.calibration = result
                self.completed = tuple(sweep.levels)
                self.profile_note = "快速复核通过" if sweep.verifying_prior else self.store_profile()
                self.sweep = self.started = self.return_to = None
                self.feedback = ""
                self.set_origin(now)
                return
        # 校验只使用已经配对好的历史样本，白点刚好移出画面也可以按时完成。
        if self.work is None and sweep.ready_to_test(now):
            self._fit(now)
        if self.work is not None:
            self.status = "正在校验标定"
        elif self.started is None:
            self.status = "已暂停 · 点继续校准"
        elif sweep.retry and sweep.fit_kind():
            self.status = "校验待补充 · 进度保留"
        elif sweep.fit_kind():
            self.status = "方向已够 · 等待同步"
        else:
            self.status = self.readiness(now) or f"方向覆盖 {int((sweep.levels == 100).sum())}/4"

    def update(self, now, preview):
        # 存储使用完整原图方向。裁剪不动原点，预览顺时针旋转后再水平镜像。
        angle = preview.rotation // 90
        self.axes = np.linalg.matrix_power(np.array([[0.0, 1.0], [-1.0, 0.0]]), angle) @ np.diag(
            [-1.0 if preview.mirror else 1.0, -1.0]
        )
        if self.demo or self.camera is None:
            return
        if self.sweep is not None:
            self.collect_sweep(now)
            return
        if self.flat is not None:
            self.drop(self.align_ready(now) or self.flat.hint)
            self.pending.clear()
            return
        if self.static:
            self.update_ruler(now)
            return
        if self.calibration is None and self.ruler is not None:
            self.drop(self.align_ready(now) or "直尺就绪 · 请平放对齐")
            return
        if self.calibration is None and self.saved_matrix is None:
            self.drop("请先进行直尺标定")
            return
        problem = self.readiness(now)
        if problem:
            self.pending.clear()
            self.drop(problem)
            return
        if self.calibration is None:
            self.drop("请定位校准或快速复核" if self.saved_matrix is not None else "请先进行定位校准")
            return
        # 正延时回看 IMU 历史。负延时时排队等到后一个姿态到达，禁止外推。
        timeline = self.timeline
        model = self.calibration
        while self.pending:
            received, px = self.pending[0]
            when = received - model.lag
            if now - received > TIP_MAX_AGE:
                self.pending.popleft()
                self.drop("图像延迟过大")
                continue
            if when > timeline.samples[-1][0]:
                break
            self.pending.popleft()
            axis = timeline.axis_at(when)
            if axis is None or axis[2] <= 0.15:
                self.drop("姿态缺失或过低")
                continue
            self.record(model.solve(px, axis), received, when)
        if self.point is not None and now - self.last_point > TIP_MAX_AGE:
            self.drop("等待同步帧")


class DemoMarker:
    """根据同一帧笔杆姿态投影虚拟白点，再用 V3 检测和直笔尖模型反算。"""

    def __init__(self):
        self.base = np.empty((540, 960, 3), np.uint8)
        self.base[:] = (55, 41, 28)
        for i in range(-10, 11):
            x, y = 480 + 54 * i, 270 + 54 * i
            color = (76, 58, 40) if i % 5 == 0 else (65, 49, 33)
            cv2.line(self.base, (x, 0), (x, 539), color, 1, cv2.LINE_AA)
            cv2.line(self.base, (0, y), (959, y), color, 1, cv2.LINE_AA)
            for j in range(-5, 6):
                cv2.circle(self.base, (x, 270 + j * 54), 2, (83, 64, 44), -1)
        self.session = LegacyMarkerSession()
        self.last_t = -1

    def render(self, t, motion, pose):
        u = t * (2 * pi / PERIOD)
        ax, ay, az = pose[:, 1]
        tip = np.array([480.0, 187.0])
        if motion != 1:
            tip += [176 * sin(2 * u - 0.4), 62 * sin(4 * u)]
        c = np.array([480.0, 270.0])
        marker = c + (tip - c + np.array([-ax, ay]) * 164) / (1 + az * DEMO_LENGTH / DEMO_HEIGHT)
        offset = marker - tip
        center = tuple(map(round, tip + offset))
        foot = tuple(map(round, tip))
        image = self.base.copy()
        # 模拟俯视笔杆、笔箍和顶部哑光标记。这里的尺寸只用于像素跟踪演示。
        axis = offset / max(1.0, np.linalg.norm(offset))
        normal = np.array([-axis[1], axis[0]])

        def point(along, across=0):
            return tuple(map(round, tip + axis * along + normal * across))

        cv2.line(image, point(0, 9), point(np.linalg.norm(offset), 9), (39, 30, 21), 44, cv2.LINE_AA)
        for i in range(-19, 20):
            v = (1 - (i / 20) ** 2) ** 0.5 * (1 - abs(i + 5) / 60)
            bgr = tuple(round(c * v) for c in (115, 188, 247))
            cv2.line(image, point(20, i), tuple(map(round, center + normal * i)), bgr, 2, cv2.LINE_AA)
        for a, b, c in (
            (0, 20, (71, 93, 102)),
            (20, 45, (25, 24, 23)),
            (22, 24, (123, 193, 237)),
            (37, 40, (121, 183, 227)),
            (44, 46, (118, 197, 249)),
            (50, 53, (143, 168, 50)),
        ):
            pts = np.array([point(a, -18), point(a, 18), point(b, 18), point(b, -18)], np.int32)
            if not a:
                pts = np.array([foot, point(b, 18), point(b, -18)], np.int32)
            cv2.fillConvexPoly(image, pts, c, cv2.LINE_AA)
        angle = math.degrees(math.atan2(offset[1], offset[0])) + 90
        minor = max(0.54, abs(float(pose[2, 1])))
        plate = cv2.boxPoints((center, (80, 80 * minor), angle))
        cv2.fillConvexPoly(image, np.rint(plate).astype(np.int32), (12, 11, 10), cv2.LINE_AA)
        cv2.ellipse(
            image, center, (27, round(27 * minor)), angle, 0, 360, (246, 249, 249), -1, cv2.LINE_AA
        )
        f = VisionFrame("demo", round(t * 30), time.perf_counter(), image, 30.0)
        tracker = self.session.tracker
        reset = tracker is None or (
            not 0 < t - self.last_t < 0.2 and tracker.phase not in ("manual", "try_again")
        )
        self.last_t = t
        return self.session.process(f, command=(f, center, False) if reset else None)


# %% 12  BXY 平面、偏转罗盘和相对挤压

FG, DIM, FAINT = "#eef4fc", "#98a9bd", "#74859b"
MINT, BLUE, GOLD = "#57e3c3", "#80a8ff", "#ffb572"
AXES = (MINT, BLUE, GOLD)
PANEL, STROKE = "#131b26", "#283442"
LEFT = Qt.AlignVCenter | Qt.AlignLeft
RIGHT = Qt.AlignVCenter | Qt.AlignRight
CENTER = Qt.AlignCenter


@lru_cache(maxsize=200)
def font(size, bold=False, num=False):
    f = QFont("Segoe UI" if num else "Microsoft YaHei UI")
    f.setPixelSize(int(size))
    f.setStyleStrategy(QFont.PreferAntialias)
    f.setWeight(QFont.DemiBold if bold else QFont.Normal)
    return f


def text(p, x, y, w, h, value, size=13, color=FG, bold=False, align=LEFT, num=False):
    p.setFont(font(size, bold, num))
    p.setPen(QColor(color))
    p.drawText(QRectF(x, y, w, h), align, value)


def line(p, a, b, color=STROKE, width=1.0, style=Qt.SolidLine):
    p.setPen(QPen(QColor(color), width, style, Qt.RoundCap, Qt.RoundJoin))
    p.drawLine(QPointF(*a), QPointF(*b))


def box(p, rect, bg, radius=12, edge=None):
    p.setBrush(QColor(bg))
    p.setPen(QPen(QColor(edge), 1.0) if edge else Qt.NoPen)
    p.drawRoundedRect(rect, radius, radius)


def dot(p, x, y, c, r=3):
    p.setBrush(QColor(c))
    p.setPen(Qt.NoPen)
    p.drawEllipse(QPointF(x, y), r, r)


def polygon(points):
    poly = QPolygonF()
    poly.resize(len(points))
    ndarray_from_qpolygonf(poly)[:] = points
    return poly


def stroke(p, points, color, width=1.4):
    if len(points) < 2:
        return
    p.setBrush(Qt.NoBrush)
    p.setPen(QPen(QColor(color), width, Qt.SolidLine, Qt.FlatCap, Qt.BevelJoin))
    p.drawPolyline(polygon(points))


def glyph(p, name, x, y, size=18, color=MINT):
    p.save()
    p.translate(x, y)
    p.scale(size / 24, size / 24)
    paths = {
        "target": [
            [(3, 9), (3, 3), (9, 3)],
            [(15, 3), (21, 3), (21, 9)],
            [(3, 15), (3, 21), (9, 21)],
            [(15, 21), (21, 21), (21, 15)],
        ],
        "wave": [[(2, 12), (6, 12), (9, 4), (14, 20), (17, 12), (22, 12)]],
        "cube": [
            [(12, 2), (21, 7), (21, 17), (12, 22), (3, 17), (3, 7), (12, 2)],
            [(3, 7), (12, 12), (21, 7)],
            [(12, 12), (12, 22)],
        ],
        "usb": [
            [(12, 19), (12, 3)],
            [(9, 6), (12, 3), (15, 6)],
            [(12, 16), (6, 12), (6, 9)],
            [(12, 13), (18, 9), (18, 6)],
            [(16, 6), (20, 6)],
        ],
        "play": [[(7, 4), (20, 12), (7, 20), (7, 4)]],
        "pause": [[(8, 5), (8, 19)], [(16, 5), (16, 19)]],
        "folder": [
            [(2, 6), (2, 19), (22, 19), (22, 7), (12, 7), (10, 4), (2, 4), (2, 6)],
            [(2, 10), (22, 10)],
        ],
        "reset": [[(4, 4), (4, 10), (10, 10)]],
        "full": [
            [(3, 9), (3, 3), (9, 3)],
            [(15, 3), (21, 3), (21, 9)],
            [(3, 15), (3, 21), (9, 21)],
            [(15, 21), (21, 21), (21, 15)],
        ],
        "exit": [
            [(9, 3), (9, 9), (3, 9)],
            [(15, 3), (15, 9), (21, 9)],
            [(3, 15), (9, 15), (9, 21)],
            [(21, 15), (15, 15), (15, 21)],
        ],
        "down": [[(6, 9), (12, 15), (18, 9)]],
        "repeat": [
            [(3, 11), (3, 8), (5, 6), (20, 6), (17, 3)],
            [(17, 9), (20, 6)],
            [(21, 13), (21, 16), (19, 18), (4, 18), (7, 21)],
            [(7, 15), (4, 18)],
        ],
        "nib": [
            [(16, 2), (22, 8), (18, 12), (12, 6), (16, 2)],
            [(13, 7), (6, 9), (2, 22), (15, 18), (17, 11)],
            [(3, 21), (10, 14)],
        ],
        "clock": [[(12, 6), (12, 12), (16, 15)]],
        "sliders": [[(2, 7), (7, 7)], [(11, 7), (22, 7)], [(2, 17), (13, 17)], [(17, 17), (22, 17)]],
        "step": [[(5, 5), (16, 12), (5, 19), (5, 5)], [(19, 5), (19, 19)]],
    }
    for path in paths[name]:
        stroke(p, path, color, 3.6 if name == "pause" else 1.85)
    p.setPen(QPen(QColor(color), 1.8))
    p.setBrush(Qt.NoBrush)
    if name == "target":
        p.drawEllipse(QPointF(12, 12), 4.5, 4.5)
    if name == "reset":
        p.drawArc(QRectF(4, 4, 16, 16), -167 * 16, 320 * 16)
    if name == "clock":
        p.drawEllipse(QRectF(3, 3, 18, 18))
    if name == "usb":
        dot(p, 12, 20, color, 2.3)
        dot(p, 6, 8, color, 1.8)
    if name == "sliders":
        for a, b in [(9, 7), (15, 17)]:
            p.drawEllipse(QPointF(a, b), 2.4, 2.4)
    p.restore()


def icon(name, color=FG):
    pix = QPixmap(64, 64)
    pix.fill(Qt.transparent)
    p = QPainter(pix)
    p.setRenderHint(QPainter.Antialiasing)
    glyph(p, name, 0, 0, 64, color)
    p.end()
    return QIcon(pix)


class Mark(QWidget):
    def __init__(self):
        super().__init__()
        self.setFixedSize(38, 38)

    def paintEvent(self, event):
        p = QPainter(self)
        p.setRenderHint(QPainter.Antialiasing)
        p.setPen(Qt.NoPen)
        p.setBrush(QColor(MINT))
        path = QPainterPath(QPointF(4, 34))
        path.cubicTo(12, 26, 3, 18, 23, 9)
        path.lineTo(29, 15)
        path.cubicTo(22, 34, 13, 29, 4, 34)
        p.drawPath(path)
        line(p, (5, 33), (18, 20), "#0c141e", 2.3)
        dot(p, 18, 20, "#0c141e", 2.5)
        stroke(p, [(26, 6), (29, 3), (35, 9), (32, 12)], MINT, 3)
        p.end()


class Trends:
    """Keep a time window of raw values. Store NaN at missing samples, never zero."""

    span = 6.0

    def __init__(self):
        self.clear()

    def clear(self):
        self.times = []
        self.values = []
        self.seq = None
        self.last = None

    def append(self, s, pressure):
        if self.times and s.t <= self.times[-1]:
            self.clear()
        if self.seq is not None and (s.seq != self.seq + 1 or s.t - self.times[-1] > 0.15):
            self.times.append(s.t - 0.0001)
            self.values.append(np.full(13, np.nan))
        self.seq = s.seq
        self.last = s
        a = np.concatenate((s.pen, s.board, s.accel, s.gyro, [pressure]))
        if not s.pen_ok:
            a[:3] = np.nan
        if not s.board_ok:
            a[3:6] = np.nan
        if not s.imu_ok:
            a[6:12] = np.nan
        self.times.append(s.t)
        self.values.append(a)
        if len(self.times) > 2300:
            del self.times[:250]
            del self.values[:250]

    def series(self):
        if not self.times:
            return np.empty(0), np.empty((0, 13))

        start = bisect.bisect_left(self.times, self.times[-1] - self.span)
        t = np.asarray(self.times[start:])
        return 1 + (t - t[-1]) / self.span, np.asarray(self.values[start:])


def trace(p, xs, ys, c, width=1.6, fill=False, base=0.0):
    valid = np.isfinite(ys)
    edges = np.flatnonzero(np.diff(np.r_[False, valid, False]))
    for i, j in edges.reshape(-1, 2):
        if j - i < 2:
            continue
        # Keep the extrema of short bins at high rates. Never bridge invalid data.
        step = int((j - i) / max(60, (xs[j - 1] - xs[i]) * 0.32))
        if step >= 3:
            n = (j - i) // step
            bins = ys[i : i + n * step].reshape(n, step)
            start = i + np.arange(n) * step
            ix = np.sort(
                np.r_[
                    i, start + bins.argmin(1), start + bins.argmax(1), np.arange(i + n * step, j), j - 1
                ]
            )
            xy = np.column_stack((xs[ix], ys[ix]))
        else:
            xy = np.column_stack((xs[i:j], ys[i:j]))
        if fill:
            grad = QLinearGradient(0, np.min(ys[i:j]), 0, base)
            grad.setColorAt(0, QColor("#5057e3c3"))
            grad.setColorAt(1, QColor("#0557e3c3"))
            p.setPen(Qt.NoPen)
            p.setBrush(grad)
            p.drawPolygon(polygon(np.vstack(([xs[i], base], xy, [xs[j - 1], base]))))
        stroke(p, xy, c, width)
    if len(xs) and valid[-1]:
        dot(p, xs[-1], ys[-1], c, 2.7)


class BxyPlane(QWidget):
    """笔头坐标的 ΔBxy，X 向右，Y 向上。与相机白点、纸面坐标和三维视角相互独立。"""

    def __init__(self):
        super().__init__()
        self.data = Trends()
        self.response = Response(self)
        self.fresh = False
        self.xy = self.magnitude = self.angle = None
        self.message = "等待笔头数据"
        self.full_scale = self.extent = FULL_SCALE_UT
        self.baseline = None
        self.trail = []
        self.setAccessibleName("笔头 BXY 平面、幅值和方向角")
        self.setToolTip(
            "笔头坐标系中归零后的磁场变化，单位 µT。幅值为 √(ΔBx² + ΔBy²)。\n"
            "从 +X 逆时针量角，+Y 为 90°。低于空载噪声阈值时罗盘不显示方向。\n"
            "图中两轴等比例，范围随显示满量程设置，必要时自动放大。"
        )

    def set_field(self, monitor, fresh):
        self.fresh = fresh
        setting = monitor.full_scale.value()
        if self.full_scale != setting or self.baseline is not monitor.baseline:
            self.full_scale = self.extent = setting
            self.baseline = monitor.baseline
        self.message = ""
        delta = monitor.latest_delta
        if not fresh:
            self.message = "等待笔头数据" if monitor.last is None else "数据中断"
        elif monitor.calibrator is not None or monitor.field_poses is not None:
            self.message = "标定中，请保持笔头空载"
        elif delta is None or not np.isfinite(delta[:2]).all():
            self.message = "磁场数据无效"
        elif monitor.baseline is None:
            self.message = "请点下方「笔头归零」" if monitor.mode == "usb" else "请在校准设置中归零"
        self.trail.clear()
        if self.message:
            self.xy = self.magnitude = self.angle = None
            self.extent = self.full_scale
        else:
            # 保留旧 Monitor 的笔头轴定义。tip_direction 已旋转到纸面，不能混用。
            xy, angle, mag, noise = direction(delta, monitor.baseline.sigma, snap_to_zero=False)
            self.xy = tuple(map(float, xy))
            self.magnitude = mag
            self.angle = angle if mag > noise else None
            # 同一零点下只扩展坐标范围，防止幅值在边界附近时画面反复跳动。
            if mag > self.extent:
                step = 10 ** math.floor(math.log10(mag))
                self.extent = next(n * step for n in (1, 2, 5, 10) if n * step >= mag)
            if BXY_TRAIL_SECONDS > 0 and monitor.history:
                end = previous = monitor.history[-1][0]
                for stamp, sample_delta in reversed(monitor.history):
                    if (
                        end - stamp > BXY_TRAIL_SECONDS
                        or previous - stamp > 0.15
                        or not math.isfinite(sample_delta[0])
                        or not math.isfinite(sample_delta[1])
                    ):
                        break
                    self.trail.append(sample_delta[:2])
                    previous = stamp
        self.update()

    def plot_geometry(self):
        """等比例的屏幕变换。Qt 的竖轴向下，因此只在绘制时反转 Y。"""
        w, h = self.width(), self.height()
        small = w < 510 or h < 285
        m, head = (11, 36) if small else (17, 46)
        side = max(151, min(w * 0.40, 334))
        rect = QRectF(m, head + m * 0.63, w - side - 2 * m, h - head - m * 1.45)
        center = np.array([rect.center().x(), rect.center().y()])
        half = min(rect.width(), rect.height()) / 2 - (15 if small else 19)
        return rect, center, np.array([half, -half]) / self.extent

    def _plot(self, p, rect, origin, scale, small):
        cx, cy = origin
        x0, x1, y0, y1 = rect.left(), rect.right(), rect.top(), rect.bottom()
        box(p, rect, "#0d1621", 10, "#253244")
        p.save()
        mask = QPainterPath()
        mask.addRoundedRect(rect.adjusted(1, 1, -1, -1), 9, 9)
        p.setClipPath(mask)
        half = self.extent * scale[0]
        grid = half / 4
        for k in range(1, int(max(rect.width(), rect.height()) / (2 * grid)) + 1):
            ink = "#263848" if k % 2 == 0 else "#1b2937"
            for sign in (-1, 1):
                x, y = cx + sign * grid * k, cy + sign * grid * k
                line(p, (x, y0), (x, y1), ink)
                line(p, (x0, y), (x1, y), ink)
        # 轨迹只连接未中断的最近一小段。当前帧始终独立绘制。
        if len(self.trail) > 1:
            trail = origin + np.asarray(self.trail) * scale
            n = len(trail)
            for i in range(5, -1, -1):
                c = QColor(MINT)
                c.setAlpha(112 - i * 18)
                stroke(p, trail[i * (n - 1) // 6 : (i + 1) * (n - 1) // 6 + 1], c, 2.2)
        axis = "#617995"
        line(p, (x0 + 6, cy), (x1 - 7, cy), axis, 1.25)
        line(p, (cx, y1 - 6), (cx, y0 + 7), axis, 1.25)
        stroke(p, [(x1 - 13, cy - 3), (x1 - 7, cy), (x1 - 13, cy + 3)], MINT, 1.5)
        stroke(p, [(cx - 3, y0 + 13), (cx, y0 + 7), (cx + 3, y0 + 13)], BLUE, 1.5)
        for sign in (-1, 1):
            for i in range(1, 5):
                x, y = cx + sign * grid * i, cy + sign * grid * i
                line(p, (x, cy - 2.5), (x, cy + 2.5), axis)
                line(p, (cx - 2.5, y), (cx + 2.5, y), axis)
        text(p, x1 - 36, cy - 23, 29, 20, "+X", 12, MINT, True, RIGHT, True)
        text(p, cx + 7, y0 + 4, 29, 18, "+Y", 12, BLUE, True, LEFT, True)
        text(p, cx - 22, cy + 3, 15, 17, "0", 10, DIM, False, RIGHT, True)
        for sign in (-1, 1):
            number = f"{sign * self.extent:+g}"
            sx = min(x1 - 27, max(x0 + 27, cx + sign * half))
            text(p, sx - 25, cy + 4, 50, 17, number, 10 if small else 11, DIM, False, CENTER, True)
            text(
                p,
                cx - 60,
                cy - sign * half - 9,
                53,
                18,
                number,
                10 if small else 11,
                DIM,
                False,
                RIGHT,
                True,
            )
        dot(p, cx, cy, DIM, 2.5)
        if self.xy is not None:
            point = origin + np.array(self.xy) * scale
            x, y = point
            length = math.hypot(x - cx, y - cy)
            if min(abs(x - cx), abs(y - cy)) > 6:
                line(p, (x, cy), (x, y), "#a35ae4c4", 1.15, Qt.DashLine)
                line(p, (cx, y), (x, y), "#a380a8ff", 1.15, Qt.DashLine)
                dot(p, x, cy, MINT, 2.7)
                dot(p, cx, y, BLUE, 2.7)
            if length > 2:
                line(p, origin, point, MINT, 2.3)
                dot(p, cx, cy, MINT, 3)
            if length > 36 and self.angle is not None:
                # 从 +X 逆时针画出实测角度，图上与右侧数字共用同一角度。
                r = min(length * 0.42, 26 if small else 35)
                p.setPen(QPen(QColor("#ba80a8ff"), 1.55))
                p.setBrush(Qt.NoBrush)
                p.drawArc(QRectF(cx - r, cy - r, 2 * r, 2 * r), 0, round(self.angle * 16))
            glow(p, point, 19, MINT, 90)
            dot(p, x, y, MINT, 6.5 if small else 7.5)
            dot(p, x, y, "#10252b", 4.6 if small else 5.6)
            dot(p, x, y, "#b9ffee", 3 if small else 3.6)
        else:
            banner = min(rect.width() - 8, QFontMetricsF(font(12)).horizontalAdvance(self.message) + 25)
            box(p, QRectF(cx - banner / 2, cy - 16, banner, 32), "#172637", 7, "#314458")
            text(p, cx - banner / 2, cy - 16, banner, 32, self.message, 12, DIM, False, CENTER)
        p.restore()

    def paintEvent(self, event):
        p = QPainter(self)
        p.setRenderHint(QPainter.Antialiasing)
        w, h = self.width(), self.height()
        small = w < 510 or h < 285
        m, head = (11, 36) if small else (17, 46)
        rect, origin, scale = self.plot_geometry()
        box(p, QRectF(0.5, 0.5, w - 1, h - 1), PANEL, 14, STROKE)
        # 小坐标轴图标与当前向量使用同一配色。
        y = head / 2
        stroke(p, [(m + 2, y - 9), (m + 2, y + 7), (m + 20, y + 7)], MINT, 1.6)
        line(p, (m + 2, y + 7), (m + 15, y - 6), MINT, 1.6)
        dot(p, m + 15, y - 6, MINT, 3.1)
        text(p, m + 30, 0, 145, head, "BXY 平面", 14 if small else 16, FG, True)
        note = f"笔头坐标系  ·  每格 {self.extent / 4:g} µT"
        text(p, w - m - 175, 0, 175, head, note, 11 if small else 12, DIM, False, RIGHT)
        line(p, (m, head), (w - m, head))
        self._plot(p, rect, origin, scale, small)
        left = rect.right() + (12 if small else 22)
        width = w - m - left
        size = 11 if small else 13
        top = rect.top()
        height = rect.height()
        split = top + height * 0.49
        mag = "—" if self.magnitude is None else f"{self.magnitude:.1f}"
        text(p, left, top, width, 21, "BXY 幅值", size, DIM)
        n = min(30, max(17, int(height * 0.116)), int(width * 0.16))
        text(p, left, top + 17, width, max(27, n + 8), mag + " µT", n, FG, True, LEFT, True)
        pair_y = split - (25 if small else 37)
        for i in range(2):
            value = "—" if self.xy is None else f"{self.xy[i]:+.1f}"
            x = left + i * width * 0.5
            text(p, x, pair_y, 13, 22, "XY"[i], size, AXES[i], True, LEFT, True)
            text(
                p, x + 15, pair_y, width * 0.5 - 15, 22, value, 12 if small else 15, FG, True, LEFT, True
            )
        line(p, (left, split), (w - m, split))
        self.response.paint(p, QRectF(left, split + 5, width, rect.bottom() - split - 5))
        p.end()


class Response:
    """相对挤压与写字板共用数值。下方保留最近 6 秒的变化。"""

    def __init__(self, signals):
        self.signals = signals
        self.delta = self.contact = None
        self.ink = False
        self.load_ut = None
        self.ink_threshold = INK_THRESHOLD_UT

    def paint(self, p, rect):
        x, y, w, h = rect.getRect()
        compact = w < 181 or h < 105
        val = self.contact
        label_h = 28 if compact else 36
        text(p, x, y, w, label_h, "相对挤压", 12 if compact else 14, DIM)
        # 4.99% 仍是悬空，避免四舍五入显示成已经达到了落墨线。
        if val is None:
            value = "—"
        else:
            value = f"{math.floor(val * 1000 + 1e-9) / 10:.1f}%"
        text(
            p,
            x + 51,
            y,
            w - 51,
            label_h,
            value,
            18 if compact else 26,
            MINT if self.ink else FG,
            True,
            RIGHT,
            True,
        )
        top = y + label_h + 1
        bottom = y + h - (19 if h > 84 else 5)
        line(p, (x, bottom), (x + w, bottom), "#334553")
        ts, raw = self.signals.data.series()
        if len(raw) and val is not None and bottom > top:
            trace(p, x + ts * (w - 4), bottom - raw[:, -1] * (bottom - top), MINT, 1.8, True, bottom)
        if h > 84:
            value = "—" if self.load_ut is None else f"{self.load_ut:.0f}"
            text(p, x, bottom + 2, w, 18, f"{value} µT / {self.ink_threshold:g} µT", 11, MINT if self.ink else GOLD)


# %% 13  三维毛笔、照明、相机与笔锋放大图

_CIRCLE = np.linspace(0.0, 2 * np.pi, 145)
_DISC = np.stack([np.cos(_CIRCLE), np.sin(_CIRCLE), np.zeros_like(_CIRCLE)], axis=1)
_WOOD = [
    (0, "#311f16"),
    (0.06, "#71421e"),
    (0.15, "#af7336"),
    (0.32, "#e4ad60"),
    (0.43, "#efc17c"),
    (0.53, "#ce944b"),
    (0.72, "#a05e2b"),
    (0.93, "#59351e"),
    (1, "#955e32"),
]
_BLACK = [
    (0, "#070a0f"),
    (0.09, "#242833"),
    (0.26, "#474949"),
    (0.33, "#676660"),
    (0.41, "#403f3e"),
    (0.53, "#212424"),
    (0.8, "#0b1017"),
    (0.97, "#262936"),
    (1, "#525669"),
]
_BRASS = [
    (0, "#704629"),
    (0.1, "#d99c4b"),
    (0.23, "#ffe099"),
    (0.36, "#fff2cd"),
    (0.58, "#da9b49"),
    (0.82, "#925625"),
    (0.94, "#d99e50"),
    (1, "#704728"),
]
_JADE = [(0, "#0b524c"), (0.25, "#4bd9b5"), (0.39, "#ccfcec"), (0.66, "#22a695"), (1, "#10463d")]


def camera_axes(azimuth, elevation):
    az, el = np.radians([azimuth, elevation])
    u = np.array([np.cos(az), -np.sin(az), 0.0])
    v = np.array([np.sin(az) * np.sin(el), np.cos(az) * np.sin(el), np.cos(el)])
    return np.array([u, -v, np.cross(u, v)])


def glow(p, center, radius, color, alpha, squash=1.0, rotation=0.0):
    p.save()
    p.translate(*center)
    p.rotate(rotation)
    p.scale(1.0, squash)
    g = QRadialGradient(0.0, 0.0, radius)
    c = QColor(color)
    c.setAlpha(alpha)
    g.setColorAt(0, c)
    c.setAlpha(0)
    g.setColorAt(1.0, c)
    p.setPen(Qt.NoPen)
    p.setBrush(g)
    p.drawEllipse(QPointF(0, 0), radius, radius)
    p.restore()


def shaft(p, start, root, depth, scale, spin, macro=False):
    """Turn the barrel profile around its projected axis, including foreshortened bands."""
    d = root - start
    length = max(0.01, np.linalg.norm(d))
    p.save()
    p.translate(*start)
    p.rotate(math.degrees(math.atan2(d[1], d[0])) - 90)
    k = length / 201

    def band(lo, hi, r, stops):
        # End faces are ellipses whose aspect is the view component of the shaft.
        r *= scale
        y = (lo + 115) * k
        bottom = (hi + 115) * k
        lip = depth * r
        shape = QPainterPath()
        shape.moveTo(-r, y)
        shape.cubicTo(-r, y - 1.32 * lip, r, y - 1.32 * lip, r, y)
        shape.lineTo(r, bottom)
        shape.cubicTo(r, bottom - 1.32 * lip, -r, bottom - 1.32 * lip, -r, bottom)
        shape.closeSubpath()
        g = QLinearGradient(-r, 0, r, 0)
        for a, c in stops:
            g.setColorAt(a, QColor(c))
        p.setPen(QPen(QBrush(g), 0.75))
        p.setBrush(g)
        p.drawPath(shape)

    if not macro:
        band(-115, 83, 6.15, _WOOD)
        # Longitudinal bamboo grain rotates with the physical barrel.
        for i in range(54):
            phi = spin + i * 2.39996
            if math.cos(phi) < 0:
                continue
            x = math.sin(phi) * scale * 6
            y1 = k * (6 + 30 * (i % 7) / 7)
            y2 = k * (180 - 13 * (i % 9) / 9)
            line(
                p,
                (x, y1),
                (x + 0.15 * math.sin(4 * i), y2),
                "#41814c21" if i % 3 else "#46ffe7ae",
                scale * (0.09 + 0.14 * (i % 5) / 4),
            )
        band(-115, -95, 6.4, _BLACK)
        band(-115, -113.2, 6.25, _BRASS)
        band(-108, -106.7, 6.6, _BRASS)
        band(-100, -98.4, 6.6, _JADE)
        band(-96, -94.1, 6.5, _BRASS)
        band(-91.8, -91.25, 6.35, _BRASS)
        band(42, 42.55, 6.25, _BLACK)
        band(44, 45, 6.34, _BRASS)
        # Thin inlaid mark follows the pen's twist, making axial rotation visible.
        a = spin + 0.12
        if math.cos(a) > 0:
            p.save()
            p.translate(5.95 * scale * math.sin(a), k * 128)
            p.scale(scale * max(0.06, math.cos(a)), k)
            stroke(p, [(0, -7), (-1.45, -2), (0, 4), (1.45, -2), (0, -7)], "#88562c", 0.55)
            line(p, (0, 4), (0, 13), "#88562c", 0.46)
            p.restore()
    band(49, 84, 6.45, _BLACK)
    band(48, 50, 6.58, _BRASS)
    band(52, 52.65, 6.55, _BRASS)
    band(67.6, 69.6, 6.56, _JADE)
    band(71.3, 71.9, 6.6, _BRASS)
    band(80, 81.4, 6.5, _BRASS)
    band(83.4, 85.6, 6.35, _BRASS)
    band(85.6, 86, 5.5, _BLACK)
    if depth < 0 and not macro:
        p.setPen(QPen(QColor("#c99851"), max(0.7, scale * 0.55)))
        p.setBrush(QColor("#191d22"))
        p.drawEllipse(QPointF(0, 0), 6.13 * scale, 6.13 * scale * abs(depth))
    p.restore()


@lru_cache(maxsize=96)
def bristle_colors(shade):
    # Pale hair carrying a dark, inked tip.
    colors = ("#b7a685", "#f7ead0", "#dcccb1", "#9e8e7b", "#514a46", "#25262c", "#11151d")
    return [QColor(c).lighter(shade) for c in colors]


def tuft(p, view, origin, scale, macro):
    """Render longitudinal strips from the 3-D deformed cross sections."""
    n = 56 if macro else 24
    a = np.arange(n) * view.shape[1] / n
    i = a.astype(int)
    mesh = view[:, i] + (view[:, (i + 1) % view.shape[1]] - view[:, i]) * (a - i)[None, :, None]
    mid = mesh.mean(axis=1)
    depths = mesh[:, :, 2].mean(axis=0)
    normals = mesh[4] - mid[4]
    norm = np.linalg.norm(normals, axis=1)
    light = (normals @ [-0.6, -0.29, 0.63]) / np.maximum(norm, 0.001)
    xy = mesh[:, :, :2] * scale + origin
    grad = QLinearGradient(
        QPointF(*(origin + scale * mid[0, :2])), QPointF(*(origin + scale * mid[-1, :2]))
    )
    mean_depth = mid[:, 2].mean()
    for j in np.argsort(depths):
        noise = 9 * math.sin(15.713 * j) + 4 * math.cos(31.1 * j)
        shade = int(np.clip(78 + 27 * light[j] + noise, 51, 116))
        for t, c in zip((0.0, 0.08, 0.37, 0.57, 0.72, 0.88, 1.0), bristle_colors(shade)):
            grad.setColorAt(t, c)
        f = xy[:, j]
        b = xy[:, (j + 1) % n]
        p.setPen(QPen(QBrush(grad), 0.9))
        p.setBrush(grad)
        p.drawPolygon(polygon(np.concatenate([f, b[::-1]])))
        if macro and depths[j] > mean_depth:
            strand = (0.5 + 0.16 * math.sin(10.1 * j)) * f + (0.5 - 0.16 * math.sin(10.1 * j)) * b
            stroke(p, strand, "#55fff2cf" if j % 3 else "#63312119", 0.62)


class BrushScene(QWidget):
    home_requested = Signal()

    def __init__(self):
        super().__init__()
        self.setMinimumSize(340, 192)
        self.show_angles = False
        self.compass = None
        self.reset_camera()
        self.pose = np.eye(3)
        self.active = False
        self.valid_nib = False
        self.bend = np.zeros(2)
        self.paper_bend = np.zeros(2)
        self.contact = PaperContact()
        self.full_scale = 400.0
        self.air_gap = 6.0
        self.waiting = "等待有效 IMU 数据"
        self.background_key = None
        self.setMouseTracking(True)
        self.setCursor(Qt.OpenHandCursor)
        self.setToolTip("拖动旋转视角，滚轮缩放，双击复位。右侧放大图和整笔使用同一套三维笔锋几何。")

    def set_brush(self, pose, forward, local_bend, paper_bend):
        """把笔杆与纸面偏转转到同一方向，保留 IMU 的上下与手性。"""
        if forward is None:
            self.pose = pose
            aligned = paper_bend
        else:
            x, y = forward
            turn = np.array([[x, y, 0.0], [-y, x, 0.0], [0.0, 0.0, 1.0]])
            self.pose = turn @ pose
            aligned = turn[:2, :2] @ paper_bend
        # 整笔、特写、悬空和受压共用一次符号修正，避免在相机投影中再次翻转。
        self.bend = NIB_DIRECTION * local_bend
        self.paper_bend = NIB_DIRECTION * aligned

    def draw_compass(self, p, w, h):
        """笔头坐标系的偏转罗盘。原始 BXY 不随三维观察视角旋转。"""
        cx, cy = w * 0.14, h * 0.54
        r = min(w * 0.082, (h - 92) * 0.31)
        angle = self.compass
        text(p, cx - 65, cy - r - 29, 130, 22, "偏转方向", 12, DIM, False, CENTER)
        p.setPen(QPen(QColor("#304859"), 1.1))
        p.setBrush(QColor("#101e2d"))
        p.drawEllipse(QPointF(cx, cy), r, r)
        for i in range(48):
            phi = math.pi * i / 24
            dx, dy = cos(phi), sin(phi)
            a = r - (7 if i % 6 == 0 else 3)
            line(
                p,
                (cx + a * dx, cy + a * dy),
                (cx + (r - 1) * dx, cy + (r - 1) * dy),
                "#839dad" if i % 6 == 0 else "#415e72",
                1.5 if i % 6 == 0 else 1,
            )
        if angle is not None:
            p.save()
            p.translate(cx, cy)
            p.rotate(-angle)
            p.setPen(Qt.NoPen)
            p.setBrush(QColor("#33515c"))
            p.drawPolygon(polygon(np.array([[-0.72, 0], [0, -0.15], [0, 0.15]]) * r))
            p.setBrush(QColor(MINT))
            p.drawPolygon(polygon(np.array([[0.78, 0], [-0.16, -0.20], [-0.05, 0], [-0.16, 0.20]]) * r))
            p.restore()
        dot(p, cx, cy, "#d3fff7" if angle is not None else DIM, 2.6)
        label = f"{round(angle, 1) % 360:.1f}°" if angle is not None else "—"
        text(p, cx - 65, cy + r + 4, 130, 26, label, 17 if h < 240 else 20, FG, True, CENTER, True)

    def reset_camera(self, index=0):
        self.az, self.el = ((51.0, 23.0), (78.0, 4.0), (0.0, 89.0))[index]
        self.zoom = 1.0
        self.prev = None
        self.update()

    def mousePressEvent(self, e):
        if e.button() == Qt.LeftButton:
            self.prev = e.position()
            self.setCursor(Qt.ClosedHandCursor)

    def mouseMoveEvent(self, e):
        if self.prev is not None and e.buttons() & Qt.LeftButton:
            d = e.position() - self.prev
            self.prev = e.position()
            self.az = (self.az - d.x() * 0.5) % 360
            self.el = max(2.0, min(89.0, self.el + d.y() * 0.4))
            self.update()

    def mouseReleaseEvent(self, e):
        self.prev = None
        self.setCursor(Qt.OpenHandCursor)

    def mouseDoubleClickEvent(self, e):
        self.reset_camera()
        self.home_requested.emit()

    def wheelEvent(self, e):
        self.zoom = max(0.65, min(2.8, self.zoom * 1.12 ** (e.angleDelta().y() / 120)))
        self.update()

    def _grid(self, p, w, h, cam, o, k):
        # The sheet stays fixed. The brush may rise from it, but no XY is inferred.
        dx, dy = cam[:2, 0] * k, cam[:2, 1] * k
        for i in range(-20, 21):
            c = QColor("#59738c")
            c.setAlpha(int((21 if i % 5 else 33) * max(0.0, 1 - (i / 23) ** 2)))
            for u, v in ((dx, dy), (dy, dx)):
                line(p, o + i * 20 * u - 400 * v, o + i * 20 * u + 400 * v, c, 0.85)
        circle = _DISC @ cam[:2].T
        for r in (25, 50, 76, 101):
            stroke(p, o + circle * (r * k), "#38588091" if r != 50 else "#58668298", 1.0)
        for i in range(72):
            u = math.cos(i * math.pi / 36) * dx + math.sin(i * math.pi / 36) * dy
            line(p, o + u * 76, o + u * (80 if i % 6 == 0 else 77.5), "#6667899b", 1.0)
        fade = QLinearGradient(0, h * 0.20, 0, h * 0.8)
        for r, c in ((0, "#ff111b28"), (0.38, "#c4111b28"), (1, "#00111b28")):
            fade.setColorAt(r, QColor(c))
        p.fillRect(QRectF(0, 0, w, h), fade)
        glow(p, o, 137 * k, "#309b9e", 29, 0.56)

    def _macro(self, p, cx, cy, r, cam, tip, tail, root, spin, depth):
        # Constant magnification in local root coordinates, with an extended
        # ferrule and a contact plane. Never enlarge the finished 2-D image.
        center = np.array([cx, cy])
        p.save()
        p.setPen(QPen(QColor("#3b5266"), 1.35))
        p.setBrush(QColor("#101b26"))
        p.drawEllipse(QPointF(cx, cy), r, r)
        path = QPainterPath()
        path.addEllipse(QPointF(cx, cy), r - 1, r - 1)
        p.setClipPath(path, Qt.IntersectClip)
        glow(p, (cx, cy + 10), r, "#638499", 50)
        k = r / 21.8
        tip_local = tip - (root @ cam.T)
        pos = center - 0.36 * k * tip_local[-1, :, :2].mean(0)
        gap = 0 if self.contact.down else self.air_gap
        end = pos + tip_local[-1, :, :2].mean(0) * k
        if self.el < 72:
            floor_y = end[1] + gap * k * math.cos(math.radians(self.el))
            p.fillRect(QRectF(cx - r, floor_y, 2 * r, r), QColor("#a2263b48"))
            line(p, (cx - r, floor_y), (cx + r, floor_y), "#7e66969c", 1.0)
            glow(p, (end[0], floor_y), 0.54 * r, "#3ce3be" if self.contact.down else "#0c1016", 95, 0.14)
        if depth < 0:
            tuft(p, tip_local, pos, k, True)
        shaft(p, pos + ((tail - root) @ cam.T)[:2] * k, pos, depth, k, spin, False)
        if depth >= 0:
            tuft(p, tip_local, pos, k, True)
        p.restore()
        for i in range(64):
            phi = math.pi * i / 32
            d = np.array([math.cos(phi), math.sin(phi)])
            line(
                p,
                center + (r + 3) * d,
                center + (r + (9 if i % 8 == 0 else 5)) * d,
                "#608695" if i % 8 == 0 else "#374958",
                1.05,
            )
        text(
            p,
            cx - r - 12,
            cy + r + 12,
            r * 2 + 24,
            23,
            "笔锋特写" if self.valid_nib else "等待笔头归零",
            12,
            DIM,
            False,
            CENTER,
        )

    def paintEvent(self, event):
        p = QPainter(self)
        p.setRenderHint(QPainter.Antialiasing)
        w, h = self.width(), self.height()
        frame = QRectF(0.5, 0.5, w - 1, h - 1)
        clip = QPainterPath()
        clip.addRoundedRect(frame, 14, 14)
        p.setClipPath(clip)
        cam = camera_axes(self.az, self.el)
        k = min(w * 0.54 / 232, (h - 57) / 207) * self.zoom
        top_factor = np.clip((self.el - 35) / 48, 0.0, 1.0)
        center_x = w * 0.46
        o = np.array([center_x, h * (0.83 - 0.26 * top_factor)])
        dpr = self.devicePixelRatioF()
        key = (w, h, self.az, self.el, self.zoom, dpr, center_x)
        if self.background_key != key:
            self.background = QImage(round(w * dpr), round(h * dpr), QImage.Format_RGB32)
            self.background.setDevicePixelRatio(dpr)
            self.background.fill(QColor("#111b28"))
            bp = QPainter(self.background)
            bp.setRenderHint(QPainter.Antialiasing)
            self._grid(bp, w, h, cam, o, k)
            glow(bp, (w * 0.51, h * 0.4), min(w * 0.48, h * 0.68), "#436b83", 49)
            bp.end()
            self.background_key = key
        p.drawImage(QPointF(0, 0), self.background)
        if self.active:
            self._render(p, w, h, cam, o, k)
        else:
            text(p, 0, h * 0.47, w, 32, self.waiting, 15, DIM, False, CENTER)
        glyph(p, "cube", 20, 19, 21)
        text(p, 50, 14, 100, 30, "毛笔姿态", 16, FG, True)
        if self.active:
            status = ("落笔" if self.contact.down else "悬空") if self.valid_nib else "未归零"
            color = MINT if self.valid_nib and self.contact.down else DIM
            box(p, QRectF(130, 17, 67, 24), "#193833" if color == MINT else "#263342", 12)
            dot(p, 143, 29, color, 3)
            text(p, 152, 16, 42, 25, status, 12, color, True)
        self.draw_compass(p, w, h)
        if self.active:
            tilt = math.degrees(math.acos(float(np.clip(-self.pose[2, 1], -1, 1))))
            if self.show_angles:
                values = matrix_angles(self.pose)
                note = "     ".join(
                    f"{name} {v:+.1f}°" for name, v in zip(("Roll", "Pitch", "Yaw"), values)
                )
            else:
                note = f"笔杆倾角   {tilt:.1f}°"
            text(
                p,
                w * 0.165,
                h - 31,
                w * 0.58,
                23,
                note,
                12 if self.show_angles else 13,
                FG,
                True,
                CENTER,
            )
        p.setPen(QPen(QColor(STROKE), 1))
        p.setBrush(Qt.NoBrush)
        p.drawPath(clip)
        p.end()

    def _render(self, p, w, h, cam, o, k):

        pose = self.pose
        down = self.contact.down
        shift, mesh = brush_on_paper(pose, self.bend, self.paper_bend, self.full_scale, self.contact)
        if not down and self.air_gap < 6.0:
            # The demo knows stroke timing. USB mode uses the original fixed hover.
            offset = (self.air_gap - 6.0) * (1 if pose[2, 1] <= 0 else -1)
            shift[2] += offset
            mesh[:, :, 2] += offset
        tail = shift - PAPER_CENTER - 115 * pose[:, 1]
        root = shift - PAPER_CENTER + TIP_ROOT * pose[:, 1]
        tip = (mesh - PAPER_CENTER) @ cam.T
        depth = float(cam[2] @ pose[:, 1])
        spin = math.atan2(pose[0, 2], pose[0, 0])
        # Keep the tip anchored during near-vertical poses and allow free zoom.
        if self.zoom <= 1.01:
            u, v = tail @ cam[:2].T
            k = min(
                k,
                (o[1] - 54) / max(1.0, -v),
                max(1, h - 34 - o[1]) / max(1.0, v),
                (o[0] - w * 0.25) / max(1.0, -u),
                (w * 0.72 - o[0]) / max(1.0, u),
            )
        a = o + tail @ cam[:2].T * k
        b = o + root @ cam[:2].T * k
        end = o + tip[-1, :, :2].mean(0) * k
        pt = mesh[-1].mean(0) - PAPER_CENTER
        floor = o + cam[:2, :2] @ pt[:2] * k
        # Soft directional shadow, projected onto the paper.
        sh = o + cam[:2, :2] @ (tail[:2] + np.array([-0.5, 0.21]) * tail[2]) * k
        for width, alpha in [(18, 20), (12, 21), (7, 24)]:
            c = QColor("#020609")
            c.setAlpha(alpha)
            line(p, floor, floor + 0.64 * (sh - floor), c, k * width)
        glow(p, floor, 23 * k, "#02070c", 169, 0.38)
        if self.valid_nib and down:
            glow(p, floor, (16 + 14 * self.contact.pressure) * k, MINT, 124, 0.32)
            ring = _DISC @ cam[:2].T
            stroke(p, floor + ring * ((6 + 8 * self.contact.pressure) * k), "#c259e2c3", 1.35)
            stroke(p, floor + ring * ((10 + 10 * self.contact.pressure) * k), "#5459e2c3", 1.0)
        # Gravity line and tilted pen share a physical axis reference.
        vert = cam[:2, 2]
        if self.el < 74:
            line(p, b, b + vert * min(134, 88 * k), "#6b80a6b6", 1.0, Qt.DashLine)
            if np.linalg.norm(a - b) > 45:
                theta = math.atan2(*(a - b)[::-1])
                arc = np.linspace(
                    -math.pi / 2, theta if theta < math.pi / 2 else theta - 2 * math.pi, 36
                )
                stroke(
                    p, b + np.stack([np.cos(arc), np.sin(arc)], 1) * min(69, 42 * k), "#9a53c8bc", 1.7
                )
        r = min((h - 72) * 0.355, w * 0.112)
        cx, cy = w * 0.846, h * 0.535
        if w > 580 and end[0] < cx - r - 24:
            q = (end[0] + max(14.0, k * 13), end[1] + 2)
            xmid = cx - r - 28
            stroke(p, [q, (xmid - abs(cy - q[1]), q[1]), (xmid, cy), (cx - r - 6, cy)], "#857697a9", 1.0)
            dot(p, *q, MINT if down else DIM, 2.25)
        if depth < 0:
            tuft(p, tip, o, k, False)
        shaft(p, a, b, depth, k, spin)
        if depth >= 0:
            tuft(p, tip, o, k, False)
        if w > 520:
            self._macro(p, cx, cy, r, cam, tip, tail, root, spin, depth)


# %% 14  Windows 界面样式与通用控件

STYLE = """
QMainWindow, QDialog, #workspace { background:#0c1119; }
QWidget { color:#edf3fb; font-family:'Microsoft YaHei UI'; font-size:13px; }
#brand { font-family:'Segoe UI'; font-size:24px; font-weight:700; }
#sub { color:#8d9fb7; font-size:13px; }
#metrics { font-family:'Segoe UI'; color:#b5c5d9; font-weight:600; font-size:14px; }
#status { color:#58e2c3; font-weight:600; }
#top { background:#101722; border-bottom:1px solid #243040; }
#footer { background:#131b26; border:1px solid #273442; border-radius:13px; }
#group { background:#0b121c; border:1px solid #293544; border-radius:10px; }
QPushButton,QComboBox,QDoubleSpinBox { border:1px solid #314151; background:#192431;
    border-radius:7px; min-height:30px; padding:1px 11px; }
QPushButton:hover,QComboBox:hover { background:#243444; border-color:#475b70; }
QPushButton:pressed { background:#293a4d; }
QPushButton:disabled,QComboBox:disabled { background:#141e29; color:#60768a; }
QPushButton#switch { border:1px solid transparent; background:transparent; color:#9aaec2;
    font-weight:600; min-height:28px; padding:1px 15px; }
QPushButton#switch:hover,QPushButton#view:hover { background:#23323f; color:#f5f7fa; }
QPushButton#switch:checked { background:#1b3839; color:#66edce; border-color:#27514d; }
QPushButton#view { border:0; background:transparent; color:#a4b6cc; padding:0 11px;
    min-height:26px; font-size:12px; border-radius:6px; }
QPushButton#view:checked { color:#edfbfd; background:#304152; }
QPushButton#icon { border:0; background:transparent; padding:0; }
QPushButton#icon:hover { background:#263646; }
QPushButton#accent,QPushButton#primary { background:#54dfc0; color:#072722; font-weight:600; border:0; }
QPushButton#accent:hover,QPushButton#primary:hover { background:#77f6d5; }
QPushButton#primary:disabled { background:#18443f; color:#7daeaa; }
QPushButton#play { background:#54dfc0; border-radius:18px; padding:0; border:0; }
QPushButton#play:hover { background:#83f4dc; }
QComboBox { padding-left:10px; padding-right:6px; }
QComboBox::drop-down { border:none; width:22px; }
QComboBox QAbstractItemView { selection-background-color:#23504d; background:#152231; color:#f1f5f9; padding:4px; }
QSlider::groove:horizontal { background:#2c3b4b; height:4px; border-radius:2px; }
QSlider::handle:horizontal { background:#cbfff2; margin:-5px 0; width:12px;
    border:1px solid #4cd8bd; border-radius:7px; }
QSlider::sub-page:horizontal { background:#50d8b9; border-radius:2px; }
QToolTip { color:#edf4fa; background:#1c2a39; border:1px solid #354e61; padding:5px; }
QLabel { background:transparent; }
"""


def row(parent=None, margins=(0, 0, 0, 0), gap=8):
    layout = QHBoxLayout(parent)
    layout.setContentsMargins(*margins)
    layout.setSpacing(gap)
    return layout


def label(value, style="sub"):
    obj = QLabel(value)
    obj.setObjectName(style)
    return obj


def tool(name, help_text, callback, style="icon", size=18):
    item = QPushButton()
    item.setObjectName(style)
    item.setFixedSize(36, 36)
    item.setIconSize(QSize(size, size))
    item.setAccessibleName(help_text)
    item.setToolTip(help_text)
    item.setIcon(icon(name))
    item.clicked.connect(callback)
    item.setCursor(Qt.PointingHandCursor)
    return item


class Seek(QSlider):
    seek = Signal(int)

    def _move(self, e):
        self.setValue(round(self.maximum() * np.clip(e.position().x() / self.width(), 0, 1)))

    def mousePressEvent(self, e):
        self.setSliderDown(True)
        self._move(e)

    def mouseMoveEvent(self, e):
        if self.isSliderDown():
            self._move(e)

    def mouseReleaseEvent(self, e):
        self._move(e)
        self.setSliderDown(False)
        self.seek.emit(self.value())

    def keyPressEvent(self, e):
        super().keyPressEvent(e)
        self.seek.emit(self.value())

    def wheelEvent(self, e):
        e.ignore()


class Caret(QLabel):
    """The Windows style hides the native arrow on a custom-painted combo."""

    def __init__(self, combo):
        super().__init__(combo)
        self.setAttribute(Qt.WA_TransparentForMouseEvents)
        self.setPixmap(icon("down", DIM).pixmap(16, 16))
        self.setFixedSize(16, 16)
        combo.installEventFilter(self)

    def eventFilter(self, source, event):
        if event.type() in (QEvent.Resize, QEvent.Show):
            self.move(source.width() - 23, (source.height() - 16) // 2)
        return False


# %% 14B  预览裁剪。相机偏好在原图中归一化，先裁剪，后旋转和镜像。


def valid_crop(bounds):
    """左、上、右、下边界均在 [0, 1]。None 表示完整画面。"""
    if not isinstance(bounds, (tuple, list)) or len(bounds) != 4:
        return None
    if not all(type(x) in (int, float) and 0 <= x <= 1 for x in bounds):
        return None
    x, y, r, b = bounds
    if x >= r or y >= b or (x, y, r, b) == (0, 0, 1, 1):
        return None
    return tuple(bounds)


def crop_pixels(bounds, w, h):
    """返回原图像素边界。右边界与下边界不包含在显示范围内。"""
    if bounds is None:
        return 0, 0, w, h
    x, y, r, b = bounds
    x = min(w - 1, round(x * w))
    y = min(h - 1, round(y * h))
    return x, y, max(x + 1, round(r * w)), max(y + 1, round(b * h))


def preview_transform(center, rotation, mirror):
    tr = QTransform()
    tr.translate(center.x(), center.y())
    if mirror:
        tr.scale(-1, 1)
    tr.rotate(rotation)
    tr.translate(-center.x(), -center.y())
    return tr


def fit_image(area, w, h):
    k = min(area.width() / w, area.height() / h)
    rect = QRectF(0, 0, w * k, h * k)
    rect.moveCenter(area.center())
    return rect


class CropCanvas(QWidget):
    """只在框选时临时显示一帧完整画面。选择框存为当前显示方向的相对坐标。"""

    changed = Signal()

    def __init__(self, preview):
        super().__init__()
        src = preview.frame.image
        self.h, self.w = src.shape[:2]
        self.transform = preview_transform(QPointF(0.5, 0.5), preview.rotation, preview.mirror)
        img = QImage(src.data, self.w, self.h, src.strides[0], QImage.Format_BGR888)
        # 固定选择时刻，保留一份缩放后的内存图，避免在运动的图像上追着选。
        img = img.scaled(1640, 1640, Qt.KeepAspectRatio, Qt.SmoothTransformation)
        self.image = img.transformed(preview_transform(QPointF(), preview.rotation, preview.mirror))
        self.selection = QRectF(0, 0, 1, 1)
        if preview.crop_box:
            x, y, r, b = preview.crop_box
            self.selection = self.transform.mapRect(QRectF(x, y, r - x, b - y))
        self.drag = ""
        self.setMouseTracking(True)
        self.setCursor(Qt.CrossCursor)
        self.setMinimumSize(320, 180)
        self.setAccessibleName("在完整画面上框选显示范围")

    def target(self):
        return fit_image(
            QRectF(self.rect()).adjusted(10, 10, -10, -10), self.image.width(), self.image.height()
        )

    def selection_rect(self):
        a = self.target()
        q = self.selection
        return QRectF(
            a.x() + q.x() * a.width(),
            a.y() + q.y() * a.height(),
            q.width() * a.width(),
            q.height() * a.height(),
        )

    def raw_bounds(self):
        q = self.transform.inverted()[0].mapRect(self.selection)
        vals = tuple(min(1.0, max(0.0, v)) for v in (q.left(), q.top(), q.right(), q.bottom()))
        x, y, r, b = crop_pixels(vals, self.w, self.h)
        return valid_crop((x / self.w, y / self.h, r / self.w, b / self.h))

    def reset(self):
        self.drag = ""
        self.selection = QRectF(0, 0, 1, 1)
        self.update()
        self.changed.emit()

    def action_at(self, point):
        q = self.selection_rect()
        if q.adjusted(-8, -8, 8, 8).contains(point):
            side = (
                "l" if abs(point.x() - q.left()) <= 8 else "r" if abs(point.x() - q.right()) <= 8 else ""
            )
            side += (
                "t" if abs(point.y() - q.top()) <= 8 else "b" if abs(point.y() - q.bottom()) <= 8 else ""
            )
            if side:
                return side
            if self.selection != QRectF(0, 0, 1, 1) and q.contains(point):
                return "move"
        return "new" if self.target().contains(point) else ""

    def point_ratio(self, pt):
        a = self.target()
        return QPointF(
            min(1.0, max(0.0, (pt.x() - a.left()) / a.width())),
            min(1.0, max(0.0, (pt.y() - a.top()) / a.height())),
        )

    def mousePressEvent(self, event):
        if event.button() == Qt.LeftButton:
            self.drag = self.action_at(event.position())
            self.anchor = self.point_ratio(event.position())
            self.original = QRectF(self.selection)

    def mouseMoveEvent(self, event):
        if not self.drag:
            action = self.action_at(event.position())
            cursor = {
                "l": Qt.SizeHorCursor,
                "r": Qt.SizeHorCursor,
                "t": Qt.SizeVerCursor,
                "b": Qt.SizeVerCursor,
                "lt": Qt.SizeFDiagCursor,
                "rb": Qt.SizeFDiagCursor,
                "rt": Qt.SizeBDiagCursor,
                "lb": Qt.SizeBDiagCursor,
                "move": Qt.SizeAllCursor,
                "new": Qt.CrossCursor,
            }
            self.setCursor(cursor.get(action, Qt.ArrowCursor))
            return
        p = self.point_ratio(event.position())
        a = self.target()
        mx, my = 14 / a.width(), 14 / a.height()
        q = QRectF(self.original)
        if self.drag == "new":
            q = QRectF(self.anchor, p).normalized()
            if q.width() < mx or q.height() < my:
                return
        elif self.drag == "move":
            pt = q.topLeft() + p - self.anchor
            q.moveTo(min(1 - q.width(), max(0.0, pt.x())), min(1 - q.height(), max(0.0, pt.y())))
        else:
            if "l" in self.drag:
                q.setLeft(max(0.0, min(q.right() - mx, p.x())))
            if "r" in self.drag:
                q.setRight(min(1.0, max(q.left() + mx, p.x())))
            if "t" in self.drag:
                q.setTop(max(0.0, min(q.bottom() - my, p.y())))
            if "b" in self.drag:
                q.setBottom(min(1.0, max(q.top() + my, p.y())))
        self.selection = q
        self.update()
        self.changed.emit()

    def mouseReleaseEvent(self, event):
        if self.drag and event.button() == Qt.LeftButton:
            self.mouseMoveEvent(event)
            self.drag = ""

    def paintEvent(self, event):
        p = QPainter(self)
        p.setRenderHints(QPainter.Antialiasing | QPainter.SmoothPixmapTransform)
        box(p, QRectF(self.rect()), "#080f18", 9, "#2a394a")
        a, q = self.target(), self.selection_rect()
        p.drawImage(a, self.image)
        veil = QPainterPath()
        veil.setFillRule(Qt.OddEvenFill)
        veil.addRect(a)
        veil.addRect(q)
        p.fillPath(veil, QColor(2, 8, 16, 188))
        for frac in (1 / 3, 2 / 3):
            x = q.x() + q.width() * frac
            y = q.y() + q.height() * frac
            line(p, (q.left(), y), (q.right(), y), "#59ffffff", 1)
            line(p, (x, q.top()), (x, q.bottom()), "#59ffffff", 1)
        p.setPen(QPen(QColor(MINT), 2))
        p.setBrush(Qt.NoBrush)
        p.drawRect(q)
        for x in (q.left(), q.right()):
            for y in (q.top(), q.bottom()):
                box(p, QRectF(x - 4, y - 4, 8, 8), MINT, 2, "#0e2a28")
        p.end()


class CropDialog(QDialog):
    def __init__(self, preview, parent):
        super().__init__(parent)
        self.setWindowTitle("PenScope · 裁剪画面")
        self.setStyleSheet("QDialog { background:#111a25; }")
        self.setAttribute(Qt.WA_DeleteOnClose)
        self.setWindowModality(Qt.ApplicationModal)
        self.canvas = CropCanvas(preview)
        stack = QVBoxLayout(self)
        stack.setContentsMargins(20, 16, 20, 16)
        stack.setSpacing(12)
        title = row()
        heading = label("裁剪画面")
        heading.setStyleSheet("font-size:18px; font-weight:600; color:#eef4fc")
        title.addWidget(heading)
        title.addStretch()
        title.addWidget(label(f"{preview.origin}   ·   原图 {self.canvas.w} × {self.canvas.h}"))
        stack.addLayout(title)
        stack.addWidget(label("拖动框选要保留的区域。拖动框内可移动，拖动边角可调整大小。"))
        stack.addWidget(self.canvas, 1)
        bottom = row()
        self.restore = QPushButton("恢复全图")
        self.restore.clicked.connect(self.canvas.reset)
        self.summary = label("", "status")
        self.cancel = QPushButton("取消")
        self.cancel.clicked.connect(self.reject)
        self.confirm = QPushButton("应用裁剪")
        self.confirm.setObjectName("primary")
        self.confirm.clicked.connect(self.accept)
        for b in (self.restore, self.cancel, self.confirm):
            b.setCursor(Qt.PointingHandCursor)
            b.setAutoDefault(False)
        self.confirm.setDefault(True)
        bottom.addWidget(self.restore)
        bottom.addWidget(self.summary)
        bottom.addStretch()
        bottom.addWidget(self.cancel)
        bottom.addWidget(self.confirm)
        stack.addLayout(bottom)
        self.canvas.changed.connect(self.update_sizes)
        self.update_sizes()
        screen = parent.screen().availableGeometry()
        self.resize(min(884, int(screen.width() * 0.86)), min(672, int(screen.height() * 0.85)))

    def update_sizes(self):
        c = self.canvas
        bounds = c.raw_bounds()
        x, y, r, b = crop_pixels(bounds, c.w, c.h)
        self.summary.setText(f"保留 {r - x} × {b - y} px" if bounds else "完整画面")
        self.restore.setEnabled(bool(bounds))


# %% 15  白点预览、拾取和相机操作


class DotPreview(QWidget):
    picked = Signal(object)

    def __init__(self):
        super().__init__()
        self.frame = None
        self.message = ""
        self.origin = ""
        self.trail = deque(maxlen=22)
        self.rotation = 0
        self.mirror = False
        self.crop_box = None
        self.requested = CaptureMode()
        self.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Expanding)
        self.setAccessibleName("白点原图和像素坐标")
        self.setToolTip(
            "白点中心的原图像素。左上角为 (0, 0)，X 向右，Y 向下。点击画面中的白点可重新锁定。"
        )

    def present(self, frame, origin, message=""):
        old = self.frame
        self.frame, self.origin, self.message = frame, origin, message
        if (
            frame is None
            or frame.hit is None
            or old is None
            or old.source != frame.source
            or not 0 < frame.number - old.number < 6
            or frame.received - old.received > 0.20
            or old.image.shape != frame.image.shape
            or frame.hit.source in ("dot-learn", "dot-auto")
        ):
            self.trail.clear()
        if frame is not None and frame.hit is not None:
            self.trail.append(frame.hit.center)
        self.setCursor(Qt.CrossCursor if frame is not None else Qt.ArrowCursor)
        self.update()

    def set_orientation(self, rotation, mirror):
        """只对显示坐标作变换，检测、导出与标定始终使用原图像素。"""
        self.rotation = rotation
        self.mirror = mirror
        self.update()

    def view_transform(self, center):
        return preview_transform(center, self.rotation, self.mirror)

    def bounds(self):
        h, w = self.frame.image.shape[:2]
        return crop_pixels(self.crop_box, w, h)

    def visible_hit(self):
        if self.frame is None or self.frame.hit is None:
            return None
        x, y, r, b = self.bounds()
        u, v = self.frame.hit.center
        return self.frame.hit if x <= u < r and y <= v < b else None

    def source_rect(self, rect):
        """旋转前等比例缩放的图像区域，与显示框共用中心。"""
        if self.rotation in (90, 270):
            src = QRectF(0, 0, rect.height(), rect.width())
            src.moveCenter(rect.center())
            return src
        return rect

    def layout_rects(self):
        w, h = self.width(), self.height()
        # 单幅预览使用整行，留出底栏显示原图像素、状态和帧率。
        left = QRectF(0, 0, w, max(1, h - 34))
        if self.frame is None:
            return left, left
        x, y, r, b = self.bounds()
        iw, ih = r - x, b - y
        if self.rotation in (90, 270):
            iw, ih = ih, iw
        return left, fit_image(left, iw, ih)

    def to_pixel(self, point):
        if self.frame is None:
            return None
        target = self.layout_rects()[1]
        if not target.contains(point):
            return None
        x, y, r, b = self.bounds()
        iw, ih = r - x, b - y
        inverse, ok = self.view_transform(target.center()).inverted()
        if not ok:
            return None
        point = inverse.map(point)
        target = self.source_rect(target)
        u = (point.x() - target.left()) / target.width() * iw - 0.5
        v = (point.y() - target.top()) / target.height() * ih - 0.5
        return float(x + np.clip(u, 0, iw - 1)), float(y + np.clip(v, 0, ih - 1))

    def mousePressEvent(self, event):
        if event.button() == Qt.LeftButton and self.frame:
            point = self.to_pixel(event.position())
            if point is not None:
                self.picked.emit(point)

    @staticmethod
    def reticle(p, cx, cy, radius, color):
        for c, pen_width in (("#b00a101c", 3.5), (color, 1.7)):
            p.setPen(QPen(QColor(c), pen_width))
            p.setBrush(Qt.NoBrush)
            p.drawEllipse(QPointF(cx, cy), radius, radius)
            for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                line(
                    p,
                    (cx + dx * (radius - 2), cy + dy * (radius - 2)),
                    (cx + dx * (radius + 5), cy + dy * (radius + 5)),
                    c,
                    pen_width,
                )

    def _video(self, p, qimage, rect):
        f = self.frame
        ox, oy, r, _ = self.bounds()
        w = r - ox
        hit = self.visible_hit()
        p.save()
        p.setClipRect(rect, Qt.IntersectClip)
        display = rect
        p.save()
        p.setWorldTransform(self.view_transform(rect.center()), True)
        rect = self.source_rect(rect)
        scale = rect.width() / w
        p.drawImage(rect, qimage)
        if hit:
            center = np.array([rect.left(), rect.top()]) + (0.5 - np.array([ox, oy])) * scale
            pts = center + np.asarray(self.trail).reshape(-1, 2) * scale
            for j in range(1, len(pts)):
                color = QColor(MINT)
                color.setAlpha(round(225 * j / len(pts)))
                line(p, pts[j - 1], pts[j], color, 1.8)
            x, y = center + np.array(f.hit.center) * scale
            self.reticle(p, x, y, max(9, f.hit.dot_minor_px * scale * 0.7 + 4), MINT)
        p.restore()
        rect = display
        if hit is None:
            hints = {
                "auto": ("正在自动查找白点", "找白点"),
                "confirming": ("正在确认白点", "确认中"),
                "ambiguous": ("发现多个白点，请手动重选", "多个白点"),
                "recovering": ("跟踪重试中", "自动重试"),
                "processing": ("正在识别白点", "识别中"),
                "manual": ("请点击画面中的白点", "请点白点"),
                "learning": ("正在识别所选白点", "识别中"),
                "try_again": ("未识别，请重新点选白点", "重新点选"),
                "searching": ("正在找回白点", "搜索中"),
            }
            hint = hints.get(f.phase, ("", ""))[int(rect.width() < 172)]
            if f.phase in ("auto", "searching") and self.crop_box:
                hint = "框内找点中 · 请检查裁剪" if rect.width() >= 170 else "检查裁剪"
            if f.hit is not None:
                hint = "白点在框外" if rect.width() >= 82 else "框外"
            if hint and rect.width() > 44 and rect.height() > 36:
                label_width = min(rect.width() - 4, 188)
                x = rect.center().x() - label_width / 2
                y = rect.bottom() - 30
                box(p, QRectF(x, y, label_width, 24), "#dc0a141e", 6)
                text(p, x, y, label_width, 24, hint, 11 if label_width < 175 else 12, FG, False, CENTER)
        p.restore()

    def paintEvent(self, event):
        p = QPainter(self)
        p.setRenderHints(QPainter.Antialiasing | QPainter.SmoothPixmapTransform)
        w, h = self.width(), self.height()
        left, rect = self.layout_rects()
        box(p, left, "#09121c", 9, "#2a3848")
        clip = QPainterPath()
        clip.addRoundedRect(left, 9, 9)
        p.save()
        p.setClipPath(clip)
        f = self.frame
        image = None
        if f is None:
            glyph(p, "target", left.center().x() - 15, left.center().y() - 34, 30, FAINT)
            p.setFont(font(12))
            p.setPen(QColor(DIM))
            p.drawText(
                left.adjusted(6, left.height() * 0.5, -6, -4),
                Qt.AlignHCenter | Qt.AlignTop | Qt.TextWordWrap,
                self.message or "打开相机后自动查找白点",
            )
        else:
            ih, iw = f.image.shape[:2]
            image = QImage(f.image.data, iw, ih, f.image.strides[0], QImage.Format_BGR888)
            if self.crop_box:
                x0, y0, x1, y1 = self.bounds()
                # 缩放时只采样裁剪框内的像素。
                image = image.copy(x0, y0, x1 - x0, y1 - y0)
            self._video(p, image, rect)
        p.restore()
        hit = self.visible_hit()
        phase = f.phase if f else "off"
        status = {
            "off": "无画面",
            "locked": "已锁定",
            "searching": "搜索中",
            "aim": "找白点",
            "auto": "自动查找",
            "confirming": "确认中",
            "recovering": "重试中",
            "processing": "识别中",
            "manual": "请点白点",
            "ambiguous": "多个白点",
            "learning": "识别中",
            "try_again": "请重选",
        }.get(phase, "待锁定")
        if f and f.hit and not hit:
            status = "框外"
        if f and f.source == "demo" and hit:
            status = "模拟锁定"
        fg, bg = (MINT, "#183a35") if hit else ((GOLD, "#3a3027") if f else (DIM, "#222e3b"))
        y = h - 27
        badge = 82 if w >= 440 else 72
        box(p, QRectF(0, y, badge, 25), bg, 6)
        dot(p, 11, y + 12.5, fg, 2.8)
        text(p, 20, y, badge - 21, 25, status, 12 if w >= 440 else 11, fg, True)
        offset = badge + (20 if w >= 480 else 10)
        step = 110 if w >= 510 else 90
        for i in range(2):
            x = offset + i * step
            value = f"{hit.center[i]:.1f}" if hit else "—"
            text(p, x, y, 15, 25, "XY"[i], 14, AXES[i], True, LEFT, True)
            text(
                p,
                x + 16,
                y - 1,
                step - 16,
                26,
                value + " px",
                15 if w >= 480 else 13,
                FG,
                True,
                LEFT,
                True,
            )
        if f:
            caption = f"{iw} × {ih}"
            if f.source != "demo" and f.fps:
                caption += f"   ·   {f.fps:.0f} fps"
            space = w - offset - 2 * step
            if space < 135:
                caption = f"{f.fps:.0f} fps" if f.source != "demo" and f.fps else f"{iw}×{ih}"
            elif space > 230:
                caption = self.origin + "   ·   " + caption
            adjusted = (
                f.source == "camera" and self.requested.size[0] and (iw, ih) != self.requested.size
            )
            text(
                p,
                w - space,
                y,
                space,
                25,
                caption,
                11 if space < 135 else 12,
                GOLD if adjusted else DIM,
                False,
                RIGHT,
            )
        p.end()


class CameraCombo(QComboBox):
    """窄窗口中省略过长名称。展开列表仍显示完整名称。"""

    def paintEvent(self, event):
        opt = QStyleOptionComboBox()
        self.initStyleOption(opt)
        area = self.style().subControlRect(QStyle.CC_ComboBox, opt, QStyle.SC_ComboBoxEditField, self)
        opt.currentText = self.fontMetrics().elidedText(
            opt.currentText, Qt.ElideRight, max(0, area.width() - 6)
        )
        p = QStylePainter(self)
        p.drawComplexControl(QStyle.CC_ComboBox, opt)
        p.drawControl(QStyle.CE_ComboBoxLabel, opt)
        p.end()


class CameraSettings(QDialog):
    """不锁住主窗口，用户可对照画面调整参数。"""

    def __init__(self, panel):
        super().__init__(panel)
        self.panel = panel
        self.setWindowTitle("PenScope · 相机设置")
        self.setMinimumWidth(446)
        self.setStyleSheet("""
            QDialog { background:#111a25; }
            QLabel#cameraTitle { font-size:18px; font-weight:600; }
            QLabel#cameraField { color:#b7c8db; font-size:12px; }
            QSpinBox { background:#192431; border:1px solid #314151; border-radius:6px; padding:5px; }
            QCheckBox { spacing:8px; }
            QCheckBox::indicator { width:16px; height:16px; border:1px solid #627991; border-radius:4px; background:#172230; }
            QCheckBox::indicator:checked { background:#54dfc0; border-color:#54dfc0; }
        """)
        col = QVBoxLayout(self)
        col.setContentsMargins(21, 18, 21, 18)
        col.setSpacing(12)
        title = row()
        title.addWidget(label("相机设置", "cameraTitle"))
        title.addStretch()
        self.count = label("")
        title.addWidget(self.count)
        col.addLayout(title)
        self.cameras = CameraCombo()
        self.cameras.view().setMinimumWidth(300)
        self.cameras.activated.connect(self.chosen)
        self.cameras.setMinimumWidth(215)
        self.cameras.setSizePolicy(QSizePolicy.Ignored, QSizePolicy.Fixed)
        self.cameras.setAccessibleName("可用摄像头")
        self.cameras.currentIndexChanged.connect(self.update_manual)
        self.refresh = QPushButton("重新扫描")
        self.refresh.setIcon(icon("reset", MINT))
        self.refresh.clicked.connect(panel.scan_now)
        self.next_lens = QPushButton("切换镜头")
        self.next_lens.clicked.connect(self.cycle)
        devices = row()
        devices.addWidget(self.cameras, 1)
        devices.addWidget(self.next_lens)
        devices.addWidget(self.refresh)
        col.addLayout(devices)
        self.manual = QSpinBox()
        self.manual.setRange(0, 99)
        self.manual.setPrefix("手动相机编号    ")
        self.manual.setToolTip("未能按名称打开时使用，按编号尝试 MSMF 和 DirectShow。")
        col.addWidget(self.manual)
        self.res = QComboBox()
        self.fps = QComboBox()
        self.rotate = QComboBox()
        self.res.setAccessibleName("请求分辨率")
        self.fps.setAccessibleName("请求帧率")
        self.rotate.setAccessibleName("顺时针旋转")
        self.res.currentIndexChanged.connect(lambda _: self.update_rates())
        self.rotate.addItems(["原方向", "顺时针 90°", "旋转 180°", "顺时针 270°"])
        self.mirror = QCheckBox("左右镜像")
        self.mirror.setStyleSheet("QCheckBox { min-height:31px }")
        for a, b, wa, wb in (
            ("分辨率", "帧率", self.res, self.fps),
            ("预览旋转", "预览翻转", self.rotate, self.mirror),
        ):
            labels = row(gap=14)
            fields = row(gap=14)
            for name, widget in ((a, wa), (b, wb)):
                labels.addWidget(label(name, "cameraField"), 1)
                fields.addWidget(widget, 1)
            col.addLayout(labels)
            col.addLayout(fields)
        self.carets = [Caret(x) for x in (self.cameras, self.res, self.fps, self.rotate)]
        self.cap_hint = label("", "cameraField")
        self.cap_hint.setWordWrap(True)
        col.addWidget(self.cap_hint)
        self.current = label("", "status")
        self.current.setWordWrap(True)
        col.addWidget(self.current)
        crop_line = row()
        self.crop_info = label("", "cameraField")
        crop_line.addWidget(self.crop_info, 1)
        self.crop_open = QPushButton("框选裁剪")
        self.crop_open.clicked.connect(panel.edit_crop)
        self.crop_open.setToolTip("显示当前来源的一帧完整画面，用鼠标选取显示范围")
        self.crop_open.setCursor(Qt.PointingHandCursor)
        self.crop_open.setAutoDefault(False)
        crop_line.addWidget(self.crop_open)
        self.vision_tuning = QPushButton("识别与曝光")
        self.vision_tuning.clicked.connect(panel.open_vision_tuning)
        self.vision_tuning.setAutoDefault(False)
        crop_line.addWidget(self.vision_tuning)
        col.addLayout(crop_line)
        tip = label("裁剪、旋转和镜像保留原图 XY。更换镜头或规格后会自动找点，请复核裁剪范围。")
        tip.setWordWrap(True)
        col.addWidget(tip)
        bar = row()
        reset = QPushButton("恢复默认")
        reset.clicked.connect(self.defaults)
        bar.addWidget(reset)
        bar.addStretch()
        cancel = QPushButton("取消")
        cancel.clicked.connect(self.reject)
        bar.addWidget(cancel)
        self.ok = QPushButton("应用")
        self.ok.clicked.connect(lambda: self.apply())
        bar.addWidget(self.ok)
        self.start_button = QPushButton("应用并打开")
        self.start_button.setObjectName("primary")
        self.start_button.clicked.connect(lambda: self.apply(start=True))
        bar.addWidget(self.start_button)
        for button in (reset, cancel, self.ok, self.next_lens, self.refresh, self.start_button):
            button.setAutoDefault(False)
            button.setCursor(Qt.PointingHandCursor)
        self.ok.setDefault(True)
        col.addLayout(bar)
        self.status_timer = QTimer(self)
        self.status_timer.timeout.connect(self.status)
        self.status_timer.setInterval(420)

    def status(self):
        panel = self.panel
        f = panel.preview.frame
        self.refresh.setEnabled(panel.scanner.thread is None)
        msg = "扫描失败，可按编号打开" if panel.scanner.error else f"发现 {len(panel.devices)} 台相机"
        self.count.setText("正在扫描…" if panel.scanner.thread else msg)
        self.count.setToolTip(panel.scanner.error)
        video = panel.stream is not None and panel.stream.kind == "video"
        active = panel.stream is not None
        self.start_button.setVisible(not active)
        if self.ok.objectName() != ("primary" if active else ""):
            self.ok.setObjectName("primary" if active else "")
            self.ok.style().unpolish(self.ok)
            self.ok.style().polish(self.ok)
        for control in (self.cameras, self.res, self.fps, self.manual):
            control.setEnabled(not video)
        self.next_lens.setEnabled(not video and len(panel.devices) > 1)
        if panel.prefs.warning:
            status = panel.prefs.warning
        elif video:
            status = "录像回放中，可旋转或镜像。请从主界面切换到相机。"
        elif f and f.source == "camera":
            h, w = f.image.shape[:2]
            fps = f"{f.fps:.1f} fps" if f.fps else "测量帧率中"
            status = f"实际画面    {w} × {h}    ·    {fps}"
        elif panel.stream and panel.stream.kind == "camera":
            status = panel.stream.retry_note or "正在打开相机…"
        elif not panel.devices and panel.scanned:
            status = "请插入相机后重新扫描，或尝试按编号打开。"
        else:
            status = "可直接打开相机，也可点「应用」只保存设置。"
        self.crop_open.setEnabled(f is not None)
        if f is None:
            crop_note = "打开画面后可裁剪"
        else:
            source = {"demo": "模拟画面", "video": "本地录像", "camera": "当前相机"}[f.source]
            x, y, r, b = panel.preview.bounds()
            area = f"已裁剪 {r - x} × {b - y}" if panel.preview.crop_box else "完整画面"
            crop_note = f"{source}   ·   {area}"
        self.crop_info.setText(crop_note)
        self.current.setText(status)

    def fill(self, key):
        self.cameras.blockSignals(True)
        self.cameras.clear()
        for d in self.panel.devices:
            self.cameras.addItem(f"{d.index} · {d.name}", d.key)
            self.cameras.setItemData(self.cameras.count() - 1, d.name, Qt.ToolTipRole)
        self.cameras.addItem("按编号手动打开", "manual")
        index = self.cameras.findData(key)
        if index < 0 and key and key not in ("video", "pending"):
            self.cameras.addItem("原设备已断开，请重新选择", "missing")
            index = self.cameras.count() - 1
        self.cameras.setCurrentIndex(max(index, 0))
        self.cameras.blockSignals(False)
        self.update_manual()
        self.status()

    def chosen(self, *_):
        self.awaiting_first_scan = False

    def cycle(self):
        n = len(self.panel.devices)
        if n > 1:
            i = self.cameras.currentIndex()
            self.cameras.setCurrentIndex((i + 1) % n if i < n else 0)

    def update_modes(self, mode=None):
        key = self.cameras.currentData()
        if mode is None:
            mode = CaptureMode(self.res.currentData() or (0, 0), self.fps.currentData() or 0)
        mode = self.panel.prefs.compatible(key, mode)
        sizes = self.panel.prefs.sizes_for(key)
        self.res.blockSignals(True)
        self.res.clear()
        for w, h in sizes:
            self.res.addItem(f"{w} × {h}" if w else "设备默认", (w, h))
        self.res.setCurrentIndex(sizes.index(mode.size))
        self.res.blockSignals(False)
        self.update_rates(mode.fps)

    def update_rates(self, rate=None):
        key = self.cameras.currentData()
        if rate is None:
            rate = self.fps.currentData()
            if self.fps.count() == 1:
                rate = None
        size = self.res.currentData() or (0, 0)
        rates = self.panel.prefs.rates_for(key, size)
        self.fps.clear()
        for hz in rates:
            self.fps.addItem(f"{hz} fps" if hz else "设备默认", hz)
        self.fps.setCurrentIndex(rates.index(rate) if rate in rates else len(rates) - 1)
        modes = self.panel.prefs.camera_modes.get(key)
        if modes:
            w, h = self.panel.prefs.sizes_for(key)[-1]
            hz = self.panel.prefs.rates_for(key, (w, h))[-1]
            self.cap_hint.setText(f"驱动最高规格    {w} × {h}    ·    {hz} fps")
        else:
            self.cap_hint.setText("通用预设，实际分辨率和帧率以打开后的画面为准。")

    def update_manual(self):
        self.update_modes()
        self.cameras.setToolTip(self.cameras.currentText())
        self.manual.setVisible(self.cameras.currentData() == "manual")
        self.ok.setEnabled(self.cameras.currentData() != "missing")
        self.start_button.setEnabled(self.ok.isEnabled())
        self.adjustSize()

    def set_values(self, mode, rotation, mirror):
        self.update_modes(mode)
        self.rotate.setCurrentIndex(rotation // 90)
        self.mirror.setChecked(mirror)

    def defaults(self):
        self.set_values(CaptureMode(), 0, False)

    def open_current(self):
        p = self.panel
        self.awaiting_first_scan = not p.scanned
        self.manual.setValue(p.manual_index)
        self.fill(p.device.currentData())
        self.set_values(p.prefs.mode, p.prefs.rotation, p.prefs.mirror)
        self.show()
        self.raise_()
        self.activateWindow()
        self.status_timer.start()

    def hideEvent(self, event):
        self.status_timer.stop()
        super().hideEvent(event)

    def apply(self, start=False):
        if not self.ok.isEnabled():
            return
        choice = self.cameras.currentData()
        mode = CaptureMode(self.res.currentData(), self.fps.currentData())
        self.accept()
        self.panel.apply_settings(
            choice, self.manual.value(), mode, self.rotate.currentIndex() * 90, self.mirror.isChecked()
        )
        if start and self.panel.stream is None:
            self.panel.open_selected()


class VisionTuningDialog(QDialog):
    """实时识别参数与相机驱动参数，直接作用于当前采集任务。"""

    def __init__(self, panel):
        super().__init__(panel)
        self.panel = panel
        self.setWindowTitle("PenScope · 白点识别与曝光")
        self.setMinimumWidth(420)
        self.setStyleSheet("""QDialog { background:#111a25; }
            QSpinBox,QDoubleSpinBox { background:#192431; border:1px solid #314151;
                border-radius:6px; padding:4px; }
            QLabel { color:#c6d6e7; }""")
        self.last_feedback = None
        self.loading = False
        col = QVBoxLayout(self)
        col.setContentsMargins(18, 14, 18, 14)
        col.setSpacing(7)
        col.addWidget(label("白点识别", "cameraTitle"))
        self.live = label("", "status")
        self.live.setWordWrap(True)
        col.addWidget(self.live)
        self.fields = {}

        def spin(key, low, high, step=1, decimal=False):
            field = QDoubleSpinBox() if decimal else QSpinBox()
            field.setRange(low, high)
            field.setSingleStep(step)
            field.setKeyboardTracking(False)
            if decimal:
                field.setDecimals(2)
            self.fields[key] = field
            field.valueChanged.connect(self.apply_vision)
            return field

        for names, controls in (
            (("起始亮度阈值", "最小反差"), (spin("threshold", 0, 255, 5), spin("contrast", 0, 255, 5))),
            (
                ("最小尺寸 / px", "最大尺寸 / px"),
                (spin("min_diameter", 3, 500), spin("max_diameter", 4, 700, 5)),
            ),
            (
                ("检测数字增亮", "（仅软件）"),
                (spin("digital_gain", 0.5, 3.0, 0.1, True), label("相机获取的原图不变")),
            ),
        ):
            line = row(gap=10)
            for name, widget in zip(names, controls):
                line.addWidget(label(name, "cameraField"))
                line.addWidget(widget, 1)
            col.addLayout(line)
        self.adaptive = QCheckBox("自适应阈值 + 快速跟踪")
        self.background = QCheckBox("静态背景排除")
        checks = row()
        checks.addWidget(self.adaptive)
        checks.addWidget(self.background)
        col.addLayout(checks)
        self.adaptive.toggled.connect(self.apply_vision)
        self.background.toggled.connect(self.apply_vision)
        line = row()
        self.record_background = QPushButton("记录空桌面")
        self.record_background.setObjectName("primary")
        self.record_background.clicked.connect(self.capture_background)
        self.clear_background = QPushButton("清除背景")
        self.clear_background.clicked.connect(lambda: self.panel.clear_white_background())
        self.crop_button = QPushButton("框选裁剪")
        self.crop_button.clicked.connect(panel.edit_crop)
        for widget in (self.record_background, self.clear_background, self.crop_button):
            widget.setAutoDefault(False)
            line.addWidget(widget)
        col.addLayout(line)
        self.bg_status = label("", "cameraField")
        self.bg_status.setWordWrap(True)
        col.addWidget(self.bg_status)
        col.addWidget(label("曝光与增益", "cameraTitle"))
        self.auto = QComboBox()
        self.auto.addItem("自动曝光", 1)
        self.auto.addItem("手动曝光", 0)
        self.exposure = QDoubleSpinBox()
        self.gain = QDoubleSpinBox()
        for field, value in ((self.exposure, -6), (self.gain, 0)):
            field.setRange(-10000, 100000)
            field.setDecimals(2)
            field.setSingleStep(1.0)
            field.setKeyboardTracking(False)
            field.setValue(value)
        self.exposure.setToolTip("曝光数值以驱动读回为准。应用曝光由驱动进入手动模式。")
        self.gain.setToolTip("增益为硬件参数。部分 USB 相机不支持调整。")
        self.property_buttons = []
        for caption, field, name, getter in (
            ("曝光模式", self.auto, "auto", self.auto.currentData),
            ("曝光 / 驱动单位", self.exposure, "exposure", self.exposure.value),
            ("增益 / 驱动单位", self.gain, "gain", self.gain.value),
        ):
            line = row()
            line.addWidget(label(caption, "cameraField"))
            line.addWidget(field, 1)
            apply = QPushButton("应用")
            apply.setAutoDefault(False)
            apply.clicked.connect(lambda checked=False, n=name, g=getter: self.apply_property(n, g()))
            line.addWidget(apply)
            self.property_buttons.append(apply)
            col.addLayout(line)
        line = row()
        self.read_properties = QPushButton("读取驱动参数")
        self.read_properties.clicked.connect(lambda: self.apply_property("read", None))
        self.read_properties.setAutoDefault(False)
        line.addWidget(self.read_properties)
        self.property_values = label("等待连接", "cameraField")
        self.property_values.setWordWrap(True)
        line.addWidget(self.property_values, 1)
        col.addLayout(line)
        self.property_status = label(
            "驱动读回决定是否生效。调曝光或增益后重新记录空桌面。", "cameraField"
        )
        self.property_status.setWordWrap(True)
        col.addWidget(self.property_status)
        done = QPushButton("完成")
        done.clicked.connect(self.accept)
        done.setAutoDefault(False)
        col.addWidget(done)
        self.timer = QTimer(self)
        self.timer.timeout.connect(self.status)

    def open_current(self):
        self.loading = True
        p = self.panel.prefs.white_tracking
        for key, field in self.fields.items():
            field.setValue(p[key])
        self.adaptive.setChecked(p["fallback"])
        self.background.setChecked(p["background"])
        self.loading = False
        self.last_feedback = None
        self.status()
        self.show()
        self.raise_()
        self.activateWindow()
        self.timer.start(160)

    def hideEvent(self, event):
        self.timer.stop()
        super().hideEvent(event)

    def apply_vision(self, *args):
        if self.loading:
            return
        values = {key: field.value() for key, field in self.fields.items()}
        values.update(fallback=self.adaptive.isChecked(), background=self.background.isChecked())
        self.panel.set_white_tracking(values)

    def capture_background(self):
        self.background.setChecked(True)
        self.panel.record_white_background()

    def apply_property(self, name, value):
        stream = self.panel.stream
        if stream and stream.kind == "camera":
            self.property_status.setText("已发送驱动请求，等待读回…")
            stream.request_property(name, value)

    def status(self):
        stream = self.panel.stream
        f = self.panel.preview.frame
        self.crop_button.setEnabled(f is not None)
        self.record_background.setEnabled(bool(stream and f and f.source in ("camera", "video")))
        self.clear_background.setEnabled(bool(stream))
        live_camera = bool(stream and stream.kind == "camera" and stream.confirmed)
        for button in (*self.property_buttons, self.read_properties):
            button.setEnabled(live_camera)
        if stream:
            self.bg_status.setText(
                "背景已记录 · " + ("排除启用" if self.background.isChecked() else "排除暂停")
                if stream.background_ready
                else "背景未记录。移开毛笔，保持画面稳定后记录空桌面。"
            )
            with stream.changed:
                detected = stream.latest
                times = list(stream.detection_times)
                feedback = stream.property_feedback.copy()
                marker = (id(stream), stream.property_feedback_id)
            if detected and detected.used_threshold is not None:
                tail = f" · P95 {np.percentile(times, 95):.1f} ms" if times else ""
                self.live.setText(
                    f"{detected.detection_method} · 实际阈值 {detected.used_threshold}"
                    f" · {detected.detection_ms:.1f} ms{tail}"
                )
            else:
                self.live.setText("等待当前检测结果")
            if marker != self.last_feedback:
                self.last_feedback = marker
                values = feedback.get("properties", {})
                exposure, gain, auto = values.get("exposure"), values.get("gain"), values.get("auto")
                if exposure is not None and not self.exposure.hasFocus():
                    self.exposure.setValue(exposure)
                if gain is not None and gain >= 0 and not self.gain.hasFocus():
                    self.gain.setValue(gain)
                if auto in (0.0, 1.0) and not self.auto.hasFocus():
                    self.auto.setCurrentIndex(0 if auto else 1)
                e = f"{exposure:g}" if exposure is not None else "—"
                g = f"{gain:g}" if gain is not None and gain >= 0 else "不可读"
                a = f"{auto:g}" if auto in (0.0, 1.0) else "—"
                self.property_values.setText(f"读回 曝光 {e} · 增益 {g} · 自动 {a}")
                if feedback.get("reports"):
                    report = feedback["reports"][-1]
                    actual = report["readback"]
                    state = (
                        "驱动拒绝/不支持"
                        if not report["accepted"]
                        else "驱动接受但读回值未达到设定"
                        if actual is None or abs(actual - report["request"]) > 0.01
                        else "驱动接受并读回"
                    )
                    self.property_status.setText(
                        f"{report['name']} {report['request']:g} → {state}，返回 {actual}"
                    )
        else:
            self.live.setText("打开相机后实时测量识别耗时。")
            self.bg_status.setText("尚未记录空桌面")
            self.property_values.setText("等待相机连接")


class VisionPanel(QFrame):
    """相机独立于 USB/模拟/回放。此处只显示，绝不把视觉坐标当作笔尖毫米数。"""

    def __init__(self, window):
        super().__init__()
        self.owner = window
        self.prefs = window.prefs
        self.setObjectName("footer")
        self.setMinimumWidth(380)
        self.stream = None
        self.retiring = []
        self.block_demo = False
        self.demo = None
        self.last_demo = None
        self.last_seen = 0.0
        self.source_name = ""
        self.devices = []
        self.scanner = DeviceScan(camera_list)
        self.empty_scans = 0
        self.last_scan = 0.0
        self.last_good_scan = 0.0

        self.manual_index = CAMERA_INDEX
        self.selection = ""
        self.scanned = False
        self.options = None
        self.tuning = None
        self.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Expanding)
        self.stack = QVBoxLayout(self)
        self.header = row(gap=6)
        self.logo = QLabel()
        self.logo.setPixmap(icon("target", MINT).pixmap(20, 20))
        self.title = label("白点跟踪")
        self.header.addWidget(self.logo)
        self.header.addWidget(self.title)
        self.device = CameraCombo()
        self.device.setAccessibleName("摄像头或本地录像")
        self.device.setSizePolicy(QSizePolicy.Ignored, QSizePolicy.Fixed)
        self.device.setMinimumWidth(72)
        self.device.view().setMinimumWidth(270)
        self.device.view().setTextElideMode(Qt.ElideRight)
        self.device.addItem("正在扫描…", "pending")
        self.caret = Caret(self.device)
        self.action = QPushButton("打开相机")
        self.learn = QPushButton("手动重选")
        self.learn.setToolTip("暂停自动查找，然后点击画面中的白点")
        self.action.setToolTip("相机独立于传感器模式。只在本机预览，不会保存视频。")
        self.reset = tool("reset", "清除锁定，重新自动查找白点", self.clear, size=17)
        self.editor = None
        self.demo_crop = None
        self.crop_button = QPushButton("裁剪")
        self.crop_button.setEnabled(False)
        self.crop_button.setToolTip("在当前完整画面上框选显示区域，可恢复全图")
        self.crop_button.clicked.connect(self.edit_crop)
        self.more = QPushButton("更多")
        self.more.setToolTip("更多相机选项 · 裁剪、镜头、分辨率、帧率、旋转、白点识别与曝光增益")
        self.more.setAccessibleName("更多相机设置")
        self.more.clicked.connect(self.open_settings)
        self.action.clicked.connect(self.toggle)
        self.learn.clicked.connect(self.toggle_reselect)
        self.device.activated.connect(self.choose)
        self.device.currentIndexChanged.connect(self.buttons)
        for widget in (self.device, self.action, self.learn, self.reset, self.crop_button, self.more):
            widget.setCursor(Qt.PointingHandCursor)
            self.header.addWidget(widget, int(widget is self.device))
        self.stack.addLayout(self.header)
        self.preview = DotPreview()
        self.preview.picked.connect(self.acquire)
        self.preview.set_orientation(self.prefs.rotation, self.prefs.mirror)
        self.stack.addWidget(self.preview, 1)
        self.adapt()
        self.buttons()
        self.timer = QTimer(self)
        self.timer.setTimerType(Qt.PreciseTimer)
        self.timer.timeout.connect(self.poll)
        self.timer.start(8)
        if cv2 is None:
            self.present(None, "OpenCV", "请安装 opencv-python-headless，或检查视觉运行库")
            self.action.setToolTip(OPENCV_ERROR)
        else:
            self.scan_now()

    def resizeEvent(self, event):
        super().resizeEvent(event)
        self.adapt()

    def adapt(self):
        compact = self.width() < 560 or self.height() < 261
        narrow = self.width() < 462
        m = 10 if compact else 15
        self.stack.setContentsMargins(m, 8 if compact else 11, m, 8 if compact else 11)
        self.stack.setSpacing(7 if compact else 10)
        self.header.setSpacing(4 if compact else 7)
        self.logo.setVisible(not narrow)
        self.title.setStyleSheet(
            "color:#eef4fc; font-size:%dpx; font-weight:600" % (14 if compact else 16)
        )
        self.reset.setFixedSize(24 if compact else 31, 30 if compact else 32)
        self.more.setIcon(QIcon() if narrow else icon("sliders", MINT))
        self.more.setIconSize(QSize(16, 16))
        self.crop_button.setVisible(self.width() >= 530)
        for widget in (self.device, self.action, self.learn, self.crop_button, self.more):
            widget.setStyleSheet(
                "font-size:12px; padding:0 5px; min-height:27px"
                if compact
                else "font-size:13px; padding:0 9px; min-height:30px"
            )

    def buttons(self):
        active = self.stream is not None
        key = self.device.currentData()
        video = (self.stream.kind == "video") if active else key == "video"
        self.action.setEnabled(cv2 is not None and (active or key not in ("pending", "missing", None)))
        self.device.setEnabled(cv2 is not None and key != "pending")
        self.more.setEnabled(cv2 is not None)
        self.device.setToolTip(self.device.currentText() + "\n切换相机时，采集中的旧镜头会先关闭。")
        self.action.setText(("关闭" if active else "打开") + ("录像" if video else "相机"))
        self.action.setObjectName("cameraStop" if active else "primary")
        self.action.style().unpolish(self.action)
        self.action.style().polish(self.action)
        self.tracking_controls(self.preview.frame)
        self.owner.update_camera_shortcut()

    def scan_now(self):
        if self.scanner.thread is None:
            self.last_scan = time.monotonic()
            self.scanner.start(4.0 if self.devices else 1.0)
        if self.options:
            self.options.status()

    def _collect_devices(self):
        if cv2 is None:
            return
        if self.device.view().isVisible() or (self.options and self.options.cameras.view().isVisible()):
            return  # 展开列表时保持条目位置不动
        now = time.monotonic()
        choices = self.scanner.take()
        if choices is None and not self.scanned and now - self.last_scan > 2.5:
            # 枚举慢时先给出手动编号入口，迟到的枚举结果仍可正常接收。
            self.scanned = True
            self.rebuild_choices()
        if choices is not None:
            if choices:
                self.empty_scans = 0
                self.last_good_scan = now
            else:
                self.empty_scans += 1
                self.scanner.next_due = now + min(3.0, self.empty_scans * 0.7)
                # 流仍在返回画面时，避免因一次空枚举把正在使用的镜头标成掉线。
                active = self.stream
                newest = active.raw if active and active.kind == "camera" else None
                if self.devices and (
                    (newest is not None and time.perf_counter() - newest.received < 0.6)
                    or (self.scanner.error and now - self.last_good_scan < 6)
                ):
                    choices = self.devices
            if not self.scanned or self.devices != choices:
                self.scanned = True
                self.devices = choices
                self.rebuild_choices()
                if self.options and self.options.isVisible():
                    key = self.options.cameras.currentData()
                    if key == "missing" or (key == "manual" and self.options.awaiting_first_scan):
                        key = self.device.currentData()
                    self.options.awaiting_first_scan = False
                    self.options.fill(key)
        if self.scanner.thread is None and now >= self.scanner.next_due:
            if (
                self.stream
                and self.stream.kind == "camera"
                and self.stream.confirmed
                and not (self.options and self.options.isVisible())
            ):
                # 正常取流不周期性重启 Media Foundation 枚举。打开设置仍可随时扫描。
                self.scanner.next_due = now + 2.0
            else:
                self.scan_now()

    def rebuild_choices(self):
        selected = self.selection
        keys = {d.key for d in self.devices}
        if selected not in ("video", "manual") and selected not in keys:
            if self.stream is not None and self.stream.key:
                selected = "missing"
            else:
                d = choose_camera(self.devices, self.prefs.camera_key)
                selected = d.key if d else "manual"
        self.device.blockSignals(True)
        self.device.clear()
        for d in self.devices:
            self.device.addItem(f"{d.index} · {d.name}", d.key)
            self.device.setItemData(self.device.count() - 1, d.name, Qt.ToolTipRole)
        if selected == "missing":
            self.device.addItem("设备已断开", "missing")
        if not self.devices or selected == "manual":
            prefix = (
                "未发现相机 · "
                if not self.devices and self.scanned and self.selection != "manual"
                else ""
            )
            self.device.addItem(f"{prefix}手动 {self.manual_index}", "manual")
        self.device.addItem("本地录像", "video")
        self.device.setCurrentIndex(self.device.findData(selected))
        self.device.blockSignals(False)
        self.buttons()

    def select_crop(self, bounds):
        """主画面只显示裁剪框内。具名摄像头跨会话保存，其余来源临时使用。"""
        bounds = valid_crop(bounds)
        if self.stream and self.stream.key:
            key = self.stream.key
            if bounds:
                self.prefs.crops[key] = bounds
            else:
                self.prefs.crops.pop(key, None)
            self.prefs.save()
        elif not self.stream:
            self.demo_crop = bounds
        self.preview.crop_box = bounds
        if self.stream:
            self.stream.set_crop(bounds)
            current = self.preview.frame
            if current and current.hit and not self.preview.visible_hit():
                self.present(replace(current, phase="auto", hit=None), self.source_name)
        self.preview.trail.clear()
        self.preview.update()
        self.crop_button.setText("已裁剪" if bounds else "裁剪")
        if self.options and self.options.isVisible():
            self.options.status()

    def edit_crop(self):
        if self.preview.frame is None or self.editor:
            return
        # 仅在用户显式进入裁剪编辑时显示一帧完整画面。
        parent = (self.tuning if self.tuning and self.tuning.isVisible()
                  else self.options if self.options and self.options.isVisible() else self)
        dlg = CropDialog(self.preview, parent)
        self.editor = dlg
        dlg.finished.connect(self.crop_finished)
        dlg.show()

    def crop_finished(self, result):
        dlg = self.editor
        self.editor = None
        if dlg and result == QDialog.Accepted and self.preview.frame is not None:
            self.select_crop(dlg.canvas.raw_bounds())

    def open_vision_tuning(self):
        if self.tuning is None:
            self.tuning = VisionTuningDialog(self)
        self.tuning.open_current()

    def set_white_tracking(self, settings):
        self.prefs.white_tracking = white_settings(settings)
        self.prefs.save()
        if self.stream:
            self.stream.set_tracking(self.prefs.white_tracking)

    def record_white_background(self):
        if self.stream and self.stream.raw is not None:
            self.stream.set_background("record")

    def clear_white_background(self):
        if self.stream:
            self.stream.set_background("clear", None)

    def open_settings(self):
        if self.options is None:
            self.options = CameraSettings(self)
        self.options.open_current()
        self.scan_now()

    def apply_settings(self, choice, index, mode, rotation, mirror):
        active = self.stream
        self.prefs.mode = mode
        self.prefs.rotation = rotation
        self.prefs.mirror = mirror
        self.preview.set_orientation(rotation, mirror)
        self.prefs.save()
        if self.prefs.warning:
            self.more.setToolTip(self.prefs.warning)
        if active and active.kind == "video":
            return  # 录像保持原始尺寸和播放进度
        if choice == "manual":
            self.manual_index = index
        self.selection = choice
        self.rebuild_choices()
        if active and (
            active.mode != mode
            or (active.key or "manual") != choice
            or (choice == "manual" and active.source != index)
        ):
            self.open_selected()

    def choose(self, index):
        choice = self.device.itemData(index)
        if choice in ("pending", "missing", None):
            return
        if self.stream is None:
            self.selection = choice
            return
        old = "video" if self.stream.kind == "video" else (self.stream.key or "manual")
        if old != choice:
            self.open_selected()

    def toggle(self):
        if self.stream:
            self.finish()
        else:
            self.open_selected()

    def open_selected(self):
        key = self.device.currentData()
        if key == "video":
            folder = VISION_RUNTIME.parent / "run"
            path, _ = QFileDialog.getOpenFileName(
                self,
                "用本地录像测试跟踪",
                str(folder if folder.is_dir() else SCRIPT_DIR),
                "本地录像 (*.avi *.mp4 *.mkv *.mov *.m4v *.wmv)",
            )
            if path:
                self.start(Path(path))
            else:
                self.rebuild_choices()
        elif key == "manual":
            self.start(self.manual_index)
        else:
            device = next((d for d in self.devices if d.key == key), None)
            if device:
                self.start(device.index, device.key)

    def start(self, source, key=""):
        if cv2 is None:
            return
        if self.options and self.options.isVisible():
            self.options.reject()
        if self.stream:
            self.finish()
        video = isinstance(source, Path)
        self.selection = "video" if video else key or "manual"
        if not video and not key:
            self.manual_index = source
        self.source_name = "录像回放" if video else ("相机实时" if key else f"相机 {source} · 实时")
        self.block_demo = False
        self.demo = self.last_demo = None
        # 后台等待旧设备释放。界面和 USB 采样在重开期间仍保持响应。
        readers = tuple(old.reader for old in self.retiring if old.reader.is_alive())
        mode = self.prefs.compatible(key, self.prefs.mode)
        self.preview.crop_box = self.prefs.crops.get(key) if key else None
        self.stream = VisionStream(source, mode, key, readers)
        self.stream.set_tracking(self.prefs.white_tracking)
        self.stream.set_crop(self.preview.crop_box)
        self.last_seen = time.perf_counter()
        self.rebuild_choices()
        title = "正在读取录像…" if video else f"正在打开相机 {source}…"
        self.present(None, "正在连接", title)
        self.stream.start()

    def finish(self, message=""):
        if self.editor:
            self.editor.reject()
        if self.stream is not None:
            self.stream.close()
            self.retiring.append(self.stream)
            self.stream = None
        self.block_demo = True
        self.present(None, "预览已停止" if message else "相机已关闭", message)
        self.rebuild_choices()

    def present(self, frame, origin, message=""):
        if frame and frame.source == "demo":
            self.preview.crop_box = self.demo_crop
        if frame is None and self.editor:
            self.editor.reject()
        self.preview.present(frame, origin, message)
        self.crop_button.setEnabled(frame is not None)
        caption = "已裁剪" if frame and self.preview.crop_box else "裁剪"
        if self.crop_button.text() != caption:
            self.crop_button.setText(caption)
        self.tracking_controls(frame)
        self.owner.tip.video(self.owner, self, frame)
        if hasattr(self.owner, "tip_panel"):
            self.owner.tip.update(time.perf_counter(), self.preview)
            self.owner.tip_panel.refresh()
        handle_vision(self.owner, frame)
        if frame is not None and frame.used_threshold is not None:
            self.preview.setToolTip(
                f"{frame.detection_method} · 实际阈值 {frame.used_threshold} · {frame.detection_ms:.2f} ms。"
                "原图像素 XY，点击白点可重新锁定。"
            )

    def sensor_changed(self):
        self.demo = self.last_demo = None
        if cv2 is not None and self.stream is None:
            self.block_demo = False
            self.present(None, "相机已关闭")
        if self.owner.mode == "replay":
            self.owner.tip.drop("回放无同步数据")

    def tracking_controls(self, frame):
        active = frame is not None
        picking = active and frame.phase in ("manual", "try_again")
        self.learn.setEnabled(active)
        caption = "恢复自动" if picking else "手动重选"
        if self.learn.text() != caption:
            self.learn.setText(caption)
            self.learn.setToolTip(
                "取消点选，恢复自动查找" if picking else "暂停自动查找，然后点击画面中的白点"
            )
        self.reset.setEnabled(active and not picking)

    def toggle_reselect(self):
        f = self.preview.frame
        if f is None:
            return
        if f.phase in ("manual", "try_again"):
            self.clear()
            return
        if self.stream:
            self.stream.request(manual=True)
            self.present(replace(f, phase="manual", hit=None), self.source_name)
        elif self.demo:
            self.present(self.demo.session.process(f, command=(None, None, True)), "模拟画面")

    def acquire(self, point):
        frame = self.preview.frame
        if frame is None:
            return
        if self.stream:
            self.stream.request(frame, point)
            self.present(replace(frame, phase="learning", hit=None), self.source_name)
        elif self.demo:
            marked = self.demo.session.process(frame, command=(frame, point, False))
            self.present(marked, "模拟画面")

    def clear(self):
        """清除人工选择，重新从可见区域寻找白点。"""
        if self.stream:
            self.stream.request()
            frame = self.preview.frame
            if frame:
                self.present(replace(frame, phase="auto", hit=None), self.source_name)
        elif self.demo:
            self.demo = self.last_demo = None
            self.poll()

    def consume_marks(self):
        """真实检测结果独立于预览刷新，逐个交给现有时钟与笔尖模型。"""
        t = self.owner.tip
        stream = self.stream
        if not (stream and t.static and t.camera and t.camera[0] is stream
                and t.camera[2] == stream.attempts):
            return
        marks = stream.take_marks(math.inf)
        for stamp, size, hit in marks:
            if size == t.camera[1]:
                t.ruler_observation(stamp, hit)
        if marks:
            t.update(time.perf_counter(), self.preview)
            if hasattr(self.owner, "tip_panel"):
                self.owner.tip_panel.refresh()

    def poll(self):
        self._collect_devices()
        if self.retiring:
            self.retiring = [s for s in self.retiring if s.reader.is_alive() or s.detector.is_alive()]
        s = self.stream
        if s is not None:
            if s.stop.is_set():
                self.finish(s.message)
                return
            now = time.perf_counter()
            if s.retry_note:
                if self.preview.frame is not None or self.preview.message != s.retry_note:
                    self.present(None, self.source_name, s.retry_note)
                    self.last_seen = now
                return
            frame = s.preview_frame(now)
            old = self.preview.frame
            if old is not None and frame is not None and old.source == frame.source:
                if old.number > frame.number and old.phase != "processing" and now - old.received < 0.55:
                    self.consume_marks()
                    return
                if (
                    old.number == frame.number
                    and old.phase == frame.phase
                    and not old.hit
                    and not frame.hit
                    and now - old.received < 0.55
                ):
                    self.consume_marks()
                    return
            if frame is not None and now - frame.received < 0.55:
                if self.preview.frame is not frame:
                    if not s.confirmed and frame.source == "camera":
                        s.confirmed = True
                        self.preview.requested = s.mode
                        if s.key and self.prefs.camera_key != s.key:
                            self.prefs.camera_key = s.key
                            self.prefs.save()
                        h, w = frame.image.shape[:2]
                        msg = f"实际分辨率 {w} × {h}。"
                        if s.mode.size[0] and s.mode.size != (w, h):
                            msg += f"设备未采用请求的 {s.mode.size[0]} × {s.mode.size[1]}。"
                        self.device.setToolTip(self.device.currentText() + "\n" + msg)
                    self.present(frame, self.source_name)
                    self.last_seen = now
            elif self.preview.frame is not None and now - self.preview.frame.received >= 0.55:
                self.present(None, self.source_name, "画面中断，正在等待新帧")
            elif now - self.last_seen > 12:
                self.finish("等待画面超时，请检查设备或选择其他相机")
            self.consume_marks()
        elif self.owner.mode == "demo" and not self.block_demo and cv2 is not None:
            key = (int(self.owner.elapsed * 30 + 1e-7), self.owner._motion)
            if self.last_demo == key:
                return
            self.last_demo = key
            try:
                if self.demo is None:
                    self.demo = DemoMarker()
                frame = self.demo.render(self.owner.elapsed, self.owner._motion, self.owner.scene.pose)
                self.present(frame, "模拟画面")
            except Exception as exc:
                self.finish(f"模拟画面不可用（{type(exc).__name__}）")

    def shutdown(self):
        if self.options:
            self.options.close()
        if self.tuning:
            self.tuning.close()
        self.timer.stop()
        self.finish()
        for stream in self.retiring:
            stream.join()
        self.retiring.clear()


class SweepGuide(QWidget):
    """四向进度围绕预览方向排列。中心小点为标记与 IMU 估计的摆动方向。"""

    def __init__(self):
        super().__init__()
        self.setFixedHeight(202)
        self.levels = (0, 0, 0, 0)
        self.pointer = None
        self.note = "等待开始"
        self.count = ""
        self.setToolTip(
            "前、后、左、右对应相机预览的上、下、左、右。每侧进度取多帧有效摆幅，满格后还会检查同步和支点误差。"
        )

    def display(self, levels, vector, note, count):
        self.levels = tuple(map(int, levels))
        self.pointer = vector
        self.note, self.count = note, count
        self.setAccessibleName(
            note
            + "。"
            + "，".join(f"{name[0]}方 {value}%" for name, value in zip(SWEEP_NAMES, self.levels))
        )
        self.update()

    def paintEvent(self, event):
        p = QPainter(self)
        p.setRenderHint(QPainter.Antialiasing)
        w, h = self.width(), self.height()
        cx, cy = w / 2, h / 2
        box(p, QRectF(0.5, 0.5, w - 1, h - 1), "#0d1825", 11, "#293d50")
        color = (
            MINT
            if self.note in ("四向已校准", "快速复核通过")
            else GOLD
            if self.note in ("确认放弃？", "校验未通过", "已暂停", "等待设备", "等待同步")
            else BLUE
        )
        dot(p, 16, 17, color, 3)
        text(p, 26, 5, 128, 24, self.note, 12, color, True)
        text(p, w - 144, 5, 129, 24, self.count, 12, DIM, False, RIGHT)
        p.setBrush(Qt.NoBrush)
        for r in (24, 46):
            p.setPen(QPen(QColor("#2c465c"), 1.0, Qt.DashLine if r == 24 else Qt.SolidLine))
            p.drawEllipse(QPointF(cx, cy), r, r)
        line(p, (cx - 79, cy), (cx + 79, cy), "#314e64")
        line(p, (cx, cy - 51), (cx, cy + 51), "#314e64")
        for x, y in [(0, -1), (0, 1), (-1, 0), (1, 0)]:
            line(p, (cx + x * 41, cy + y * 41), (cx + x * 49, cy + y * 49), "#658198", 2)
        dot(p, cx, cy, "#d4e2ef", 3)
        if self.pointer is not None:
            dx, dy = self.pointer * 36 / SWEEP_TARGET
            k = max(1, math.hypot(dx, dy) / 44)
            x, y = cx + dx / k, cy - dy / k
            line(p, (cx, cy), (x, y), MINT, 1.7)
            dot(p, x, y, "#214d51", 10)
            dot(p, x, y, MINT, 5)
        positions = ((cx - 56, 8), (cx - 56, h - 47), (24, cy - 21), (w - 136, cy - 21))
        for i, (x, y) in enumerate(positions):
            value = self.levels[i]
            ink = MINT if value >= 100 else GOLD if value else DIM
            text(p, x, y, 52, 24, SWEEP_NAMES[i], 14, FG, True)
            text(p, x + 48, y, 64, 24, f"{value}%", 16, ink, True, RIGHT, True)
            box(p, QRectF(x, y + 29, 112, 6), "#293e52", 3)
            if value:
                box(p, QRectF(x, y + 29, max(4, 112 * value / 100), 6), ink, 3)
        p.end()


class TipDialog(QDialog):
    """非阻塞校准面板。方向跟随预览，只有同步和支点检查都通过才启用定位。"""

    def __init__(self, window):
        super().__init__(window)
        self.owner = window
        self.tip = window.tip
        self.setWindowTitle("PenScope · 笔尖定位校准")
        self.setFixedWidth(510)
        layout = QVBoxLayout(self)
        layout.setContentsMargins(19, 15, 19, 15)
        layout.setSpacing(9)
        title = label("固定笔尖，自由摆动笔杆")
        title.setStyleSheet("font-size:19px;font-weight:600;color:#f4f8ff;")
        layout.addWidget(title)
        layout.addWidget(label("不限时，顺序不限。方向跟随相机预览，画面上方为前。", "status"))
        measures = row(gap=16)
        fields = []
        for caption, hint in (
            ("毛笔长度", "白点中心到未弯曲的笔尖"),
            ("相机高度", "镜头光心到纸面的垂直距离"),
        ):
            col = QVBoxLayout()
            col.setSpacing(6)
            col.addWidget(label(caption + "  /  mm", "status"))
            edit = QDoubleSpinBox()
            edit.setRange(0, 10000)
            edit.setDecimals(1)
            edit.setSingleStep(1.0)
            edit.setSpecialValueText("请输入")
            edit.setButtonSymbols(QDoubleSpinBox.NoButtons)
            edit.setMinimumHeight(38)
            edit.setStyleSheet("font-size:16px;font-weight:600;")
            edit.setAccessibleName(caption + "，单位毫米")
            edit.valueChanged.connect(self.refresh)
            fields.append(edit)
            col.addWidget(edit)
            col.addWidget(label(hint))
            measures.addLayout(col, 1)
        self.length, self.height = fields
        layout.addLayout(measures)
        self.guide = SweepGuide()
        layout.addWidget(self.guide)
        help_text = label(
            "先悬空放稳，点「笔头归零」。保持白点可见，笔尖轻抵同一点。\n从约 8° 的倾角开始，左右、前后变速往返，笔尖不要滑动或压弯。",
            "status",
        )
        help_text.setStyleSheet("font-size:13px;color:#afc1d6;")
        self.instructions = QStackedWidget()
        self.instructions.setFixedHeight(39)
        self.instructions.addWidget(help_text)
        self.checks = label("")
        self.checks.setAlignment(Qt.AlignCenter)
        self.checks.setFixedHeight(38)
        self.checks.setStyleSheet(
            "background:#16293a; border:1px solid #294558; border-radius:6px; color:#cfe6fb; font-size:13px; font-weight:600;"
        )
        self.instructions.addWidget(self.checks)
        layout.addWidget(self.instructions)
        self.message = label("")
        self.message.setFixedHeight(46)
        self.message.setWordWrap(True)
        self.message.setToolTip(
            "正时差表示图像较晚到达，单位为毫秒。P95 是校准时 95% 的点距支点的距离上限，不能代替实际书写误差。"
        )
        layout.addWidget(self.message)
        controls = row()
        self.save_button = QPushButton("保存尺寸")
        self.save_button.clicked.connect(self.save)
        self.close_button = QPushButton("关闭")
        self.close_button.clicked.connect(self.reject)
        self.discard = QPushButton("放弃本轮")
        self.discard.setToolTip("点击后需要再次确认，放弃本轮不会生成新标定")
        self.discard.clicked.connect(self.discard_sweep)
        self.discard.hide()
        self.was_active = False
        self.finishing = None
        self.confirm_until = self.close_at = 0.0
        self.quick = QPushButton("快速复核")
        self.quick.setToolTip("同一安装可以复用镜头比例。任选一组相反方向来回摆动，重新测量航向和时差。")
        self.quick.clicked.connect(self.verify_previous)
        self.quick.hide()
        self.start = QPushButton("开始四向校准")
        self.start.setObjectName("primary")
        self.start.setMinimumWidth(132)
        self.start.clicked.connect(self.toggle)
        for button in (self.save_button, self.discard, self.quick, self.close_button, self.start):
            button.setAutoDefault(False)
            button.setCursor(Qt.PointingHandCursor)
        controls.addWidget(self.save_button)
        controls.addWidget(self.discard)
        controls.addWidget(self.quick)
        controls.addStretch()
        controls.addWidget(self.close_button)
        controls.addWidget(self.start)
        layout.addLayout(controls)
        self.timer = QTimer(self)
        self.timer.setInterval(100)
        self.timer.timeout.connect(self.refresh)

    def showEvent(self, event):
        super().showEvent(event)
        self.saved = ""
        L, H = self.tip.prefs.tip_size or (0.0, 0.0)
        self.length.setValue(L)
        self.height.setValue(H)
        self.timer.start()
        self.refresh()

    def hideEvent(self, event):
        self.timer.stop()
        self.confirm_until = 0.0
        self.was_active = False
        self.finishing = None
        self.tip.pause_sweep()
        super().hideEvent(event)

    def save(self):
        prefs = self.tip.prefs
        dims = (self.length.value(), self.height.value())
        if self.tip.sweep is not None or not 0 < dims[0] < dims[1]:
            return False
        if dims != prefs.tip_size:
            prefs.tip_size = dims
            if not self.tip.demo:
                self.tip.invalidate()
                self.tip.load_ruler()
                self.tip.load_profile()
            prefs.save()
            self.saved = prefs.warning or "尺寸已保存"
        self.refresh()
        return True

    def toggle(self):
        t = self.tip
        now = time.perf_counter()
        self.confirm_until = 0.0
        if t.sweep is not None:
            if t.work is not None:
                return
            if t.started is None:
                t.resume_sweep(now)
            elif (
                self.check_requested and t.sweep.enough_samples() and t.sweep.total > t.sweep.last_trial
            ):
                t._fit(now)
            elif not self.check_requested and not t.sweep.fit_kind():
                t.pause_sweep()
        elif self.was_active or self.finishing:
            # 校验完成与界面刷新之间可能相差一帧。迟到的点击不能重新开始一轮。
            if t.calibration is not None:
                self.accept()
                return
        elif self.save():
            t.begin(now)
        self.refresh()

    def discard_sweep(self):
        t = self.tip
        if t.sweep is None or t.work is not None:
            self.refresh()
            return
        now = time.perf_counter()
        if now < self.confirm_until:
            self.was_active = False
            self.confirm_until = 0.0
            t.cancel_sweep()
        else:
            self.confirm_until = now + 4.0
        self.refresh()

    def verify_previous(self):
        if self.save():
            self.tip.begin(time.perf_counter(), quick=True)
        self.refresh()

    def sweep_info(self, t, ready, now):
        s = t.sweep
        count, span = s.requirements()
        have = len(s.bank)
        done = int((s.levels == 100).sum())
        if s.prior is not None and s.fit_kind() != "full":
            best = int((s.levels.reshape(2, 2) == 100).sum(axis=1).max())
            coverage = f"相对方向 {best}/2"
        else:
            coverage = f"方向覆盖 {done}/4"
        time_value = math.floor(s.span * 100) / 100
        frames = f"同步帧 {have}/{count}" if have < count else f"同步帧 {have} 达标"
        duration = (
            f"跨度 {time_value:.2f}/{span:g} 秒" if s.span < span else f"跨度 {time_value:.2f} 秒达标"
        )
        self.checks.setText(f"{coverage}    ·    {frames}    ·    {duration}")
        if t.work is not None and s.timing_issue is None:
            return "自动校验中", "正在核对时差、空间比例和支点偏差\n通过后将自动应用并返回主界面", BLUE
        if now < self.confirm_until:
            return (
                "确认放弃？",
                "再次点「确认放弃」将删除本轮样本\n如需保留进度，请点「保留并收起」",
                GOLD,
            )
        if t.started is None:
            return (
                "已暂停",
                "进度保留在本次连接中。"
                + (ready or "回到同一支点后点「继续采集」")
                + "\n"
                + (s.retry or "如果换了支点，请放弃本轮，再重新校准"),
                GOLD,
            )
        if s.timing_issue is not None and s.fit_kind():
            issue = s.timing_issue
            if issue.kind == "edge":
                action = (
                    "相机先试 1280 × 720、30 fps，重新打开后再校准"
                    if issue.delay > 0
                    else "请检查 USB 数据是否持续更新，再做一次变速往返"
                )
            elif issue.kind == "drift":
                action = "固定笔尖，慢慢左倾、停半秒，再快些摆到右侧"
            else:
                action = "左倾 → 停半秒 → 向右摆 → 回正，保持笔尖不动"
            return (
                ("正在复核" if t.work is not None else "校验未通过"),
                s.retry + "\n" + (ready or action),
                GOLD,
            )
        if s.retry and s.fit_kind():
            detail = ready or (
                "再采一组往返，或补齐四向重新校准"
                if s.prior is not None
                else "已保留样本，补采后自动重新校验"
            )
            return "校验未通过", s.retry + "\n" + detail, GOLD
        if ready:
            return "等待设备", ready + " · 本轮进度已保留\n恢复后请在同一支点继续", GOLD
        if now - s.last_stamp > 0.8 and now - t.started > 1.0:
            return (
                "等待同步",
                "白点和 IMU 暂时无法配对，请检查姿态和数据连续性\n请将笔杆竖起，保持白点可见",
                GOLD,
            )
        if not s.fit_kind():
            return (
                ("快速复核" if s.prior is not None else "自由摆动"),
                s.guide() + "\n百分比表示各方向摆幅，校验通过后自动返回",
                MINT,
            )
        if have < count or s.span < span:
            return (
                "方向已齐",
                "正在补齐同步数据，请保持白点可见，笔尖不动\n采够后自动校验，无需再加大摆幅",
                BLUE,
            )
        return "方向已齐", "同步样本已够，即将自动校验\n请保持笔尖轻抵同一点", BLUE

    def refresh(self):
        w, t = self.owner, self.tip
        now = time.perf_counter()
        L, H = self.length.value(), self.height.value()
        dirty = t.prefs.tip_size != (L, H)
        if dirty:
            self.saved = ""
        valid = 0 < L < H
        ready = t.readiness(now)
        if w.mode != "usb" or not w.serial:
            ready = "请切换到 USB 实时，连接串口并打开相机"
        elif w.imu_calibrator is not None:
            ready = "等待 IMU 静置校准结束"
        s = t.sweep
        active = s is not None
        if self.was_active and not active and t.calibration is not None:
            self.finishing = t.calibration
            self.close_at = now + 1.6
        self.was_active = active
        if self.finishing is not None and self.finishing is not t.calibration:
            self.finishing = None
        if self.finishing is not None and now >= self.close_at:
            self.accept()
            return
        locked = active or self.finishing is not None
        self.length.setEnabled(not locked)
        self.height.setEnabled(not locked)
        self.save_button.setVisible(not locked)
        self.save_button.setEnabled(valid and dirty and not locked)
        self.discard.setVisible(active)
        self.discard.setEnabled(active and t.work is None)
        self.discard.setText("确认放弃" if now < self.confirm_until else "放弃本轮")
        self.close_button.setVisible(self.finishing is None)
        self.close_button.setText("保留并收起" if active else "关闭")
        self.instructions.setCurrentIndex(1 if active else 0)
        reusable = t.saved_matrix is not None and not dirty and not active and not t.calibration
        self.quick.setVisible(reusable)
        self.quick.setEnabled(reusable and not ready)
        color = DIM
        levels = (0, 0, 0, 0)
        pointer = None
        note = "准备校准"
        count = "不限时"
        self.check_requested = False
        if not active:
            self.start.setEnabled(valid and not ready)
            self.start.setText("重新校准" if t.calibration and not dirty else "开始四向校准")
        if active:
            checking = t.work is not None
            paused = t.started is None
            if checking:
                action, enabled = "校验中…", False
            elif paused:
                action, enabled = "继续采集", not ready
            elif not s.fit_kind():
                action, enabled = "暂停采集", True
            elif not s.enough_samples():
                action, enabled = "等待同步", False
            elif s.total <= s.last_trial:
                action, enabled = "等待补采", False
            else:
                self.check_requested = True
                action, enabled = "立即校验", True
            self.start.setEnabled(enabled)
            self.start.setText(action)
            levels = s.levels
            pointer = None if ready or paused or now - s.last_stamp > 0.55 else s.pointer
            count = f"第 {s.attempt_count} 次校验" if s.timing_issue else f"已采 {s.total} 帧"
            note, info, color = self.sweep_info(t, ready, now)
        elif not valid:
            info = "请填写两个尺寸，相机高度应大于毛笔长度。"
            color = GOLD
        elif isinstance(t.calibration, RulerMap) and not dirty:
            note = "直尺定位生效中"
            info = "开始摆动校准会切换模式，放弃本轮可恢复直尺定位。"
            color = BLUE
        elif t.calibration and not dirty:
            fit = t.calibration
            quick = t.profile_note == "快速复核通过"
            note = "快速复核通过" if quick else "四向已校准"
            levels = t.completed if quick else (100, 100, 100, 100)
            count = f"采用 {fit.count} 帧"
            tail = ready or (t.wait_message() if t.origin is None else "首次落笔已定零，继续使用即可")
            info = f"校准完成，已应用  ·  时差 {fit.lag * 1000:+.0f} ms  ·  支点 P95 {fit.residual:.2f} mm\n{tail}"
            if t.profile_note and not quick and not ready:
                info += "  ·  " + t.profile_note
            color = GOLD if ready else MINT
            if self.finishing is not None:
                self.start.setEnabled(True)
                self.start.setText("完成并返回")
        elif reusable:
            note = "已找到记录"
            info = "同一安装可点「快速复核」，左右或前后往返即可\n" + (
                ready or "镜头位置、变焦或笔杆安装有变动，请重新做四向校准"
            )
            color = GOLD if ready else BLUE
        elif t.feedback and not dirty:
            info = t.feedback + ("\n" + ready if ready else "")
            color = GOLD
        else:
            info = (self.saved + "\n" if self.saved else "") + (
                ready or "设备就绪，请将笔尖轻抵纸面，点击开始四向校准"
            )
            color = DIM if ready else MINT
        self.guide.display(levels, pointer, note, count)
        if self.message.text() != info:
            self.message.setStyleSheet(f"color:{color};font-size:13px;")
            self.message.setText(info)


class RulerCanvas(QWidget):
    """冻结裁剪后的画面。点击反变换回全图坐标，保留原图精度和光心。"""

    changed = Signal()

    def __init__(self, preview):
        super().__init__()
        src = preview.frame.image
        h, w = src.shape[:2]
        x, y, r, b = preview.bounds()
        self.offset = np.array([x, y])
        self.span = np.array([r - x, b - y])
        self.transform = preview_transform(QPointF(0.5, 0.5), preview.rotation, preview.mirror)
        img = QImage(src.data, w, h, src.strides[0], QImage.Format_BGR888)
        self.image = img.copy(x, y, r - x, b - y).transformed(
            preview_transform(QPointF(), preview.rotation, preview.mirror)
        )
        self.points = []
        self.cursor_pos = None
        self.setMouseTracking(True)
        self.setCursor(Qt.CrossCursor)
        self.setMinimumSize(320, 170)
        self.setAccessibleName("依次点击直尺上 A、B 两个刻度，右键撤回")

    def target(self):
        return fit_image(
            QRectF(self.rect()).adjusted(3, 3, -3, -3), self.image.width(), self.image.height()
        )

    def to_pixel(self, pos):
        area = self.target()
        if not area.contains(pos):
            return None
        t = QPointF((pos.x() - area.x()) / area.width(), (pos.y() - area.y()) / area.height())
        v = self.transform.inverted()[0].map(t)
        return self.offset + np.clip(self.span * [v.x(), v.y()] - 0.5, 0, self.span - 1)

    def to_view(self, pixel):
        v = self.transform.map(QPointF(*((pixel - self.offset + 0.5) / self.span)))
        area = self.target()
        return (area.x() + area.width() * v.x(), area.y() + area.height() * v.y())

    def undo(self):
        if self.points:
            self.points.pop()
            self.changed.emit()
            self.update()

    def mousePressEvent(self, event):
        if event.button() == Qt.RightButton:
            self.undo()
            return
        pos = self.to_pixel(event.position())
        if event.button() == Qt.LeftButton and pos is not None:
            if len(self.points) < 2:
                self.points.append(pos)
            else:
                self.points[1] = pos
            self.changed.emit()
            self.update()

    def mouseMoveEvent(self, event):
        self.cursor_pos = event.position()
        self.update()

    def leaveEvent(self, event):
        self.cursor_pos = None
        self.update()

    def paintEvent(self, event):
        p = QPainter(self)
        p.setRenderHint(QPainter.Antialiasing)
        p.setRenderHint(QPainter.SmoothPixmapTransform)
        area = self.target()
        box(p, QRectF(self.rect()), "#08111c", 8)
        p.drawImage(area, self.image)
        pts = [self.to_view(v) for v in self.points]
        if len(pts) == 2:
            line(p, *pts, "#102230", 4)
            line(p, *pts, MINT, 2)
        for i, (x, y) in enumerate(pts):
            c = (MINT, GOLD)[i]
            dot(p, x, y, "#071420", 5)
            dot(p, x, y, c, 3)
            x0 = max(1, min(x - 13, self.width() - 27))
            y0 = y - 35 if y > 37 else y + 9
            box(p, QRectF(x0, y0, 26, 25), "#0b1925", 5, c)
            text(p, x0, y0, 26, 25, "AB"[i], 14, c, True, CENTER)
        pos = self.cursor_pos
        if pos is not None and area.contains(pos):
            # 放大镜从冻结的原始像素读图，放到鼠标另一侧。
            x = (pos.x() - area.x()) * self.image.width() / area.width()
            y = (pos.y() - area.y()) * self.image.height() / area.height()
            lens = QRectF(self.width() - 138 if pos.x() < self.width() / 2 else 10, 10, 128, 128)
            box(p, lens, "#0a1520", 5, MINT)
            p.setRenderHint(QPainter.SmoothPixmapTransform, False)
            p.drawImage(lens.adjusted(2, 2, -2, -2), self.image, QRectF(x - 16, y - 16, 32, 32))
            a, b = lens.center().x(), lens.center().y()
            for d in (-1, 1):
                for color, width in (("#0a1520", 3), (MINT, 1)):
                    line(p, (a + 3 * d, b), (a + 25 * d, b), color, width)
                    line(p, (a, b + 3 * d), (a, b + 25 * d), color, width)
        p.end()


class RulerPicker(QDialog):
    def __init__(self, preview, distance, parent):
        super().__init__(parent)
        self.setWindowTitle("PenScope · 直尺两点标定")
        self.setStyleSheet("QDialog { background:#111a25; }")
        self.distance = distance
        stack = QVBoxLayout(self)
        stack.setContentsMargins(16, 14, 16, 14)
        stack.setSpacing(10)
        header = row()
        self.step = label("")
        self.step.setStyleSheet("font-size:17px;font-weight:600;color:#e5f4fa;")
        header.addWidget(self.step)
        header.addStretch()
        header.addWidget(label(f"已冻结画面   ·   刻度间距 {distance:g} mm"))
        stack.addLayout(header)
        self.canvas = RulerCanvas(preview)
        stack.addWidget(self.canvas, 1)
        bar = row()
        self.back = QPushButton("撤回")
        self.back.clicked.connect(self.canvas.undo)
        self.info = label("", "status")
        cancel = QPushButton("取消")
        cancel.clicked.connect(self.reject)
        self.ok = QPushButton("应用并保存")
        self.ok.setObjectName("primary")
        self.ok.clicked.connect(self.accept)
        for btn in (self.back, cancel, self.ok):
            btn.setAutoDefault(False)
        bar.addWidget(self.back)
        bar.addWidget(self.info, 1)
        bar.addWidget(cancel)
        bar.addWidget(self.ok)
        stack.addLayout(bar)
        self.canvas.changed.connect(self.refresh)
        self.refresh()
        screen = parent.screen().availableGeometry()
        self.resize(min(1090, screen.width() - 44), min(760, screen.height() - 78))

    def refresh(self):
        pts = self.canvas.points
        dist = float(np.linalg.norm(pts[1] - pts[0])) if len(pts) == 2 else 0
        self.step.setText(
            ("点选 A  ·  纸面原点", "点选 B  ·  确定 +X 方向", "确认 A → B  ·  沿直尺为 +X")[len(pts)]
        )
        self.info.setText(
            "两点选在直尺同一侧，尽量拉开距离"
            if len(pts) < 2
            else "两点太近，请重选 B"
            if dist < 30
            else f"{dist:.1f} px   ·   {self.distance / dist:.4f} mm/px    可单击调整 B"
        )
        self.back.setEnabled(bool(pts))
        self.ok.setEnabled(dist >= 30)


class SyncDialog(QDialog):
    """查看当前补偿、复测或手动调整。关闭面板不停止后台对时。"""

    def __init__(self, owner):
        super().__init__(owner)
        self.tip = owner.tip
        self.setWindowTitle("PenScope · 相机与 IMU 时间同步")
        self.setFixedWidth(505)
        self.current = None
        self.timer = QTimer(self)
        self.timer.setInterval(120)
        self.timer.timeout.connect(self.refresh)
        main = QVBoxLayout(self)
        main.setContentsMargins(20, 17, 20, 16)
        main.setSpacing(12)

        def title(value):
            item = label(value)
            item.setStyleSheet("font-size:16px;font-weight:600;color:#edf7ff;")
            return item

        header = row()
        header.addWidget(title("相机与 IMU 时间同步"))
        header.addStretch()
        self.value = label("", "status")
        self.value.setStyleSheet("font-size:20px;font-weight:600;color:#57e7c7;")
        header.addWidget(self.value)
        main.addLayout(header)
        self.summary = label("")
        main.addWidget(self.summary)
        box = QFrame()
        box.setObjectName("footer")
        card = QVBoxLayout(box)
        card.setContentsMargins(14, 12, 14, 12)
        card.setSpacing(8)
        line = row()
        line.addWidget(title("自由移动测时差"))
        line.addStretch()
        self.measure = QPushButton()
        self.measure.clicked.connect(self.toggle)
        line.addWidget(self.measure)
        card.addLayout(line)
        card.addWidget(label("笔尖靠近纸面，整支笔近竖直，保持白点在画面内。"))
        card.addWidget(label("左右平移几厘米，快慢交替，换向时偶尔停顿。无需固定笔尖。"))
        self.live = label("", "status")
        self.live.setMinimumHeight(24)
        card.addWidget(self.live)
        self.counts = label("")
        card.addWidget(self.counts)
        main.addWidget(box)
        controls = row()
        controls.addWidget(title("手动补偿"))
        controls.addStretch()
        self.ms = QDoubleSpinBox()
        self.ms.setDecimals(1)
        self.ms.setRange(*(round(1000 * v) for v in TIP_DELAY_RANGE))
        self.ms.setSingleStep(5)
        self.ms.setSuffix(" ms")
        self.ms.setStyleSheet(
            "QDoubleSpinBox{background:#192431;color:#eff7ff;border:1px solid #39536a;border-radius:6px;padding:5px 7px;font-size:14px;} QDoubleSpinBox:disabled{color:#8097a9;}"
        )
        self.ms.setMinimumWidth(115)
        self.ms.setAccessibleName("画面相对 IMU 的延迟，单位毫秒")
        controls.addWidget(self.ms)
        self.apply = QPushButton("应用并保存")
        self.apply.setObjectName("primary")
        self.apply.clicked.connect(self.set_offset)
        controls.addWidget(self.apply)
        main.addLayout(controls)
        main.addWidget(label("正数回查较早的姿态，负数等待后续姿态。填 0 按读帧时刻配对。"))
        main.addWidget(label("写字板与画面使用同一时刻的挤压值。右下曲线仍显示实时读数。"))
        bar = row()
        self.note = label("")
        self.note.setMinimumHeight(41)
        self.note.setWordWrap(True)
        bar.addWidget(self.note, 1)
        done = QPushButton("完成")
        done.clicked.connect(self.accept)
        bar.addWidget(done)
        main.addLayout(bar)
        for btn in (self.measure, self.apply, done):
            btn.setAutoDefault(False)
            btn.setCursor(Qt.PointingHandCursor)

    def showEvent(self, event):
        super().showEvent(event)
        self.current = None
        self.refresh()
        self.timer.start()

    def hideEvent(self, event):
        self.timer.stop()
        super().hideEvent(event)

    def toggle(self):
        sync = self.tip.sync
        sync.set_measuring(not sync.measuring)
        self.refresh()

    def set_offset(self):
        if self.tip.static and self.tip.sync is self.current and self.tip.flat is None:
            self.tip.set_delay(self.ms.value() * 0.001, "手动设置", time.perf_counter())
        self.refresh()

    def refresh(self):
        t = self.tip
        sync = t.sync
        now = time.perf_counter()
        ready = t.static and t.flat is None
        if sync is not self.current or self.original != sync.delay:
            self.current = sync
            self.original = sync.delay
            self.ms.setValue(sync.delay * 1000)
        for widget in (self.measure, self.apply, self.ms):
            widget.setEnabled(ready)
        self.measure.setText("停止测量" if sync.measuring else "重新测量")
        self.value.setText(f"{sync.delay * 1000:+.1f} ms" if sync.source else "未测量")
        self.summary.setText(
            (sync.source or "按读帧时刻配对，未补偿相机延迟")
            + f"   ·   已配对 {sync.paired} 帧   ·   跳过 {sync.skipped} 帧"
        )
        job = sync.motion
        if not ready:
            state = "先用 USB 实时完成直尺标定和平放对齐"
        elif not t.imu_good or now - t.timeline.arrival > 0.2:
            state = "等待有效 IMU 数据"
        elif now - t.last_hit > TIP_MAX_AGE:
            state = "等待白点重新入镜"
        elif sync.proposal is not None:
            state = f"测量通过 {sync.proposal[0] * 1000:+.0f} ms，提笔后自动应用"
        elif not sync.measuring:
            state = "逐帧配对中" if not sync.waiting else "等待对应时刻的 IMU 数据"
        elif job is not None:
            state = job.message
        else:
            state = "等待连续图像和 IMU 样本"
        self.live.setText(state)
        if job is not None and job.frames:
            duration = job.frames[-1][0] - job.frames[0][0]
            self.counts.setText(
                f"最近 {duration:.1f} 秒   ·   白点 {len(job.frames)} 帧   ·   IMU {len(job.imu)} 个样本"
            )
        else:
            self.counts.setText(
                "测量时可继续书写，关闭窗口后仍会在后台运行。"
                if sync.measuring
                else "更换镜头、分辨率或驱动缓冲设置后可重新测量。"
            )
        self.note.setText(sync.note or "两次结果一致后提笔自动应用。测量和书写均不保存图像。")


class RulerDialog(QDialog):
    """直尺校准主入口。冻结只影响点选窗口，后台预览和 USB 继续运行。"""

    def __init__(self, owner):
        super().__init__(owner)
        self.owner, self.tip = owner, owner.tip
        self.setWindowTitle("PenScope · 直尺定位与时间同步")
        self.setFixedWidth(528)
        main = QVBoxLayout(self)
        main.setContentsMargins(18, 15, 18, 15)
        main.setSpacing(10)

        def title(value):
            item = label(value)
            item.setStyleSheet("font-size:16px;font-weight:600;color:#eff7ff;")
            return item

        def button(name, func, style=""):
            btn = QPushButton(name)
            btn.setObjectName(style)
            btn.setCursor(Qt.PointingHandCursor)
            btn.setAutoDefault(False)
            btn.clicked.connect(func)
            return btn

        top = row()
        top.addWidget(title("直尺定位"))
        top.addStretch()
        self.timing = button("时间同步", self.open_timing)
        top.addWidget(self.timing)
        self.legacy = button("摆动校准", self.use_legacy, "view")
        top.addWidget(self.legacy)
        main.addLayout(top)
        fields = row(gap=12)
        self.length, self.camera_height, self.distance = (QDoubleSpinBox() for _ in range(3))
        for field, caption, hint in (
            (self.length, "毛笔长度", "白点中心到直笔尖"),
            (self.camera_height, "相机高度", "镜头光心到纸面"),
            (self.distance, "刻度间距", "A 到 B 的实际距离"),
        ):
            col = QVBoxLayout()
            col.setSpacing(4)
            col.addWidget(label(caption + "  /  mm", "metrics"))
            field.setRange(0, 10000)
            field.setDecimals(1)
            field.setButtonSymbols(QDoubleSpinBox.NoButtons)
            field.setAccessibleName(caption + "，单位毫米")
            field.setStyleSheet("font-size:16px;font-weight:600;")
            field.setToolTip(hint)
            col.addWidget(field)
            col.addWidget(label(hint))
            fields.addLayout(col, 1)
        main.addLayout(fields)

        def block(name, control, guide):
            frame = QFrame()
            frame.setObjectName("footer")
            layout = QVBoxLayout(frame)
            layout.setContentsMargins(14, 10, 14, 11)
            layout.setSpacing(5)
            header = row()
            header.addWidget(title(name))
            header.addStretch()
            header.addWidget(control)
            layout.addLayout(header)
            layout.addWidget(label(guide))
            live = label("", "status")
            live.setMinimumHeight(21)
            layout.addWidget(live)
            main.addWidget(frame)
            return live

        self.pick = button("冻结画面取两点", self.select_ruler)
        self.scale = block(
            "01    直尺两点标定", self.pick, "相机垂直俯拍，直尺平放在纸上。A 为原点，A → B 为 +X。"
        )
        self.align = button("平放对齐  ·  2 秒", self.toggle_flat, "primary")
        self.direction = block(
            "02    毛笔平放对齐", self.align, "笔杆与直尺平行，笔尖朝 A，白点朝 B。白点可以在画面外。"
        )
        self.origin = QComboBox()
        self.origin.addItems(["直尺 A 点", f"首次落笔  ·  BXY > {TIP_CONTACT_UT:g}"])
        self.origin.setAccessibleName("左上角坐标原点")
        self.origin.currentIndexChanged.connect(self.choose_origin)
        self.live = block(
            "03    读数与原点",
            self.origin,
            "白点入镜，沿纸面变速平移几厘米即可自动测时差。无需固定笔尖。",
        )
        self.live.setToolTip(
            "显示当前原点下的坐标。波动为近半秒各点到均值的最大距离，不能代替实测误差。"
        )
        bar = row()
        self.note = label("")
        self.note.setWordWrap(True)
        self.note.setMinimumHeight(39)
        bar.addWidget(self.note, 1)
        self.save = button("保存尺寸", self.save_sizes)
        bar.addWidget(self.save)
        self.done_button = button("完成", self.accept)
        bar.addWidget(self.done_button)
        main.addLayout(bar)
        self.timer = QTimer(self)
        self.timer.setInterval(100)
        self.timer.timeout.connect(self.refresh)
        self.issue = ""
        self.last_ruler = None
        for field in (self.length, self.camera_height, self.distance):
            field.valueChanged.connect(self.refresh)

    def showEvent(self, event):
        super().showEvent(event)
        t = self.tip
        self.issue = ""
        self.length.setValue(t.prefs.tip_size[0])
        self.camera_height.setValue(t.prefs.tip_size[1])
        self.last_ruler = t.ruler
        self.distance.setValue(t.ruler.distance if t.ruler else 100)
        self.origin.setCurrentIndex(0 if t.show_paper else 1)
        self.timer.start()
        self.refresh()

    def hideEvent(self, event):
        self.timer.stop()
        self.tip.flat = None
        super().hideEvent(event)

    def open_timing(self):
        self.accept()
        self.owner.tip_panel.open_sync()

    def use_legacy(self):
        self.reject()
        self.owner.tip_panel.settings()

    def choose_origin(self, index):
        self.tip.show_paper = index == 0
        self.owner.tip_panel.refresh()
        self.refresh()

    def dims(self):
        return self.length.value(), self.camera_height.value()

    def save_sizes(self):
        t = self.tip
        length, height = self.dims()
        if t.flat is not None or not 0 < length < height:
            return
        old_height = t.prefs.tip_size[1]
        t.prefs.tip_size = (length, height)
        t.prefs.save()
        if not t.demo:
            aligned = t.static and height == old_height
            t.invalidate()
            t.load_profile()
            if height != old_height:
                t.load_ruler()
            elif aligned:
                t.calibration = t.ruler
                t.set_origin(time.perf_counter())
                t.store_ruler()
        self.issue = ""
        self.refresh()

    def select_ruler(self):
        t = self.tip
        preview = self.owner.vision.preview
        cam = t.camera
        if not self.fresh_camera() or t.flat is not None:
            self.refresh()
            return
        picker = RulerPicker(preview, self.distance.value(), self)
        try:
            if picker.exec() != QDialog.Accepted:
                return
            if cam is not t.camera or not self.fresh_camera():
                self.issue = "相机会话已改变，请重新冻结画面"
                return
            try:
                model = RulerMap(
                    cam[1], *picker.canvas.points, self.distance.value(), self.camera_height.value()
                )
            except ValueError as exc:
                self.issue = str(exc)
                return
            if t.install_ruler(model, self.length.value()):
                self.issue = ""
                self.origin.setCurrentIndex(0)
        finally:
            picker.deleteLater()
            self.refresh()

    def fresh_camera(self):
        frame = self.owner.vision.preview.frame
        return bool(
            self.tip.camera
            and frame
            and frame.source == "camera"
            and self.owner.mode == "usb"
            and time.perf_counter() - frame.received < 0.55
        )

    def toggle_flat(self):
        t = self.tip
        self.issue = ""
        if t.flat is not None:
            t.flat = None
        elif self.align.isEnabled():
            t.start_flat(time.perf_counter())
        self.refresh()

    def refresh(self):
        t, w = self.tip, self.owner
        r = t.ruler
        if r is not self.last_ruler:
            self.last_ruler = r
            if r is not None:
                self.distance.setValue(r.distance)
        length, height = self.dims()
        dirty = t.prefs.tip_size != (length, height)
        valid = 0 < length < height and self.distance.value() > 0
        new_span = r is not None and r.distance != self.distance.value()
        flat = t.flat is not None
        cam = self.fresh_camera()
        reason = t.align_ready(time.perf_counter())
        if w.mode != "usb" or not w.serial:
            reason = "请选择 USB 实时并连接毛笔"
        elif w.imu_calibrator is not None:
            reason = "请等待 IMU 静置校准结束"
        elif dirty:
            reason = "请先保存尺寸"
        elif new_span:
            reason = "间距已改，请重新取两点"
        for obj in (self.length, self.camera_height, self.distance, self.legacy, self.done_button):
            obj.setEnabled(not flat)
        self.save.setVisible(dirty)
        self.save.setEnabled(valid and not flat)
        self.pick.setEnabled(valid and cam and not flat)
        self.pick.setText("重新取两点" if r else "冻结画面取两点")
        if not valid:
            scale = "请检查尺寸，间距须大于零，相机高度须大于笔长"
        elif not cam:
            scale = "请切换至 USB 实时并打开相机"
        elif new_span or (r and height != r.height):
            scale = "间距或高度已改，请重新取两点"
        elif r:
            scale = f"{r.distance:g} mm    /    {r.scale:.4f} mm/px    ·    {r.size[0]} × {r.size[1]}"
        else:
            scale = "例如依次点选 0 mm 和 100 mm 两个刻度"
        self.scale.setText(scale)
        self.align.setEnabled(flat or (valid and not reason))
        self.align.setText("取消采集" if flat else "重新平放对齐" if t.static else "平放对齐  ·  2 秒")
        self.direction.setText(
            reason
            or (
                t.flat.hint
                if flat
                else "已对齐   ·   高度透视补偿已启用"
                if t.static
                else "放稳后点击对齐，自动检查水平和静止状态"
            )
        )
        self.origin.setEnabled(t.static and not flat)
        self.timing.setEnabled(t.static and not flat and not dirty and not new_span)
        self.timing.setText(t.sync.label() if t.static else "时间同步")
        xy = t.xy if t.static and not flat else None
        if xy is not None:
            live = f"X   {xy[0]:+.1f} mm      Y   {xy[1]:+.1f} mm       {t.status}"
        else:
            live = t.status if t.static and not flat else "完成对齐后按画面时刻匹配姿态与挤压"
        self.live.setText(live)
        self.note.setText(
            self.issue
            or getattr(t.prefs, "warning", "")
            or t.ruler_note
            or "取点和对齐完成后自动保存，不保存画面。"
        )
        self.note.setToolTip(
            "IMU 重连或重置后只需再平放对齐。移动镜头、变焦或改变高度后，请重新取两点。"
        )


class TipPanel(QWidget):
    """左上角的纸面轨迹。缩放始终保持相同的 X、Y 毫米比例。"""

    def __init__(self, owner):
        super().__init__()
        self.setMinimumHeight(190)
        self.sheet_key = self.plotted = None
        self.paper_span = 1.0
        self.owner = owner
        self.tip = owner.tip
        self.large = False
        self.dialog = TipDialog(owner)
        self.static_dialog = RulerDialog(owner)
        self.sync_dialog = SyncDialog(owner)
        self.timing = QPushButton("时间同步", self)
        self.timing.hide()
        self.timing.clicked.connect(self.open_sync)
        self.timing.setToolTip("查看相机与 IMU 对时状态、复测或手动调整延迟")
        self.setCursor(Qt.ArrowCursor)
        self.setAccessibleName("笔尖轨迹写字板与毫米坐标")
        self.setToolTip(
            "直尺模式沿 A→B 为 +X，俯视时 +Y 在其左侧。轻触纸面停稳再读数。\n"
            "波动仅反映约半秒内的稳定性。双击可放大或收起。模拟与摆动模式跟随预览方向。"
        )
        self.expand = tool("full", "放大或收起笔尖轨迹", self.toggle_size, size=15)
        self.expand.setParent(self)
        self.expand.setFixedSize(26, 26)
        self.expand.setStyleSheet("min-height:0;padding:0;")
        self.setup = QPushButton("定位校准", self)
        self.zero = QPushButton("重设原点", self)
        self.clear = QPushButton("清空", self)
        self.setup.setToolTip("直尺两点标定、平放对齐、笔尖坐标原点及原摆动校准")
        self.setup.setObjectName("switch")
        self.zero.setToolTip(f"清空轨迹，等下次落笔（BXY > {TIP_CONTACT_UT:g} µT）自动定零")
        self.clear.setToolTip("只清除轨迹，保留当前原点")
        self.setup.clicked.connect(self.open_static)
        self.zero.clicked.connect(self.recenter)
        self.clear.clicked.connect(self.erase)
        for control in (self.setup, self.zero, self.clear, self.timing):
            control.setCursor(Qt.PointingHandCursor)
            control.setStyleSheet(
                "QPushButton{min-height:0;padding:0;font-size:12px;border-radius:5px;}"
                "QPushButton#switch{color:#73edd3;background:#173b3b;border:1px solid #285852;}"
                "QPushButton#switch:hover{background:#26524f;}"
            )
        self.relayout()

    def open_sync(self):
        dlg = self.sync_dialog
        if not dlg.isVisible():
            dlg.adjustSize()
            screen = self.screen().availableGeometry()
            pos = self.mapToGlobal(self.rect().center()) - dlg.rect().center()
            pos.setX(max(screen.left(), min(pos.x(), screen.right() - dlg.width() - 8)))
            pos.setY(max(screen.top() + 32, min(pos.y(), screen.bottom() - dlg.height() - 8)))
            dlg.move(pos)
        dlg.show()
        dlg.raise_()
        dlg.activateWindow()

    def open_static(self):
        if self.tip.sweep is not None or self.dialog.isVisible():
            self.settings()
            return
        dlg = self.static_dialog
        if not dlg.isVisible():
            dlg.adjustSize()
            scene = self.owner.scene
            pos = scene.mapToGlobal(scene.rect().center()) - dlg.rect().center()
            screen = scene.screen().availableGeometry()
            pos.setX(max(screen.left(), min(pos.x(), screen.right() - dlg.width() - 6)))
            pos.setY(max(screen.top() + 32, min(pos.y(), screen.bottom() - dlg.height() - 8)))
            dlg.move(pos)
        dlg.show()
        dlg.raise_()
        dlg.activateWindow()

    def settings(self):
        if not self.dialog.isVisible():
            # 在三维区上方打开，摆动时仍可观察右侧相机和白点。
            self.dialog.adjustSize()
            scene = self.owner.scene
            pos = scene.mapToGlobal(scene.rect().center()) - self.dialog.rect().center()
            rect = scene.screen().availableGeometry()
            pos.setX(max(rect.left(), min(pos.x(), rect.right() - self.dialog.width() - 6)))
            pos.setY(max(rect.top() + 32, min(pos.y(), rect.bottom() - self.dialog.size().height() - 8)))
            self.dialog.move(pos)
        self.dialog.show()
        self.dialog.raise_()
        self.dialog.activateWindow()

    def recenter(self):
        if self.tip.paper_mode:
            self.open_static()
            return
        stamp = self.owner.last.t if self.tip.demo else time.perf_counter()
        self.tip.rearm(stamp)
        self.refresh()

    def erase(self):
        if self.tip.static:
            self.tip.sync.ink_after = time.perf_counter()
            self.tip.pending.clear()
            self.tip.sync.last_observation = max(self.tip.sync.last_observation, self.tip.sync.ink_after)
        self.tip.clear_ink()
        self.refresh()

    def mouseDoubleClickEvent(self, event):
        if event.button() == Qt.LeftButton:
            self.toggle_size()

    def toggle_size(self):
        self.large = not self.large
        self.owner.scene.setVisible(not self.large)
        self.expand.setIcon(icon("exit" if self.large else "full"))
        self.update()

    def resizeEvent(self, event):
        super().resizeEvent(event)
        self.relayout()

    def relayout(self):
        right = self.width() - 13
        self.expand.move(right - 26, 10)
        right -= 34
        narrow = self.width() < 601
        for btn, length in (
            (self.clear, 44 if narrow else 62),
            (self.zero, 58 if narrow else 73),
            (self.setup, 60 if narrow else 77),
            (self.timing, 94 if narrow else 114),
        ):
            btn.setGeometry(right - length, 9, length, 28)
            right -= length + 7

    def refresh(self):
        t = self.tip
        self.timing.setVisible(t.static)
        self.timing.setEnabled(t.flat is None)
        if t.static:
            self.timing.setText("正在复测" if t.sync.measuring and t.sync.source else t.sync.label())
        caption = (
            "继续校准"
            if t.sweep is not None and not t.busy
            else "直尺定位"
            if t.static
            else "平放对齐"
            if t.ruler and t.calibration is None and t.sweep is None
            else "已校准"
            if t.calibration is not None
            else "定位校准"
        )
        if self.setup.text() != caption:
            self.setup.setText(caption)
        self.zero.setText("选原点" if t.paper_mode else "重设原点")
        self.zero.setToolTip(
            "在直尺 A 点与首次落笔之间切换"
            if t.paper_mode
            else f"清空轨迹，定零条件为 BXY > {TIP_CONTACT_UT:g} µT"
        )
        self.zero.setEnabled(t.paper_mode or self.tip.origin is not None)
        self.clear.setEnabled(bool(self.tip.trail))
        self.update()

    def paintEvent(self, event):
        p = QPainter(self)
        p.setRenderHint(QPainter.Antialiasing)
        w, h = self.width(), self.height()
        t = self.tip
        box(p, QRectF(0.5, 0.5, w - 1, h - 1), PANEL, 14, STROKE)
        # 毛笔图标与写字板标题
        stroke(p, [(21, 28), (32, 14), (36, 17), (24, 30), (18, 32), (21, 26)], MINT, 1.7)
        line(p, (26, 23), (29, 25), MINT, 1.5)
        text(p, 47, 0, 83, 46, "笔尖轨迹", 16, FG, True)
        valid = t.cursor_xy is not None
        writing = valid and t.stroke_id is not None  # 以当前画面配对的压力为准
        badge = (
            "待提笔"
            if t.held_stroke is not None
            else "落墨"
            if writing
            else "悬空"
            if valid and self.owner.response.contact is not None
            else "仅定位"
            if valid
            else "待定位"
        )
        col = MINT if writing else DIM
        box(p, QRectF(125, 12, 69, 23), "#193b36" if writing else "#253441", 11)
        dot(p, 137, 23.5, col, 2.7)
        text(p, 146, 10, 48, 26, badge, 12, col, True)
        rect = QRectF(13, 46, w - 26, h - 88)
        self.draw_sheet(p, rect, writing)
        xy = t.xy
        y = h - 40
        for i in range(2):
            x = 16 + i * (117 if w >= 630 else 101)
            text(p, x, y, 17, 38, "XY"[i], 14, AXES[i], True, LEFT, True)
            value = "—" if xy is None else f"{xy[i]:+.1f}"
            text(p, x + 17, y - 1, 82, 38, value, 18 if w >= 630 else 16, FG, True, LEFT, True)
        start = 242 if w >= 630 else 213
        origin = "尺端 A" if t.paper_mode else "相对"
        text(p, start, y, 79, 38, f"{origin} · mm", 11, DIM)
        if t.held_stroke is not None:
            status = "请先提笔，再开始书写"
        elif not valid:
            status = t.status
        elif self.owner.response.contact is None:
            status = "笔头归零后可书写"
        elif t.xy is None:
            status = t.wait_message()
        else:
            status = (
                "提笔后应用新时差"
                if t.static and t.sync.proposal is not None
                else "变速平移，自动测时差"
                if t.static and t.sync.measuring and not t.sync.source
                else f"落墨门槛 ≥ {self.owner.prefs.ink_threshold:g} µT"
            )
        text(p, start + 77, y, w - start - 93, 38, status, 12, MINT if writing else DIM, False, RIGHT)
        p.end()

    def draw_sheet(self, p, rect, writing):
        """纸与光标分层。只有实际墨迹进入缓存，提笔、改原点不会把光标留在纸上。"""
        t = self.tip
        tip = t.cursor_xy
        if t.static:
            # 直尺中点定位纸张，定零只改变读数。预览镜像不影响标定的纸面方向。
            anchor = np.array([t.ruler.distance * 0.5, 0.0])
        else:
            anchor = np.zeros(2)
        axes = t.axes
        w, h = rect.width(), rect.height()
        half = np.array([w, h]) / 2
        if self.plotted is not t.trail:
            self.paper_span = 1.0
        # 从约 250 mm 宽的纸面开始，点超出纸张时整档扩展，不随每一帧重新居中。
        base = min((w - 32) / 250, (h - 24) / 112)
        if tip is not None:
            ratio = float(np.max(np.abs((tip - anchor) @ axes) * base / (half - 10)))
            if ratio > self.paper_span:
                self.paper_span = 2 ** (math.ceil(math.log2(ratio) * 2) / 2)
        zoom = base / self.paper_span
        dpr = self.devicePixelRatioF()
        key = (w, h, dpr, zoom, tuple(anchor), tuple(axes.flat))
        if self.plotted is not t.trail or self.sheet_key != key or self.rendered > len(t.trail):
            self.plotted = t.trail
            self.sheet_key = key
            self.rendered = 0
            self.last_mark = None
            self.sheet = QImage(round(w * dpr), round(h * dpr), QImage.Format_RGB32)
            self.sheet.setDevicePixelRatio(dpr)
            self.sheet.fill(QColor("#f6f2e7"))
            paper = QPainter(self.sheet)
            paper.setRenderHint(QPainter.Antialiasing)
            self.grid(paper, w, h, zoom)
            paper.end()
        if self.rendered < len(t.trail):
            # 每次只追加新墨点。以真实挤压值控制线宽，圆头连接，断笔后从独立墨点开始。
            painter = QPainter(self.sheet)
            painter.setRenderHint(QPainter.Antialiasing)
            ink = "#1b2027"
            for item in t.trail[self.rendered :]:
                if item is None:
                    self.last_mark = None
                    continue
                x, y, pressure = item
                q = half + ((np.array([x, y]) - anchor) @ axes) * [zoom, -zoom]
                width = max(2.0, (1.05 + 5.7 * pressure**0.7) * zoom)
                if self.last_mark is not None:
                    start, old_width = self.last_mark
                    line(painter, start, q, ink, (width + old_width) * 0.5)
                dot(painter, *q, ink, width * 0.5)
                self.last_mark = q, width
            painter.end()
            self.rendered = len(t.trail)
        p.save()
        clip = QPainterPath()
        clip.addRoundedRect(rect, 8, 8)
        p.setClipPath(clip)
        p.drawImage(rect.topLeft(), self.sheet)
        if tip is not None:
            x, y = (half + ((tip - anchor) @ axes) * [zoom, -zoom]) + [rect.x(), rect.y()]
            dot(p, x, y, "#ffffff", 5.5 if not writing else 3.8)
            dot(p, x, y, "#008679" if not writing else "#156963", 4.1 if not writing else 2.7)
        p.restore()

    @staticmethod
    def grid(p, w, h, zoom):
        # 浅色田字格。按纸面的毫米比例选择格距，留出完整的笔画对比度。
        step = next((v for v in (20, 25, 40, 50, 80, 100, 200, 500, 1000) if zoom * v >= 66), 1000)
        pitch = max(44, zoom * step)
        for dim, vertical in ((w, True), (h, False)):
            limit = math.ceil(dim / (2 * pitch)) + 1
            for i in range(-limit, limit + 1):
                mid = dim * 0.5 + i * pitch
                for pos, main in ((mid, False), (mid + pitch * 0.5, True)):
                    a, b = ((pos, 0), (pos, h)) if vertical else ((0, pos), (w, pos))
                    line(
                        p,
                        a,
                        b,
                        "#60bf7f6c" if main else "#43ca9180",
                        0.9,
                        Qt.SolidLine if main else Qt.DashLine,
                    )
        # 短标尺对应一个完整方格，不遮挡书写区域中心。
        x, y = 14, h - 13
        line(p, (x, y), (x + pitch, y), "#aa836f", 1)
        for xx in (x, x + pitch):
            line(p, (xx, y - 4), (xx, y + 1), "#aa836f", 1)
        text(p, x + pitch + 6, y - 10, 70, 18, f"{step:g} mm", 10, "#976e5b", True, LEFT, True)


# %% 16  主窗口、交互和数据源切换


class StudioWindow(MonitorWindow):
    """Use the original receiver, calibration and capture lifecycle for all sources."""

    def __init__(self, port=None, replay=None, log_dir=None, profile_dir=None, demo=True):
        self.mode = "start"
        config_folder = Path(profile_dir) if profile_dir is not None else SCRIPT_DIR / "configs"
        self.prefs = DevicePreferences(config_folder / "PenScope-设备设置.json")
        self.gyro_note = ""
        self.batch_stamp = None
        self.tip = TipLocator(self.prefs)
        self.usb_scan = DeviceScan(lambda: list_ports.comports())
        self.port_rows = None
        self.port_chosen = False
        super().__init__(log_dir=log_dir, profile_dir=profile_dir)
        self.timer.stop()
        self.repaint_timer.stop()
        self.menuBar().hide()
        self._old = self.takeCentralWidget()
        self._old.setParent(self)
        self._old.hide()
        self.setWindowTitle(WINDOW_TITLE)
        self.setStyleSheet(STYLE)
        self.setMinimumSize(940, 600)
        area = QApplication.primaryScreen().availableGeometry()
        self.resize(min(WINDOW_SIZE[0], area.width() - 36), min(WINDOW_SIZE[1], area.height() - 60))
        self.paused = False
        self._clock = time.monotonic()
        self._last_paint = 0.0
        self._previous = -1
        self._speed = 1.0
        self._index = 0
        self._main_page()
        self._calibration_panel()
        configure_monitor(self)
        self._keys = [
            QShortcut(QKeySequence("F11"), self, activated=self.toggle_fullscreen),
            QShortcut(QKeySequence("Esc"), self, activated=self.leave_fullscreen),
            QShortcut(QKeySequence("Space"), self, activated=self.toggle_pause),
        ]
        if replay:
            if not self.open_recording(replay):
                self.start_demo()
        elif port or not demo:
            self.enter_usb()
            if port:
                self.port_box.setCurrentText(port)
                self.toggle_connection()
        else:
            self.start_demo()
        self.timer.start(5)
        self.repaint_timer.start(16)

    def refresh_ports(self):
        # 只枚举设备。扫描不接触串口，不发送固件命令。
        if self.mode == "usb" and not self.serial:
            self.usb_scan.start(2.5)

    def _manual_port(self, *_):
        self.port_chosen = True

    def _check_ports(self):
        if self.mode != "usb" or self.serial or self.port_box.view().isVisible():
            return
        devices = self.usb_scan.take()
        if devices is not None:
            rows = port_choices(devices, self.prefs.usb_key)
            if self.usb_scan.error:
                self.footer.setText("串口扫描失败，可手动填写 COM 编号")
            elif self.port_rows != rows:
                self.port_rows = rows
                box = self.port_box
                current = self.selected_port()
                typed = bool(current and box.findData(current) < 0)
                if typed:
                    self.port_chosen = True
                keep = self.port_chosen and current
                box.blockSignals(True)
                box.clear()
                for rank, port, name, description in rows:
                    box.addItem(f"{port}  ·  {name}", port)
                    box.setItemData(box.count() - 1, f"{port}  ·  {description}", Qt.ToolTipRole)
                idx = box.findData(current)
                if keep and idx >= 0:
                    box.setCurrentIndex(idx)
                elif keep and typed:
                    box.setCurrentIndex(-1)
                    box.setEditText(current)
                elif keep:
                    self.port_chosen = False
                    box.setCurrentIndex(-1)
                    box.lineEdit().setPlaceholderText("重新选择笔杆串口")
                elif len(rows) > 1 and rows[0][0] == rows[1][0]:
                    box.setCurrentIndex(-1)
                    box.lineEdit().setPlaceholderText("选择笔杆串口")
                elif rows:
                    box.setCurrentIndex(0)
                else:
                    box.lineEdit().setPlaceholderText("等待 USB 设备")
                box.blockSignals(False)
                if not rows:
                    note = "未发现串口，插入笔杆后自动刷新"
                elif keep and idx < 0:
                    note = "所选串口未列出，请核对端口或重新选择"
                elif box.currentIndex() < 0 and not typed:
                    note = "检测到多个串口，请选择笔杆"
                else:
                    note = "确认笔杆串口后点击连接"
                self.footer.setText(note)
                box.setToolTip("\n".join(f"{port}  ·  {desc}" for _, port, _, desc in rows) or note)
        if time.monotonic() >= self.usb_scan.next_due:
            self.refresh_ports()

    def _consume_serial_buffer(self, now):
        # Windows 上给同一批 USB 包标记一次高分辨率到达时刻，与相机共用性能计数器。
        # 保留原始 now 供磁场归零、采集超时和旧监测界面使用。
        self.batch_stamp = time.perf_counter()
        try:
            super()._consume_serial_buffer(now)
        finally:
            self.batch_stamp = None

    def gyro_storage(self):
        if self.mode != "usb" or not self.serial or not self.device_key:
            return None
        token = usb_token(self.device_key)
        return self.prefs.path.parent / f"imu-{token}.json", token

    def restore_gyro(self):
        self.gyro_note = ""
        self.imu_status.setToolTip("")
        storage = self.gyro_storage()
        if storage:
            try:
                bias = load_gyro_bias(*storage)
            except FileNotFoundError:
                pass
            except (OSError, ValueError):
                self.gyro_note = "IMU 记录不可用，请静置归零"
            else:
                # 只在原始传感器坐标系中减去偏置，首次有效加速度仍负责初始化重力方向。
                self.attitude.bias = bias
                self.imu_calibrated = True
                self.gyro_note = "IMU 已复用本笔零偏"
        if self.serial and self.mode == "usb":
            self.imu_status.setText(self.gyro_note or "首次静置做「笔头归零」会同时校准 IMU")

    def remember_gyro(self, collector, manual):
        """首次笔头归零顺带检查静止；以后只在主动重校成功时覆盖。"""
        if self.mode != "usb" or not self.serial or (not manual and self.imu_calibrated):
            return
        bias = steady_gyro_bias(collector.samples)
        # 自动采集从严，排除在持续缓慢转动时误记零偏。
        if bias is None or (not manual and np.linalg.norm(bias) > 3.0):
            if manual:
                self.gyro_note = "IMU 仅本次生效，未覆盖存档"
            else:
                self.gyro_note = "IMU 未确认静止，可放稳后再归零"
            self.imu_status.setText(self.gyro_note)
            return
        # 笔头归零时只更新积分使用的偏置，不重置姿态或改变当前纸面坐标系。
        self.attitude.bias = bias.copy()
        self.imu_calibrated = True
        if not manual:
            self.log_event("imu_bias_from_zero", gyro=bias.tolist(), count=len(collector.samples))
        storage = self.gyro_storage()
        if storage is None:
            self.gyro_note = "IMU 已校准 · 无设备序列号，仅本次生效"
        else:
            try:
                save_gyro_bias(*storage, bias)
            except OSError:
                self.gyro_note = "IMU 已校准 · 保存失败，仅本次生效"
            else:
                self.gyro_note = "IMU 零偏已保存，下次自动复用"
        self.imu_status.setText(self.gyro_note)
        self.imu_status.setToolTip(
            "按笔杆复用三轴陀螺仪零偏。静止仍漂移、换 IMU 或温度变化较大时可重新校准。"
        )

    def _reset_session(self):
        super()._reset_session()
        self.tip.reset()
        self.restore_gyro()

    def start_imu_calibration(self):
        super().start_imu_calibration()
        if self.imu_calibrator:
            self.tip.reset()

    def disconnect(self):
        # Re-declare the name so PySide's QObject.disconnect overload does not shadow it.
        MonitorWindow.disconnect(self)
        if hasattr(self, "zero_button"):
            self.zero_button.setEnabled(False)
            self.zero_button.setText("笔头归零")
            self.zero_collecting = False
            self.zero_note_until = 0.0

    def _main_page(self):
        base = QWidget()
        base.setObjectName("workspace")
        self.setCentralWidget(base)
        shell = QVBoxLayout(base)
        shell.setSpacing(0)
        shell.setContentsMargins(0, 0, 0, 0)
        self.bar = QFrame()
        self.bar.setObjectName("top")
        nav = row(self.bar, (18, 0, 18, 0), 10)
        mark = Mark()
        nav.addWidget(mark)
        self.setWindowIcon(QIcon(mark.grab()))
        nav.addWidget(label("PenScope", "brand"))
        self.tag = label("    /    视觉与触觉毛笔监测")
        nav.addWidget(self.tag)
        nav.addStretch(1)
        tabs = QFrame()
        tabs.setObjectName("group")
        group = row(tabs, (4, 4, 4, 4), 2)
        tabs.setFixedHeight(42)
        self.sources = QButtonGroup(self)
        self.tab_icons = ["wave", "usb", "folder"]
        for index, name in enumerate(["模拟演示", "USB 实时", "文件回放"]):
            tab = QPushButton("  " + name)
            tab.setObjectName("switch")
            tab.setCheckable(True)
            tab.setCursor(Qt.PointingHandCursor)
            tab.setIconSize(QSize(17, 17))
            self.sources.addButton(tab, index)
            group.addWidget(tab)
        self.sources.idClicked.connect(self.select_source)
        nav.addWidget(tabs)
        nav.addStretch(1)
        self.status = label("", "status")
        nav.addWidget(self.status)
        self.rate = label("100 Hz", "metrics")
        self.rate.setMinimumWidth(52)
        nav.addWidget(self.rate)
        self.full = tool("full", "全屏   F11", self.toggle_fullscreen)
        nav.addWidget(self.full)
        shell.addWidget(self.bar)
        self.space = QVBoxLayout()
        shell.addLayout(self.space, 1)
        self.body = row()
        self.space.addLayout(self.body, 1)
        self.left = QVBoxLayout()
        self.signals = BxyPlane()
        self.scene = BrushScene()
        self.scene.home_requested.connect(lambda: self.set_camera(0))
        self.response = self.signals.response
        self.scene.setMinimumWidth(522)
        self.body.addLayout(self.left, VIEW_PERCENT)
        self.right_column = QVBoxLayout()
        self.dot_xy_px = None
        self.vision = VisionPanel(self)
        self.right_column.addWidget(self.vision, 54)
        self.right_column.addWidget(self.signals, 46)
        self.body.addLayout(self.right_column, 100 - VIEW_PERCENT)
        overlay = QVBoxLayout(self.scene)
        overlay.setContentsMargins(8, 12, 12, 0)
        cameras = row()
        cameras.addStretch()
        self.tip_panel = TipPanel(self)
        self.left.addWidget(self.tip_panel, 57)
        self.left.addWidget(self.scene, 43)
        self.pose_toggle = QPushButton("姿态参数")
        self.pose_toggle.setCheckable(True)
        self.pose_toggle.setCursor(Qt.PointingHandCursor)
        self.pose_toggle.setToolTip("切换笔杆倾角和 Roll、Pitch、Yaw 读数")
        self.pose_toggle.toggled.connect(self.show_pose_numbers)
        cameras.addWidget(self.pose_toggle)
        self.views = QButtonGroup(self)
        control = QFrame()
        control.setObjectName("group")
        layout = row(control, (3, 3, 3, 3), 1)
        for i, name in enumerate(("斜视", "正视", "俯视")):
            b = QPushButton(name)
            b.setObjectName("view")
            b.setCheckable(True)
            b.setChecked(i == 0)
            b.setCursor(Qt.PointingHandCursor)
            self.views.addButton(b, i)
            layout.addWidget(b)
        self.views.idClicked.connect(self.set_camera)
        cameras.addWidget(control)
        cameras.addWidget(tool("reset", "复位视角", lambda: self.set_camera(0)))
        overlay.addLayout(cameras)
        overlay.addStretch()
        self.tray = QFrame()
        self.tray.setObjectName("footer")
        outer = row(self.tray, (14, 0, 14, 0), 0)
        self.stack = QStackedWidget()
        outer.addWidget(self.stack)
        self.space.addWidget(self.tray)
        page = QWidget()
        self.stack.addWidget(page)
        line = row(page, (3, 0, 0, 0), 14)
        self.play = tool("pause", "播放 / 暂停   空格", self.toggle_pause, "play", 19)
        self.rewind = tool("reset", "从头播放", lambda: self.seek_to(0))
        line.addWidget(self.play)
        line.addWidget(self.rewind)
        self.motion = QComboBox()
        self.motion.addItems(MOTIONS)
        self.motion.setMinimumWidth(123)
        self.motion.setToolTip("选择用于演示的模拟动作")
        self.motion.activated.connect(lambda i: self.start_demo())
        line.addWidget(self.motion)
        self.file_title = label("")
        self.file_title.setMaximumWidth(190)
        line.addWidget(self.file_title)
        self.position = label("00:00", "metrics")
        self.position.setFixedWidth(46)
        line.addWidget(self.position)
        self.progress = Seek(Qt.Horizontal)
        self.progress.setAccessibleName("演示进度")
        self.progress.setMinimumWidth(90)
        self.progress.seek.connect(self.seek_to)
        line.addWidget(self.progress, 1)
        self.end_time = label("00:16", "metrics")
        line.addWidget(self.end_time)
        self.repeat = tool("repeat", "循环播放", self._loop_icon)
        self.repeat.setCheckable(True)
        self.repeat.setChecked(True)
        self._loop_icon()
        line.addWidget(self.repeat)
        self.speed = QComboBox()
        self.speed.addItems(["0.25×", "0.5×", "1.0×", "1.5×", "2.0×"])
        self.speed.setCurrentIndex(2)
        self.speed.setFixedWidth(90)
        self.speed.setToolTip("演示与回放速度")
        self.speed.currentIndexChanged.connect(self._set_speed)
        line.addWidget(self.speed)
        self.ink_controls = []
        line.addWidget(self.make_ink_control())
        self._usb_controls()
        self.record_button.setToolTip("录制传感器 CSV 和校准事件。相机仅预览，不写入录像。")
        self.carets = [Caret(field) for field in (self.motion, self.speed, self.rate_box, self.port_box)]
        self._adapt()

    def _adapt(self):
        small = self.width() < 1160 or self.height() < 760
        m = 12 if small else 19
        self.space.setContentsMargins(m, m - 2, m, m - 2)
        self.space.setSpacing(m - 3)
        self.body.setSpacing(m - 3)
        self.left.setSpacing(m - 3)
        self.right_column.setSpacing(m - 3)
        self.tag.setVisible(self.width() > 1120)
        self.bar.setFixedHeight(60 if small else 72)
        self.tray.setFixedHeight((90 if small else 108) if self.mode == "usb" else (57 if small else 68))

    def resizeEvent(self, e):
        super().resizeEvent(e)
        if hasattr(self, "tray"):
            self._adapt()

    def _usb_controls(self):
        page = QWidget()
        self.stack.addWidget(page)
        actions = QVBoxLayout(page)
        actions.setContentsMargins(0, 4, 0, 4)
        actions.setSpacing(3)
        bar = row(gap=8)
        actions.addLayout(bar)
        secondary = row(gap=8)
        actions.addLayout(secondary)
        self.quick_camera = QPushButton("打开相机")
        self.quick_camera.clicked.connect(self.vision.toggle)
        self.quick_camera.setMinimumWidth(88)
        self.quick_camera.setObjectName("primary")
        self.flat_button = QPushButton("平放对齐")
        self.flat_button.setMinimumWidth(112)
        self.flat_button.clicked.connect(self.quick_flat)
        self.port_box.setFixedWidth(168)
        self.port_box.setSizePolicy(QSizePolicy.Fixed, QSizePolicy.Fixed)
        self.port_box.setInsertPolicy(QComboBox.NoInsert)
        self.port_box.view().setMinimumWidth(244)
        self.port_box.activated.connect(self._manual_port)
        self.port_box.lineEdit().textEdited.connect(self._manual_port)
        self.refresh.setToolTip("重新扫描 USB 串口")
        self.port_box.lineEdit().setPlaceholderText("选择串口")
        self.rate_box.setMinimumWidth(96)
        self.connect_button.setObjectName("accent")
        self.zero_collecting = False
        self.zero_note_until = 0.0
        self.zero_button = QPushButton("笔头归零")
        self.zero_button.setFixedWidth(88)
        self.zero_button.setEnabled(False)
        self.zero_button.setCursor(Qt.PointingHandCursor)
        self.zero_button.setToolTip(
            "笔尖悬空放稳约 2 秒。首次归零会同时测量 IMU 零偏，之后自动复用已保存的零偏。"
        )
        self.zero_button.setStyleSheet("""
            QPushButton { color:#68e7cf; border:1px solid #319883; background:#143830; font-weight:600; padding:0 5px; }
            QPushButton:hover { background:#225348; }
            QPushButton:pressed { background:#0b2725; }
            QPushButton:disabled { background:#14212c; color:#728799; border-color:#304251; }
        """)
        self.zero_button.clicked.connect(self.start_calibration)
        self.settings = QPushButton("  校准设置")
        self.settings.setIcon(icon("sliders", MINT))
        self.settings.clicked.connect(self.show_calibration)
        self.live_message = label("")
        self.live_message.setMinimumWidth(48)
        self.live_message.setSizePolicy(QSizePolicy.Ignored, QSizePolicy.Preferred)
        bar.addWidget(label("书写准备"))
        for w in (
            self.quick_camera, self.port_box, self.refresh, self.connect_button,
            self.zero_button, self.flat_button,
        ):
            bar.addWidget(w)
        bar.addStretch(1)
        secondary.addWidget(self.make_ink_control())
        for w in (self.rate_box, self.settings, self.record_button):
            secondary.addWidget(w)
        secondary.addWidget(self.live_message, 1)
        self.update_camera_shortcut()
        self.update_flat_shortcut()
        self.open_settings = QPushButton("校准")
        self.open_settings.clicked.connect(self.show_calibration)
        self.stack.widget(0).layout().insertWidget(3, self.open_settings)

    def make_ink_control(self):
        container = QWidget()
        layout = row(container, gap=4)
        layout.addWidget(label("落墨门槛", "metrics"))
        spin = QDoubleSpinBox()
        spin.setDecimals(0)
        spin.setRange(1, 50000)
        spin.setValue(self.prefs.ink_threshold)
        spin.setSingleStep(10)
        spin.setSuffix(" µT")
        spin.setKeyboardTracking(False)
        spin.setFixedWidth(100)
        hint = (
            "有效磁场变化达到此值才落墨（综合横向和轴向变化，并经过接触检查）。"
            "例如 100 或 200 µT。相对挤压使用固定参考量程，BXY 显示缩放不会改变门槛。"
        )
        spin.setToolTip(hint)
        spin.setAccessibleName("落墨磁场门槛")
        spin.valueChanged.connect(self.set_ink_threshold)
        self.ink_controls.append(spin)
        layout.addWidget(spin)
        return container

    def set_ink_threshold(self, value):
        self.prefs.ink_threshold = value
        for spin in self.ink_controls:
            if spin.value() != value:
                spin.blockSignals(True)
                spin.setValue(value)
                spin.blockSignals(False)
        self.prefs.save()
        self.log_event("ink_threshold_changed", threshold_ut=value)
        self._redraw(True)

    def update_camera_shortcut(self):
        if hasattr(self, "quick_camera"):
            self.quick_camera.setEnabled(self.vision.action.isEnabled())
            self.quick_camera.setText(self.vision.action.text())
            self.quick_camera.setToolTip(self.vision.device.currentText())

    def update_flat_shortcut(self):
        t = self.tip
        busy = bool(self.calibrator or self.imu_calibrator or self.field_poses is not None or t.sweep)
        reason = t.align_ready(time.perf_counter())
        enabled = self.mode == "usb" and bool(self.serial) and not busy
        if t.flat is not None:
            self.flat_button.setText(f"平放 {t.flat.progress}% · 取消")
            self.flat_button.setToolTip(t.flat.hint)
            self.flat_button.setEnabled(True)
            return
        self.flat_button.setText("已对齐 · 重做" if t.static else "平放对齐")
        self.flat_button.setToolTip(
            "笔尖朝直尺 A，白点朝 B，水平静置约 2 秒。"
            if not reason else reason
        )
        self.flat_button.setEnabled(enabled and (not reason or (t.ruler is None and t.camera is not None)))

    def quick_flat(self):
        t = self.tip
        if t.flat is not None:
            t.flat = None
        elif t.ruler is None:
            self.tip_panel.open_static()
            return
        else:
            self.update_flat_shortcut()
            if not self.flat_button.isEnabled():
                return
            t.start_flat(time.perf_counter())
        self._redraw(True)

    def start_calibration(self):
        """主栏和校准面板共用归零流程。首次静置时兼测陀螺仪零偏，保留当前姿态和三姿态标定。"""
        super().start_calibration()
        if self.mode == "usb" and self.calibrator is not None:
            self.zero_collecting = True
            self.zero_note_until = 0.0
            self._redraw(True)

    def zero_feedback(self, now):
        active = self.calibrator
        fresh = self.last is not None and now - self.last_arrival < 0.4
        self.zero_button.setEnabled(self.serial is not None and self.tip.flat is None and self.can_zero(self.last, fresh))
        if active is not None:
            self.zero_button.setText(f"归零 {active.progress:.0%}")
            return "悬空静置约 2 秒" if self.imu_calibrated else "悬空静置约 2 秒，同步校准 IMU"
        self.zero_button.setText("笔头归零")
        if self.zero_collecting:
            self.zero_collecting = False
            self.zero_note_until = now + 4
        if now < self.zero_note_until:
            return self.calibration_label.text() + (" · " + self.gyro_note if self.gyro_note else "")
        if self.serial is not None and fresh and self.baseline is None:
            if not self.last.pen_ok:
                return "笔头数据无效，请检查连接"
            if self.imu_calibrator or self.field_poses is not None:
                return "正在校准，请稍候"
            return "悬空笔尖，点击「笔头归零」" + (
                " · IMU 已就绪" if self.imu_calibrated else " · 请保持静止"
            )
        return ""

    def _calibration_panel(self):
        self.panel = QDialog(self)
        self.panel.setWindowTitle("PenScope · 采集与校准")
        self.panel.setMinimumWidth(490)
        layout = QVBoxLayout(self.panel)
        layout.setSpacing(12)
        layout.setContentsMargins(22, 20, 22, 20)
        for w in (self.health, self.calibration_label, self.field_status, self.imu_status, self.footer):
            w.setMaximumWidth(470)
            w.setWordWrap(True)
        layout.addWidget(self.health)
        for control, description in [
            (self.cal_button, self.calibration_label),
            (self.field_button, self.field_status),
            (self.imu_button, self.imu_status),
            (self.heading_button, self.heading_label),
        ]:
            layout.addWidget(control)
            layout.addWidget(description)
            if control is self.field_button:
                layout.addWidget(self.field_cancel)
                self.field_cancel.hide()
        scale = row()
        scale.addWidget(label("显示满量程"))
        scale.addWidget(self.full_scale)
        scale.addWidget(self.auto_scale)
        layout.addLayout(scale)
        layout.addWidget(self.footer)
        done = QPushButton("完成")
        done.clicked.connect(self.panel.hide)
        layout.addWidget(done)

    def show_calibration(self):
        self.panel.show()
        self.panel.raise_()

    def show_pose_numbers(self, show):
        self.scene.show_angles = show
        self.pose_toggle.setText("笔杆倾角" if show else "姿态参数")
        self.scene.update()

    def set_camera(self, index):
        self.scene.reset_camera(index)
        self.views.button(index).setChecked(True)

    def leave_fullscreen(self):
        if self.isFullScreen():
            self.toggle_fullscreen()

    def toggle_fullscreen(self):
        if self.isFullScreen():
            self.showNormal()
            self.full.setIcon(icon("full"))
        else:
            self.showFullScreen()
            self.full.setIcon(icon("exit"))

    def _loop_icon(self):
        self.repeat.setIcon(
            icon(
                "repeat",
                MINT if self.repeat.isChecked() else DIM,
            )
        )

    def _set_speed(self, index):
        self._speed = PLAYBACK_RATES[index]

    def toggle_pause(self):
        if self.mode == "usb":
            return
        if self.paused and self.elapsed >= self.duration:
            self.seek_to(0)
        self.set_paused(not self.paused)

    def set_paused(self, state):
        self.paused = state
        self._clock = time.monotonic()
        self.play.setIcon(icon("play" if state else "pause", "#092921"))
        self.play.setToolTip("继续播放   空格" if state else "暂停   空格")
        self._previous = -1
        self._last_paint = 0.0

    def _tabs(self):
        current = ("demo", "usb", "replay").index(self.mode)
        for i, n in enumerate(self.tab_icons):
            b = self.sources.button(i)
            b.setChecked(i == current)
            b.setIcon(icon(n, MINT if i == current else DIM))

    def select_source(self, index):
        if index == 2:
            path, _ = QFileDialog.getOpenFileName(
                self, "选择 PenScope 快照", str(self.log_dir), "PenScope CSV (*.csv)"
            )
            if path:
                self.open_recording(Path(path))
        elif index == 0 and self.mode != "demo":
            self.start_demo()
        elif index == 1 and self.mode != "usb":
            self.enter_usb()
        self._tabs()

    def _change(self, mode):
        if self.mode == "usb" and self.serial and self.recording:
            if (
                QMessageBox.question(
                    self,
                    "结束当前采集",
                    "切换会保存并结束当前采集，是否继续？",
                    QMessageBox.Yes | QMessageBox.No,
                    QMessageBox.No,
                )
                != QMessageBox.Yes
            ):
                return False
        self.panel.hide()
        self.disconnect()
        self.replay_path = None
        self.replay_frames = []
        self.mode = mode
        self.vision.sensor_changed()
        self.signals.data.clear()
        self.stack.setCurrentIndex(int(mode == "usb"))
        self._adapt()
        self.motion.setVisible(mode == "demo")
        self.file_title.setVisible(mode == "replay")
        self.open_settings.setVisible(mode == "replay")
        self._tabs()
        self._clock = time.monotonic()
        self._previous = -1
        return True

    def enter_usb(self):
        if not self._change("usb"):
            return
        self.port_rows = None
        self.port_chosen = False
        self.port_box.clear()
        self.refresh_ports()
        self.footer.setText("正在扫描笔杆串口…")
        self.scene.waiting = "连接 USB 后显示毛笔姿态"
        self.paused = False
        self._redraw(True)

    def start_demo(self):
        if not self._change("demo"):
            return
        self.duration = float(PERIOD)
        self.progress.setRange(0, PERIOD * 100)
        self.end_time.setText(self._stamp(self.duration))
        self.seek_to(0)
        self.set_paused(False)

    def open_recording(self, path):
        try:
            frames = [
                s
                for line in Path(path).read_text(encoding="utf-8-sig").splitlines()
                if (s := parse_sample(line)) is not None
            ]
            if len(frames) < 2:
                raise ValueError("请选择含多帧 20 或 21 列快照的 PenScope CSV")
            times = np.array([s.t for s in frames])
            # Preserve sequence resets in the controller, but keep replay time monotonic.
            intervals = np.diff(times)
            ts = np.r_[0.0, np.cumsum(np.where(intervals > 0, intervals, 0.01))]
        except (ValueError, OSError) as exc:
            QMessageBox.warning(self, "无法回放", str(exc))
            return False
        if not self._change("replay"):
            return False
        self.replay_path = Path(path)
        self.replay_frames = frames
        self._timestamps = ts
        self.duration = float(ts[-1])
        self.progress.setRange(0, max(1, round(self.duration * 100)))
        self.end_time.setText(self._stamp(self.duration))
        self.file_title.setToolTip(str(path))
        self.file_title.setText(
            self.file_title.fontMetrics().elidedText(Path(path).name, Qt.ElideMiddle, 158)
        )
        self.seek_to(0)
        self.set_paused(False)
        return True

    def seek_to(self, value):
        """Seek on release, rebuilding a bounded six-second numerical pre-roll."""
        if self.mode == "usb":
            return
        self.elapsed = min(self.duration, value / 100)
        if value == self.progress.maximum():
            self.elapsed = self.duration
        if self.mode == "replay" and (self.calibrator or self.imu_calibrator):
            self.cancel_calibration("已移动播放位置，请重新校准")
        baseline = self.baseline if self.mode == "replay" else None
        bias = self.attitude.bias.copy()
        imu_cal = self.imu_calibrated if self.mode == "replay" else False
        self._reset_session()
        self.signals.data.clear()
        if self.mode == "demo":
            self.apply_field_profile(PROFILE)
            # A paused animation has no missing simulated samples. Use its own
            # clock so startup and GUI stalls cannot manufacture a spurious lift.
            self.vision.last_demo = None
            self._demo_epoch = time.monotonic() - self.elapsed
            self._offset = 0
            self._index = int(self.elapsed * 100) - 600
            self._motion = self.motion.currentIndex()
            first = sample(self._index, self._motion)
            yaw = orientation(self._index / 100, self._motion)[2]
            self.attitude.q = multiply(
                [math.cos(yaw / 2), 0, 0, math.sin(yaw / 2)],
                gravity_quaternion(SENSOR_TO_BOARD @ first.accel),
            )
            self.attitude.initialized = True
            self.heading_reference = 0.0
        else:
            self.baseline = baseline
            if baseline:
                self.calibration_label.setText("本次回放已归零")
            if imu_cal:
                self.attitude.bias = bias
                self.imu_calibrated = True
            self._index = int(np.searchsorted(self._timestamps, max(0.0, self.elapsed - 6.0)))
        self._advance()
        self._clock = time.monotonic()
        self._redraw(True)

    def _advance(self):
        now = time.monotonic()
        if self.mode == "demo":
            n = self._offset + int(self.elapsed * HZ + 1e-7)
            while self._index <= n:
                self.accept(
                    sample(self._index, self._motion),
                    self._demo_epoch + self._index / HZ,
                )
                self._index += 1
        else:
            while (
                self._index < len(self.replay_frames) and self._timestamps[self._index] <= self.elapsed
            ):
                self.accept(self.replay_frames[self._index], now)
                self._index += 1

    def accept(self, s, now, raw=""):
        pen, imu = self.calibrator, self.imu_calibrator
        old_bias = self.attitude.bias
        was_ready = self.attitude.initialized
        zeros = self.calibration_count
        super().accept(s, now, raw)
        if self.mode == "usb" and self.serial:
            if imu is not None and self.imu_calibrated and self.attitude.bias is not old_bias:
                self.tip.reset()
                self.remember_gyro(imu, True)
            elif pen is not None and self.calibration_count > zeros:
                self.remember_gyro(pen, False)
            elif not was_ready and self.attitude.initialized and self.gyro_note:
                self.imu_status.setText(self.gyro_note + " · 当前姿态已按重力初始化")
        # 仅记住能输出本机协议有效快照的串口。
        if self.mode == "usb" and self.serial and self.device_key and self.received == 1:
            token = usb_token(self.device_key)
            if self.prefs.usb_key != token:
                self.prefs.usb_key = token
                self.prefs.save()
        handle_sample(self, s)

    def tick(self):
        if self.mode == "usb":
            self._check_ports()
            super().tick()
            return
        now = time.monotonic()
        dt = now - self._clock
        self._clock = now
        if self.paused or self.progress.isSliderDown():
            return
        self.elapsed += min(dt, 0.15) * self._speed
        if self.elapsed >= self.duration:
            if self.repeat.isChecked() and self.mode == "demo":
                self.elapsed -= self.duration
                self._offset += PERIOD * HZ
            elif self.repeat.isChecked():
                self.seek_to(0)
                return
            else:
                self.elapsed = self.duration
                self.set_paused(True)
        self._advance()

    @staticmethod
    def _stamp(seconds):
        return f"{int(seconds) // 60:02}:{int(seconds) % 60:02}"

    def present_latest(self):
        self._redraw(False)

    def _redraw(self, force):
        now = time.monotonic()
        usb = self.mode == "usb"
        s = self.last
        fresh = s is not None and (not usb or now - self.last_arrival < 0.5)
        if self.mode == "replay" and s is not None and self._index:
            fresh = self.elapsed - self._timestamps[self._index - 1] < 0.5
        state = (
            self.received,
            fresh,
            self.full_scale.value(),
            self.calibrator is not None,
            self.field_poses is not None,
        )
        if self._previous == state and not force and not usb:
            return
        self.tip.update(time.perf_counter(), self.vision.preview)
        self.tip_panel.refresh()
        self.update_camera_shortcut()
        self.update_flat_shortcut()
        sc = self.scene
        sc.air_gap = hover_height(self.elapsed, self._motion) if self.mode == "demo" else 6.0
        sc.active = bool(fresh and s.imu_ok and self.attitude.initialized)
        sc.valid_nib = bool(
            sc.active and self.tip_direction is not None and (self.baseline.board is None or s.board_ok)
        )
        if sc.active:
            # 直尺 +X 沿 A→B，+Y 为俯视时的左侧。只旋转渲染坐标系，保留原姿态用于定位。
            forward = self.tip.ruler.forward if self.tip.static else None
            sc.set_brush(
                self.attitude.world_matrix,
                forward,
                self.local_bend if sc.valid_nib else np.zeros(2),
                self.tip_direction[0] if sc.valid_nib else np.zeros(2),
            )
            sc.full_scale = self.full_scale.value()
            sc.contact = (
                self.board_view.paper
                if sc.valid_nib and pen_down(self.board_view.paper.pressure)
                else self._empty_contact()
            )
        elif usb:
            sc.waiting = "等待有效 IMU 数据" if self.serial else "连接 USB 后显示毛笔姿态"
        else:
            sc.waiting = "等待有效 IMU 数据"
        sc.update()
        # 平面、罗盘和毛笔同步刷新，不受下面状态栏的刷新间隔限制。
        self.signals.set_field(self, fresh)
        self.response.delta = self.latest_delta if self.signals.xy is not None else None
        self.response.contact = self.board_view.paper.pressure if sc.valid_nib else None
        self.response.load_ut = self.board_view.paper.load_ut if sc.valid_nib else None
        self.response.ink = bool(sc.valid_nib and self.board_view.paper.ink_down(self.prefs.ink_threshold))
        self.response.ink_threshold = self.prefs.ink_threshold
        sc.compass = self.signals.angle
        self.signals.update()
        if not force and now - self._last_paint < 0.064:
            return
        self._previous = state
        self._last_paint = now
        if self.mode != "demo":
            self.board_view.active = sc.active
            self.board_view.matrix = self.attitude.world_matrix
            self.dial.active = sc.valid_nib
            self.dial.usb_heading = (
                (270.0 + self.heading_change) % 360
                if sc.active and self.heading_change is not None
                else None
            )
            self.dial.full_scale = self.full_scale.value()
            self.update_readouts(s, fresh)
        if not usb:
            self.status.setText(
                "Ⅱ  已暂停" if self.paused else ("●  模拟数据" if self.mode == "demo" else "●  文件回放")
            )
            if not self.progress.isSliderDown():
                self.progress.setValue(round(self.elapsed * 100))
            self.position.setText(self._stamp(self.elapsed))
        else:
            self.status.setText(
                "●  USB 实时" if fresh else ("○  等待数据" if self.serial else "○  未连接")
            )
            msg = self.record_status.text() or self.footer.text()
            if not self.serial and self.footer.text().startswith(("连接失败", "串口扫描失败")):
                msg = self.footer.text()
            if self.serial and not self.recording:
                msg = (
                    self.health.text()
                    if fresh
                    else (
                        "等待笔杆数据，请核对串口" if self.last is None else "数据中断，请检查 USB 连接"
                    )
                )
            self.connect_button.setText("断开传感器" if self.serial else "连接传感器")
            zero_note = self.zero_feedback(now)
            if self.tip.flat is not None:
                zero_note = self.tip.flat.hint
            if zero_note:
                msg = f"{zero_note} · {msg}" if self.recording else zero_note
            self.live_message.setToolTip(msg)
            self.live_message.setText(
                self.live_message.fontMetrics().elidedText(msg, Qt.ElideRight, self.live_message.width())
            )
        hz = (
            (len(self.arrivals) - 1) / (self.arrivals[-1] - self.arrivals[0])
            if fresh and len(self.arrivals) > 1 and self.arrivals[-1] > self.arrivals[0]
            else 0.0
        )
        self.rate.setText(f"{hz:.0f} Hz" if hz else "— Hz")
        self.rate.setToolTip("按设备快照时间计算，板载磁场与 IMU 各自独立采样")

    @staticmethod
    def _empty_contact():

        return PaperContact()

    def closeEvent(self, event):
        self.vision.shutdown()
        self.panel.close()
        super().closeEvent(event)


# %% 17  程序入口
def main():
    parser = argparse.ArgumentParser(description="PenScope 触觉毛笔监测")
    source = parser.add_mutually_exclusive_group()
    source.add_argument("--demo", action="store_true", help="启动模拟模式")
    source.add_argument("--usb", action="store_true", help="打开 USB 页，不自动连接")
    source.add_argument("--port", help="打开并连接指定串口，例如 COM5")
    source.add_argument("--replay", type=Path, help="打开 20 或 21 列的 USB 快照 CSV")
    parser.add_argument("--log-dir", type=Path, default=default_recording_dir(), help="手动录制目录")
    vision = parser.add_mutually_exclusive_group()
    vision.add_argument("--camera", type=int, help="开启指定编号的本地摄像头，例如 --camera 0")
    vision.add_argument("--video", type=Path, help="以本地录像测试白点跟踪，独立于传感器数据源")
    parser.add_argument("--classic", action="store_true", help="打开原版界面")
    args = parser.parse_args()
    if args.camera is not None and args.camera < 0:
        parser.error("相机编号必须为非负整数")
    if args.classic and (args.camera is not None or args.video):
        parser.error("视觉预览需要使用新版界面")
    if args.classic and (args.demo or args.usb):
        parser.error("--classic 不与 --demo 或 --usb 同时使用")
    if START_MODE not in ("demo", "usb"):
        parser.error('START_MODE 仅支持 "demo" 或 "usb"')
    explicit = bool(args.demo or args.usb or args.port or args.replay or args.classic)
    demo = args.demo or (not explicit and START_MODE == "demo")
    port = args.port or (DEFAULT_PORT if not explicit and not demo else None)
    app = QApplication(sys.argv[:1])
    app.setApplicationName("PenScope")
    if args.classic:
        window = MonitorWindow(port, args.replay, args.log_dir)
    else:
        window = StudioWindow(port, args.replay, args.log_dir, demo=demo)
    window.show()
    if not args.classic:
        if args.video:
            window.vision.start(args.video)
        elif args.camera is not None or AUTO_OPEN_CAMERA:
            window.vision.start(CAMERA_INDEX if args.camera is None else args.camera)
    if START_FULLSCREEN:
        if args.classic:
            window.showFullScreen()
        else:
            window.toggle_fullscreen()
    return app.exec()


if __name__ == "__main__":
    sys.exit(main())
