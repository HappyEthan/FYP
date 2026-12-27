"""Presentation and instrument view. Keep the classic USB/calibration controller."""

from pathlib import Path
import math
import time
import numpy as np
from PySide6.QtCore import Qt, QSize, Signal, QEvent
from PySide6.QtGui import QIcon, QKeySequence, QShortcut
from PySide6.QtWidgets import (
    QApplication,
    QButtonGroup,
    QComboBox,
    QDialog,
    QFileDialog,
    QFrame,
    QHBoxLayout,
    QLabel,
    QMessageBox,
    QPushButton,
    QSizePolicy,
    QSlider,
    QStackedWidget,
    QVBoxLayout,
    QWidget,
)

from .window import MonitorWindow
from .core import gravity_quaternion, multiply, parse_sample, SENSOR_TO_BOARD
from .brush_scene import BrushScene
from .instruments import DIM, MINT, Mark, Response, Signals, icon
from . import simulation as sim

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


class StudioWindow(MonitorWindow):
    """Use the original receiver, calibration and capture lifecycle for all sources."""

    def __init__(self, port=None, replay=None, log_dir=None, profile_dir=None, demo=True):
        self.mode = "start"
        super().__init__(log_dir=log_dir, profile_dir=profile_dir)
        self.timer.stop()
        self.repaint_timer.stop()
        self.menuBar().hide()
        self._old = self.takeCentralWidget()
        self._old.setParent(self)
        self._old.hide()
        self.setWindowTitle("PenScope  ·  触觉毛笔监测")
        self.setStyleSheet(STYLE)
        self.setMinimumSize(940, 600)
        area = QApplication.primaryScreen().availableGeometry()
        self.resize(min(1480, area.width() - 36), min(928, area.height() - 60))
        self.paused = False
        self._clock = time.monotonic()
        self._last_paint = 0.0
        self._previous = -1
        self._speed = 1.0
        self._index = 0
        self._main_page()
        self._calibration_panel()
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
        if self.mode == "usb":
            super().refresh_ports()

    def disconnect(self):
        # Re-declare the name so PySide's QObject.disconnect overload does not shadow it.
        MonitorWindow.disconnect(self)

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
        self.tag = label("    /    触觉毛笔监测")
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
        self.signals = Signals()
        self.scene = BrushScene()
        self.scene.home_requested.connect(lambda: self.set_camera(0))
        self.left.addWidget(self.scene, 1)
        self.response = Response(self.signals)
        self.left.addWidget(self.response)
        self.body.addLayout(self.left, 65)
        self.body.addWidget(self.signals, 35)
        overlay = QVBoxLayout(self.scene)
        overlay.setContentsMargins(8, 12, 12, 0)
        cameras = row()
        cameras.addStretch()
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
        self.motion.addItems(sim.MOTIONS)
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
        self._usb_controls()
        self.carets = [Caret(field) for field in (self.motion, self.speed, self.rate_box, self.port_box)]
        self._adapt()

    def _adapt(self):
        small = self.width() < 1160 or self.height() < 760
        m = 12 if small else 19
        self.space.setContentsMargins(m, m - 2, m, m - 2)
        self.space.setSpacing(m - 3)
        self.body.setSpacing(m - 3)
        self.left.setSpacing(m - 3)
        self.tag.setVisible(self.width() > 1120)
        self.response.setFixedHeight(max(95, min(148, round(self.height() * 0.16))))
        self.bar.setFixedHeight(60 if small else 72)
        self.tray.setFixedHeight(57 if small else 68)

    def resizeEvent(self, e):
        super().resizeEvent(e)
        if hasattr(self, "tray"):
            self._adapt()

    def _usb_controls(self):
        page = QWidget()
        self.stack.addWidget(page)
        bar = row(page, (0, 0, 0, 0), 8)
        self.port_box.setMinimumWidth(108)
        self.port_box.setMaximumWidth(180)
        self.port_box.lineEdit().setPlaceholderText("选择串口")
        self.rate_box.setMinimumWidth(96)
        self.connect_button.setObjectName("accent")
        self.settings = QPushButton("  校准设置")
        self.settings.setIcon(icon("sliders", MINT))
        self.settings.clicked.connect(self.show_calibration)
        self.live_message = label("")
        self.live_message.setMinimumWidth(48)
        self.live_message.setSizePolicy(QSizePolicy.Ignored, QSizePolicy.Preferred)
        for w in (
            self.port_box,
            self.refresh,
            self.rate_box,
            self.connect_button,
            self.settings,
            self.record_button,
        ):
            bar.addWidget(w)
        bar.addWidget(self.live_message, 1)
        self.open_settings = QPushButton("校准")
        self.open_settings.clicked.connect(self.show_calibration)
        self.stack.widget(0).layout().insertWidget(3, self.open_settings)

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
        self._speed = (0.25, 0.5, 1.0, 1.5, 2.0)[index]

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
        self.signals.data.clear()
        self.stack.setCurrentIndex(int(mode == "usb"))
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
        self.refresh_ports()
        self.footer.setText("选择串口并连接，笔尖悬空后归零")
        self.scene.waiting = "连接 USB 后显示毛笔姿态"
        self.paused = False
        self._redraw(True)

    def start_demo(self):
        if not self._change("demo"):
            return
        self.duration = float(sim.PERIOD)
        self.progress.setRange(0, sim.PERIOD * 100)
        self.end_time.setText("00:16")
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
            self.apply_field_profile(sim.PROFILE)
            # A paused animation has no missing simulated samples. Use its own
            # clock so startup and GUI stalls cannot manufacture a spurious lift.
            self._demo_epoch = time.monotonic() - self.elapsed
            self._offset = 0
            self._index = int(self.elapsed * 100) - 600
            self._motion = self.motion.currentIndex()
            first = sim.sample(self._index, self._motion)
            yaw = sim.orientation(self._index / 100, self._motion)[2]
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
            n = self._offset + int(self.elapsed * sim.HZ + 1e-7)
            while self._index <= n:
                self.accept(
                    sim.sample(self._index, self._motion),
                    self._demo_epoch + self._index / sim.HZ,
                )
                self._index += 1
        else:
            while (
                self._index < len(self.replay_frames) and self._timestamps[self._index] <= self.elapsed
            ):
                self.accept(self.replay_frames[self._index], now)
                self._index += 1

    def accept(self, s, now, raw=""):
        super().accept(s, now, raw)
        pressure = self.board_view.paper.pressure if self.tip_direction is not None else np.nan
        self.signals.data.append(s, pressure)

    def tick(self):
        if self.mode == "usb":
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
                self._offset += sim.PERIOD * sim.HZ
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
        if self._previous == (self.received, fresh) and not force and not usb:
            return
        sc = self.scene
        sc.air_gap = sim.hover_height(self.elapsed, self._motion) if self.mode == "demo" else 6.0
        sc.active = bool(fresh and s.imu_ok and self.attitude.initialized)
        sc.valid_nib = bool(
            sc.active and self.tip_direction is not None and (self.baseline.board is None or s.board_ok)
        )
        if sc.active:
            sc.pose = self.attitude.world_matrix
            sc.full_scale = self.full_scale.value()
            sc.bend = self.local_bend if sc.valid_nib else np.zeros(2)
            sc.paper_bend = self.tip_direction[0] if sc.valid_nib else np.zeros(2)
            sc.contact = self.board_view.paper if sc.valid_nib else self._empty_contact()
        elif usb:
            sc.waiting = "等待有效 IMU 数据" if self.serial else "连接 USB 后显示毛笔姿态"
        else:
            sc.waiting = "等待有效 IMU 数据"
        sc.update()
        if not force and now - self._last_paint < 0.064:
            return
        self._previous = (self.received, fresh)
        self._last_paint = now
        if self.mode != "demo":
            self.board_view.active = sc.active
            self.board_view.matrix = sc.pose
            self.dial.active = sc.valid_nib
            self.dial.usb_heading = (
                (270.0 + self.heading_change) % 360
                if sc.active and self.heading_change is not None
                else None
            )
            self.dial.full_scale = self.full_scale.value()
            self.update_readouts(s, fresh)
        self.signals.fresh = fresh
        self.signals.update()
        self.response.delta = self.latest_delta if fresh and self.baseline else None
        self.response.contact = sc.contact.pressure if sc.valid_nib else None
        self.response.update()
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
            if self.serial and not self.recording:
                msg = self.health.text() if fresh else "数据中断，请检查 USB 连接"
                if fresh and not self.baseline:
                    msg = "请在校准设置中进行笔头归零"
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
        from .paper import PaperContact

        return PaperContact()

    def closeEvent(self, event):
        self.panel.close()
        super().closeEvent(event)
