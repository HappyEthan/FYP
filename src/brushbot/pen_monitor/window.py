from collections import deque
from dataclasses import replace
from datetime import datetime
from pathlib import Path
import time
import numpy as np
import serial
from serial.tools import list_ports
from PySide6.QtCore import Qt, QStandardPaths, QTimer
from PySide6.QtGui import QAction, QKeySequence
from PySide6.QtWidgets import (QCheckBox, QComboBox, QDoubleSpinBox, QFrame,
    QGridLayout, QHBoxLayout, QLabel, QMainWindow, QPushButton,
    QVBoxLayout, QWidget)
import pyqtgraph as pg

from .core import (Attitude, Calibrator, CalibrationError,
                   SENSOR_TO_BOARD, SettledImuCalibrator, direction,
                   brush_heading, expanded_scale, matrix_angles, parse_sample)
from .widgets import AXES, BrushView, DirectionDial
from .recording import Recording, default_recording_dir
from .field import (FieldProfile, PoseCapture, check_prediction, device_key, estimate_angle,
                    load_profile, save_profile, tip_matrix)

STYLE = '''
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
'''


def label(text, name='muted'):
    obj = QLabel(text); obj.setObjectName(name)
    return obj


def card():
    frame = QFrame(); frame.setObjectName('card')
    layout = QVBoxLayout(frame); layout.setContentsMargins(16,12,16,12)
    layout.setSpacing(6)
    return frame, layout


class MonitorWindow(QMainWindow):
    def __init__(self, port=None, replay=None, log_dir=None, profile_dir=None):
        super().__init__()
        self.setAttribute(Qt.WA_DeleteOnClose, True)
        self.setWindowTitle('PenScope 0.18.4 · 笔杆传感器监控')
        self.resize(1320, 940)
        self.setMinimumSize(1160, 900)
        self.setStyleSheet(STYLE)
        self.serial = None
        self.buffer = b''
        self.replay_path = replay
        self.replay_frames = []
        self.replay_index = 0
        self.replay_started = 0
        self.baseline = None
        self.calibrator = None
        self.profile_dir = Path(profile_dir) if profile_dir is not None else Path(
            QStandardPaths.writableLocation(QStandardPaths.GenericDataLocation)) / 'PenScope' / 'hall'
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
        quit_action = QAction('退出 PenScope', self)
        quit_action.setShortcut(QKeySequence.Quit)
        quit_action.setMenuRole(QAction.QuitRole)
        quit_action.triggered.connect(self.close)
        self.menuBar().addMenu('文件').addAction(quit_action)
        self.refresh_ports()
        self.timer = QTimer(self); self.timer.timeout.connect(self.tick); self.timer.start(5)
        self.repaint_timer = QTimer(self)
        self._presented_state = None
        self._readout_pending = False
        self._next_readout = 0.
        self.repaint_timer.setTimerType(Qt.PreciseTimer)
        self.repaint_timer.timeout.connect(self.present_latest)
        self.repaint_timer.start(16)
        if replay:
            self.replay_frames = [s for line in Path(replay).read_text(encoding='utf-8').splitlines()
                                  if (s := parse_sample(line)) is not None]
            if not self.replay_frames:
                raise ValueError('回放文件没有有效的 20 或 21 列传感器数据')
            self.replay_started = time.monotonic()
            self.port_box.setEnabled(False); self.connect_button.setEnabled(False)
            self.connection.setText('●  文件回放 · 非实时硬件')
        elif port:
            self.port_box.setCurrentText(port)
            QTimer.singleShot(100, self.toggle_connection)

    def _build_ui(self):
        root = QWidget(); root.setObjectName('root'); self.setCentralWidget(root)
        outer = QVBoxLayout(root); outer.setContentsMargins(24,20,24,14); outer.setSpacing(14)
        top = QHBoxLayout()
        titles = QVBoxLayout(); titles.addWidget(label('PenScope  /  笔尖与姿态', 'title'))
        titles.addWidget(label('四层长条板 · USB 实时采集 · 笔头 MLX90393 + IMU'))
        top.addLayout(titles); top.addStretch()
        self.port_box = QComboBox(); self.port_box.setEditable(True); self.port_box.setMinimumWidth(230)
        self.refresh = QPushButton('刷新'); self.refresh.clicked.connect(self.refresh_ports)
        self.connect_button = QPushButton('连接'); self.connect_button.clicked.connect(self.toggle_connection)
        self.record_button = QPushButton('开始采集')
        self.record_button.setEnabled(False)
        self.record_button.setToolTip('保存这段 USB 原始数据和校准信息，停止后继续预览')
        self.record_button.clicked.connect(self.toggle_recording)
        self.rate_box = QComboBox(); self.rate_box.addItems(['20 Hz','50 Hz','100 Hz','200 Hz','333 Hz'])
        self.rate_box.setCurrentText('100 Hz')
        self.rate_box.setToolTip('笔头目标采集频率；板载磁场和 IMU 独立采集，实际笔头频率见连接状态')
        self.rate_box.activated.connect(self.set_sample_rate)
        top.addWidget(self.rate_box)
        top.addWidget(self.port_box); top.addWidget(self.refresh); top.addWidget(self.connect_button)
        top.addWidget(self.record_button)
        outer.addLayout(top)
        toolbar, t = card()
        row = QHBoxLayout()
        self.connection = label('○  未连接', 'section')
        self.health = label('笔头 —   板载磁传感器 —   IMU —')
        state = QVBoxLayout(); state.addWidget(self.connection); state.addWidget(self.health)
        row.addLayout(state); row.addStretch()
        self.calibration_label = label('未归零 · 请先将笔头空载静置')
        self.calibration_label.setWordWrap(True); self.calibration_label.setMaximumWidth(370)
        row.addWidget(self.calibration_label)
        self.cal_button = QPushButton('Recalibration · 笔头归零')
        self.cal_button.setObjectName('primary'); self.cal_button.setEnabled(False)
        self.cal_button.clicked.connect(self.start_calibration); row.addWidget(self.cal_button)
        t.addLayout(row)
        field_row = QHBoxLayout()
        self.field_status = label('地磁补偿 · 待连接')
        field_row.addWidget(self.field_status, 1)
        self.field_button = QPushButton('三姿态标定')
        self.field_button.setToolTip('笔头悬空停稳时点击。每次换一个朝向，共取三次，无需对准 USB。')
        self.field_button.setEnabled(False)
        self.field_button.clicked.connect(self.capture_field_pose)
        self.field_cancel = QPushButton('取消标定')
        self.field_cancel.clicked.connect(self.cancel_field)
        self.field_cancel.hide()
        field_row.addWidget(self.field_cancel); field_row.addWidget(self.field_button)
        t.addLayout(field_row); outer.addWidget(toolbar)

        body = QHBoxLayout(); body.setSpacing(14)
        left, plots = card()
        plots.addWidget(label('笔头三轴曲线', 'section'))
        self.curve_caption = label('原始磁场 B · µT  /  归零后显示 ΔB  /  最近 30 秒')
        plots.addWidget(self.curve_caption)
        self.plots, self.curves, self.values = [], [], []
        for i, axis in enumerate('XYZ'):
            heading = QHBoxLayout()
            name = label(f'{axis} AXIS', 'section'); name.setStyleSheet(f'color:{AXES[i]}')
            value = label('— µT', 'section'); value.setAlignment(Qt.AlignRight)
            value.setStyleSheet(f'color:{AXES[i]}; font-size:21px; font-family:Menlo')
            heading.addWidget(name); heading.addStretch(); heading.addWidget(value); plots.addLayout(heading)
            plot = pg.PlotWidget(background='#111e30')
            plot.setMinimumHeight(80)
            plot.showGrid(x=True,y=True,alpha=.17)
            plot.setMenuEnabled(False); plot.hideButtons()
            plot.setMouseEnabled(x=False,y=False)
            plot.setXRange(-30, 0, padding=0)
            plot.getAxis('left').setWidth(58)
            plot.getAxis('left').enableAutoSIPrefix(False)
            for axis_name in ('left','bottom'):
                plot.getAxis(axis_name).setTextPen('#91a5bd')
                plot.getAxis(axis_name).setPen('#31445b')
            plot.setLabel('left','µT'); plot.setLabel('bottom','时间','s')
            plot.addItem(pg.InfiniteLine(pos=0, angle=0, pen=pg.mkPen('#506179',style=Qt.DashLine)))
            curve = plot.plot(pen=pg.mkPen(AXES[i],width=2),connect='finite')
            self.plots.append(plot); self.curves.append(curve); self.values.append(value)
            plots.addWidget(plot,1)
        plots.addWidget(label('曲线保留真实噪声；归零不会抹去信号变化。'))
        body.addWidget(left, 29)

        direction_card, d = card()
        d.addWidget(label('笔锋形变罗盘', 'section'))
        self.heading_label = label('纸面方向 · 等待 IMU')
        d.addWidget(self.heading_label)
        self.dial = DirectionDial(); d.addWidget(self.dial,1)
        self.direction_value = label('请先空载归零', 'section'); self.direction_value.setAlignment(Qt.AlignCenter)
        self.direction_value.setToolTip('笔头坐标角 atan2(ΔBy, ΔBx)，+Bx 为 0°，+By 为 90°')
        d.addWidget(self.direction_value)
        tip_home = QPushButton('笔锋回到平放视角')
        tip_home.clicked.connect(lambda: self.dial.reset_view())
        self.heading_button = QPushButton('USB 面朝自己 · 对准 270°')
        self.heading_button.setToolTip('可选的纸面朝向参考；地磁补偿使用两颗霍尔的相对轴向。')
        self.heading_button.setEnabled(False)
        self.heading_button.clicked.connect(self.align_usb_heading)
        d.addWidget(self.heading_button)
        d.addWidget(tip_home)
        scale_row = QHBoxLayout(); scale_row.addWidget(label('满量程'))
        self.full_scale = QDoubleSpinBox(); self.full_scale.setRange(10,50000)
        self.full_scale.setValue(400); self.full_scale.setSuffix(' µT'); self.full_scale.setDecimals(0)
        self.full_scale.setToolTip('这是显示范围，不是当前读数，也不是传感器饱和状态')
        self.auto_scale = QCheckBox('自动扩展'); self.auto_scale.setChecked(False)
        scale_row.addWidget(self.auto_scale)
        scale_row.addWidget(self.full_scale); scale_row.addStretch()
        d.addLayout(scale_row)
        self.deadzone_label = label('噪声参考 —'); d.addWidget(self.deadzone_label)
        body.addWidget(direction_card, 23)

        board_card, b = card()
        b.addWidget(label('毛笔姿态与笔锋形变', 'section'))
        self.paper_status = label('纸面接触 · 等待笔头归零')
        b.addWidget(self.paper_status)
        self.board_view = BrushView(); b.addWidget(self.board_view,1)
        self.angle_label = label('Roll —    Pitch —    Yaw —', 'section')
        self.angle_label.setAlignment(Qt.AlignCenter); b.addWidget(self.angle_label)
        imu_row = QHBoxLayout()
        home_view = QPushButton('回到平放视角'); home_view.clicked.connect(lambda: self.board_view.reset_view())
        oblique_view = QPushButton('斜视'); oblique_view.clicked.connect(lambda: self.board_view.reset_view(True))
        self.imu_button = QPushButton('IMU 均值校准'); self.imu_button.setEnabled(False)
        self.imu_button.clicked.connect(self.start_imu_calibration)
        imu_row.addWidget(label('重力参考姿态')); imu_row.addStretch()
        imu_row.addWidget(self.imu_button); b.addLayout(imu_row)
        view_row = QHBoxLayout(); view_row.addWidget(oblique_view); view_row.addWidget(home_view); b.addLayout(view_row)
        self.imu_status = label('等待 IMU 重力数据')
        self.imu_status.setWordWrap(True); b.addWidget(self.imu_status)
        body.addWidget(board_card,48); outer.addLayout(body,1)
        self.footer = label('等待连接。先接 USB，再保持笔头空载，点击 Recalibration。')
        self.record_status = label('')
        footer_row = QHBoxLayout()
        footer_row.addWidget(self.footer,1); footer_row.addWidget(self.record_status)
        outer.addLayout(footer_row)

    def set_sample_rate(self, index):
        if not self.serial:
            self.footer.setText('请先连接，再选择采集频率'); return
        if self.calibrator or self.imu_calibrator or self.field_poses is not None:
            self.footer.setText('校准完成后再切换频率'); return
        try:
            self.serial.write(f'r{[20,50,100,200,333][index]}\n'.encode())
            self.footer.setText('频率请求已发送，等待固件回报')
        except (serial.SerialException, OSError) as exc:
            self.footer.setText(f'频率设置失败：{exc}')

    def refresh_ports(self):
        current = self.port_box.currentText()
        ports = [p.device for p in list_ports.comports()]
        ports.sort(key=lambda p: ('usbmodem' not in p, p))
        self.port_box.clear(); self.port_box.addItems(ports)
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
            self.disconnect(); self.footer.setText(f'串口断开：{exc}')
            return
        if stopping:
            self._finish_recording('manual')
            return
        if not self.serial:  # The backlog guard may have disconnected the port.
            return
        try:
            self.recording = Recording(self.log_dir)
        except OSError as exc:
            self.record_status.setText(f'无法开始保存：{exc.strerror or exc}')
            return
        self.skip_partial_record = bool(self.buffer)
        self.record_button.setText('停止采集')
        self.record_status.setText('正在保存 · 0 帧')
        self.record_status.setToolTip(str(self.recording.path))
        self.log_event('recording_started', source=self.port_box.currentText(), rate=self.rate_box.currentText(),
                       calibration_id=self.calibration_count if self.baseline else None,
                       baseline=self.baseline.as_dict() if self.baseline else None,
                       field_profile=self.field_profile.as_dict() if self.field_profile else None,
                       imu_calibrated=self.imu_calibrated, gyro_bias=self.attitude.bias.tolist(),
                       attitude=self.attitude.q.tolist(), pose_mode='重力参考姿态', heading_reference_deg=self.heading_reference)

    def _finish_recording(self, reason, error=None):
        recording = self.recording
        if recording is None:
            return
        self.recording = None
        self.skip_partial_record = False
        try:
            if error is None:
                recording.event('recording_stopped', reason=reason, frames=recording.frames)
        except OSError as exc:
            error = exc
        try:
            recording.close()
        except OSError as exc:
            error = exc
        self.record_button.setText('开始采集')
        self.record_status.setText(f'保存中断：{error}' if error else f'已保存 {recording.frames:,} 帧')
        self.record_status.setToolTip(str(recording.path))

    def log_event(self, kind, **data):
        if self.recording is not None:
            try:
                self.recording.event(kind, **data)
            except OSError as exc:
                self._finish_recording('error', exc)

    def _reset_session(self):
        self.board_view.paper.lift()
        self.heading_reference = self.heading_change = None
        self.heading_button.setEnabled(False)
        self.baseline = None; self.calibrator = None; self.last = None
        self.attitude = Attitude(SENSOR_TO_BOARD); self.buffer = b''; self.history.clear(); self.arrivals.clear(); self.host_arrivals.clear()
        self.imu_calibrator = None; self.imu_calibrated = False
        self.board_view.matrix = self.attitude.world_matrix
        self.imu_status.setText('等待 IMU 重力数据')
        self.imu_button.setText('IMU 均值校准')
        self.last_arrival = 0; self.received = self.gaps = self.malformed = 0
        self.latest_delta = None
        self.tip_direction = None
        self.calibration_label.setText('未归零 · 请先将笔头空载静置')
        self.field_poses = self.pose_capture = None
        self.field_cancel.hide()
        self.field_button.setText('三姿态标定')
        self.field_button.setEnabled(False)
        self.field_profile = None
        if self.device_key:
            try:
                profile = load_profile(self.profile_dir, self.device_key)
            except (ValueError, OSError) as exc:
                self.field_status.setText(f'无法读取地磁标定，请重新标定 · {exc}')
            else:
                if profile is not None:
                    self.apply_field_profile(profile)
                else:
                    self.field_status.setText('地磁补偿未标定 · 笔头悬空停稳后可采第一姿态')
        else:
            self.field_status.setText('串口无设备序列号 · 无法绑定地磁标定' if self.serial else '地磁补偿 · 待连接')

    def apply_field_profile(self, profile):
        self.field_profile = profile
        self.baseline = profile.baseline()
        self.history.clear()
        self.board_view.paper.lift()
        self.calibration_label.setText('已使用三姿态空载零点')
        self.calibration_label.setStyleSheet('color:#46dfcb')
        self.calibration_label.setToolTip('此空载零点随安装偏角保存；可按笔头归零来微调本次连接的零点。')
        self.field_status.setText(self.field_summary())

    def field_summary(self):
        if self.field_profile is None:
            return '地磁补偿未标定'
        return (f'地磁补偿已启用 · 安装偏角 {self.field_profile.angle:+.1f}°'
                f' · 第三姿态残差 {self.field_profile.validation_error:.1f} µT')

    def cancel_field(self):
        self.field_poses = self.pose_capture = None
        self.field_cancel.hide()
        self.field_button.setText('三姿态标定')
        self.field_status.setText(self.field_summary())
        self.board_view.paper.lift()

    def capture_field_pose(self):
        if (self.pose_capture or self.calibrator or self.imu_calibrator or not self.device_key
                or not self.last or not (self.last.board_ok and self.last.pen_ok)
                or time.monotonic() - self.last_arrival > .4):
            return
        if self.field_poses is None:
            self.field_poses = []
            self.field_cancel.show()
        self.pose_capture = PoseCapture(time.monotonic())
        self.board_view.paper.lift()
        self.field_button.setEnabled(False)
        self.field_status.setText(f'第 {len(self.field_poses)+1}/3 姿态 · 笔头悬空，保持不动 2 秒')

    def retry_field_pose(self, reason):
        self.pose_capture = None
        number = len(self.field_poses) + 1
        self.field_button.setText(f'重采第 {number} 姿态')
        self.field_status.setText(f'第 {number}/3 姿态 · {reason}')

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
                self.log_event('field_calibrated', calibration_id=self.calibration_count,
                               field_profile=profile.as_dict(), baseline=self.baseline.as_dict())
                return
            if self.field_poses:
                first = self.field_poses[0]
                check_prediction(first, pose, tip_matrix(estimate_angle(first, pose)))
            self.field_poses.append(pose)
            self.field_button.setText(f'采第 {len(self.field_poses)+1} 姿态')
            instruction = ('绕笔轴转约四分之一圈' if len(self.field_poses) == 1
                           else '再同向转约四分之一圈，并略微倾斜')
            self.field_status.setText(f'已采 {len(self.field_poses)}/3 · {instruction}，悬空停稳后点击')
        except CalibrationError as exc:
            self.retry_field_pose(str(exc))
        except OSError as exc:
            self.retry_field_pose(f'保存失败 · {exc.strerror or exc}')

    def toggle_connection(self):
        if self.serial:
            self.disconnect(); return
        try:
            port = self.port_box.currentText().strip()
            if not port:
                raise ValueError('未找到串口，请接入 USB 后刷新')
            s = serial.Serial(port=None, baudrate=115200, timeout=0, write_timeout=.2)
            s.dtr = False; s.rts = False; s.port = port; s.open()
            self.serial = s; s.reset_input_buffer(); s.write(b'\nr100\n')
            self.device_key = device_key(port, list_ports.comports())
            self.rate_box.setCurrentText('100 Hz')
            self._reset_session()
            self.port_box.setEnabled(False); self.refresh.setEnabled(False)
            self.record_button.setEnabled(True); self.record_status.setText('仅预览')
            self.record_status.setToolTip('')
            self.connect_button.setText('断开'); self.connection.setText('●  已连接 · 等待数据')
        except (serial.SerialException, OSError, ValueError) as e:
            self.disconnect(); self.footer.setText(f'连接失败：{e}')

    def disconnect(self):
        if self.serial:
            self.serial.close(); self.serial = None
        self.log_event('disconnect', received=self.received, gaps=self.gaps)
        self._finish_recording('disconnect')
        self.record_button.setEnabled(False)
        if self.record_status.text() == '仅预览':
            self.record_status.clear()
        self.device_key = None
        self._reset_session()
        self.port_box.setEnabled(True); self.refresh.setEnabled(True)
        self.connect_button.setText('连接'); self.connection.setText('○  未连接')
        self.cal_button.setEnabled(False); self.cal_button.setText('Recalibration · 笔头归零')
        self.imu_button.setEnabled(False)
        self.health.setText('笔头 —   板载磁传感器 —   IMU —')

    def cancel_calibration(self, reason):
        if self.calibrator:
            self.calibrator = None
            self.calibration_label.setText(reason + (' · 保留旧零点' if self.baseline else ' · 尚未归零'))
            self.calibration_label.setStyleSheet('color:#ffbe70')
            self.cal_button.setText('Recalibration · 笔头归零')
            self.log_event('calibration_cancelled', reason=reason)
        if self.imu_calibrator:
            self.imu_calibrator = None
            self.imu_status.setText(reason + (' · 保留旧 IMU 校准' if self.imu_calibrated else ''))
            self.imu_button.setText('IMU 均值校准')
            self.log_event('imu_calibration_cancelled', reason=reason)

    def start_calibration(self):
        if self.field_poses is not None or not self.last or time.monotonic()-self.last_arrival > .4:
            return
        self.board_view.paper.lift()
        self.calibrator = Calibrator(time.monotonic(), mode='pen')
        self.cal_button.setEnabled(False)
        self.calibration_label.setText('笔头归零采集中 · 保持空载约 2 秒…')
        self.calibration_label.setStyleSheet('color:#ffbe70')
        self.log_event('calibration_started')

    def start_imu_calibration(self):
        if self.field_poses is not None or not self.last or not self.last.imu_ok or time.monotonic()-self.last_arrival > .4:
            return
        self.imu_calibrator = SettledImuCalibrator(time.monotonic())
        self.imu_button.setEnabled(False)
        self.imu_status.setText('请保持笔杆静止约 2 秒')
        self.log_event('imu_calibration_started')

    def align_usb_heading(self):
        if self.heading_change is None or time.monotonic() - self.last_arrival > .5:
            return
        self.heading_reference = brush_heading(self.attitude.world_matrix)
        self.heading_change = 0.
        self.board_view.paper.lift()
        self.log_event('usb_heading_aligned', heading_reference_deg=self.heading_reference)
        # Re-evaluate the direction on the next sensor sample.

    def accept(self, s, now, raw=''):
        if self.last and (s.t <= self.last.t or s.seq <= self.last.seq):
            self.log_event('device_restart')
            self.cancel_calibration('设备重启，请重新归零')
            self._reset_session()
        elif self.last and s.seq != self.last.seq+1:
            self.board_view.paper.lift()
            self.gaps += max(1,s.seq-self.last.seq-1)
            self.history.append((s.t-.001, np.full(3,np.nan)))
        if self.last and (s.t-self.last.t > .15 or now-self.last_arrival > .3):
            self.board_view.paper.lift()
        self.last = s; self.last_arrival = now; self.arrivals.append(s.t); self.host_arrivals.append(now); self.received += 1
        if self.recording is not None and raw:
            try:
                self.recording.sample(raw)
            except OSError as exc:
                self._finish_recording('error', exc)
        if self.pose_capture:
            self.accept_field_pose(s, now)
        if self.calibrator:
            try:
                zero_sample = s
                if self.field_profile:
                    if not s.board_ok:
                        raise CalibrationError('板载霍尔数据中断，请重试')
                    board_anchor = self.field_profile.board
                    normalized = s.pen - self.field_profile.matrix @ (s.board - board_anchor)
                    zero_sample = replace(s, pen=normalized, board=board_anchor)
                result = self.calibrator.feed(zero_sample, now)
                self.cal_button.setText(f'采集中 {self.calibrator.progress*100:.0f}%')
                if result:
                    self.board_view.paper.lift()
                    self.baseline = result; self.calibrator = None
                    self.calibration_count += 1
                    self.history.clear()
                    self.calibration_label.setText(f'笔头归零成功 · {result.count} 点 · {datetime.now():%H:%M:%S}')
                    self.calibration_label.setStyleSheet('color:#46dfcb')
                    self.calibration_label.setToolTip(result.warning or '已使用本次两秒有效数据的均值归零')
                    if result.warning:
                        self.calibration_label.setText(f'笔头归零成功 · {result.count} 点 · 采样有变化，确认空载')
                    self.cal_button.setText('Recalibration · 笔头归零')
                    self.log_event('calibrated', calibration_id=self.calibration_count,
                                   pen=result.pen.tolist(), sigma=result.sigma.tolist(), count=result.count, warning=result.warning,
                                   board=result.board.tolist() if result.board is not None else None)
            except CalibrationError as e:
                self.cancel_calibration(str(e))
        if self.imu_calibrator:
            try:
                result = self.imu_calibrator.feed(s, now)
                self.imu_button.setText(f'均值采样 {self.imu_calibrator.progress*100:.0f}%')
                if self.imu_calibrator.waiting_for_still:
                    self.imu_button.setText('等待静止…')
                    remaining = max(0,15-(now-self.imu_calibrator.started))
                    self.imu_status.setText(f'检测到转动 · 请放稳 · 剩余 {remaining:.0f} 秒')
                if result:
                    self.imu_calibrator = None
                    self.board_view.paper.lift()
                    # A gyro calibration resets the IMU's yaw origin. Carry the
                    # paper heading across that change of coordinate frame.
                    old_heading = brush_heading(self.attitude.world_matrix)
                    self.attitude.calibrate(result.gyro, result.accel)
                    new_heading = brush_heading(self.attitude.world_matrix)
                    if self.heading_reference is not None and old_heading is not None and new_heading is not None:
                        self.heading_reference += new_heading - old_heading
                    self.imu_calibrated = True
                    self.imu_status.setText(f'IMU 已校准 · {result.count} 点' + (' · 轻微运动，建议放稳复核' if result.warning else f' · {datetime.now():%H:%M:%S}'))
                    self.imu_status.setToolTip(result.warning)
                    self.imu_button.setText('IMU 均值校准')
                    self.log_event('imu_calibrated', heading_reference_deg=self.heading_reference, gyro=result.gyro.tolist(), accel=result.accel.tolist(), count=result.count, warning=result.warning)
            except CalibrationError as e:
                self.cancel_calibration(str(e))
        was_initialized = self.attitude.initialized
        self.attitude.update(s)
        if not was_initialized and self.attitude.initialized:
            self.imu_status.setText('已按重力初始化')
        heading = brush_heading(self.attitude.world_matrix) if self.attitude.initialized and s.imu_ok else None
        if self.heading_reference is None and heading is not None:
            self.heading_reference = heading
        self.heading_change = heading - self.heading_reference if heading is not None else None
        delta = s.pen - self.baseline.pen if self.baseline else s.pen.copy()
        valid = s.pen_ok and (self.field_profile is None or s.board_ok)
        if self.field_profile and valid:
            delta = delta - self.field_profile.matrix @ (s.board - self.baseline.board)
        self.latest_delta = delta if valid else None
        self.tip_direction = None
        if self.baseline and valid and self.field_poses is None and not self.calibrator and self.heading_change is not None:
            self.local_bend = delta[:2] * [1., -1.]
            self.tip_direction = direction(delta, self.baseline.sigma, invert_y=True,
                                           angle=self.heading_change, snap_to_zero=False)
            if self.auto_scale.isChecked():
                _, _, magnitude, noise = self.tip_direction
                scale = expanded_scale(self.full_scale.value(), magnitude, noise)
                if scale != self.full_scale.value():
                    self.full_scale.setValue(scale)
        reference = self.baseline.board if self.baseline else None
        if self.tip_direction is not None and s.imu_ok and self.attitude.initialized and (reference is None or s.board_ok):
            ambient_change = np.linalg.norm(s.board-reference) if reference is not None and self.field_profile is None else 0.
            self.board_view.paper.update(s.t, delta, self.baseline.sigma,
                                        self.full_scale.value(), ambient_change=ambient_change)
        else:
            self.board_view.paper.lift()
        self.history.append((s.t, delta if valid else np.full(3,np.nan)))
        while self.history and self.history[0][0] < s.t - 30.:
            self.history.popleft()

    def _consume_serial_buffer(self, now):
        if not self.buffer:
            return
        if len(self.buffer) > 1048576:
            self.cancel_calibration('串口积压超过 1 MB，请重新连接')
            self.disconnect(); return
        lines = self.buffer.split(b'\n'); self.buffer = lines.pop()
        if len(self.buffer) > 4096:
            self.buffer = b''; self.malformed += 1
        for data in lines:
            skip_record = self.skip_partial_record
            self.skip_partial_record = False
            raw = data.decode('ascii', errors='replace').strip()
            s = parse_sample(raw)
            if s:
                self.accept(s, now, '' if skip_record else raw)
            elif raw and raw[0].isdigit() and len(raw.split(','))!=4:
                self.malformed += 1
            elif raw.startswith('#') and not raw.startswith(('# sensor,','# imu,')):
                if not skip_record:
                    self.log_event('firmware', text=raw)
                if raw.startswith('# RATE '):
                    self.rate_box.setCurrentText(raw[7:].strip()+' Hz')

    def tick(self):
        now = time.monotonic()
        if now-self.last_tick > .3:
            self.cancel_calibration('界面采样中断，请重试')
            self.attitude.last_t = None
        self.last_tick = now
        if self.serial:
            try:
                # macOS CDC can expose only a small chunk per in_waiting read.
                # Drain successive chunks instead of imposing one-chunk/25ms cap.
                started = time.monotonic()
                while self.serial.in_waiting and time.monotonic()-started < .008:
                    self.buffer += self.serial.read(min(self.serial.in_waiting, 65536))
                now = time.monotonic()
                self._consume_serial_buffer(now)
            except (serial.SerialException,OSError) as e:
                self.disconnect(); self.footer.setText(f'串口断开：{e}')
        elif self.replay_frames:
            elapsed = now-self.replay_started
            while self.replay_index < len(self.replay_frames):
                s = self.replay_frames[self.replay_index]
                if s.t-self.replay_frames[0].t > elapsed: break
                self.accept(s, now); self.replay_index += 1
        if self.calibrator and (now-self.last_arrival > .3 or now-self.calibrator.started > 3):
            self.cancel_calibration('未收到连续新数据，请重试')
        if self.pose_capture and (now - self.last_arrival > .3 or now - self.pose_capture.started > 3):
            self.retry_field_pose('未收到连续新数据，请重采')
        if self.imu_calibrator and now-self.last_arrival > .3:
            self.cancel_calibration('未收到连续新数据，请重试')
        elif self.imu_calibrator and now-self.imu_calibrator.started > 15:
            self.cancel_calibration('IMU 未校准：15 秒内未获得连续静止数据')

    def present_latest(self):
        # Process every sample in accept(); present only the newest one per frame.
        now = time.monotonic()
        fresh = self.last is not None and now - self.last_arrival < .5
        state = (self.received, self.last_arrival, fresh, self.full_scale.value(),
                 bool(self.calibrator), bool(self.imu_calibrator), self.field_poses is not None,
                 self.pose_capture is not None)
        if state == self._presented_state:
            if self._readout_pending and now >= self._next_readout:
                self.update_readouts(self.last, fresh)
                self._readout_pending = False
                self._next_readout = now + .05
            return
        readouts_due = (now >= self._next_readout or self._presented_state is None
                        or state[2:] != self._presented_state[2:])
        self._presented_state = state
        self._readout_pending = not readouts_due
        if readouts_due:
            self._next_readout = now + .05
        self.render_data(readouts_due)

    def render_data(self, with_readouts=True):
        s = self.last
        fresh = s is not None and time.monotonic() - self.last_arrival < .5
        self.dial.usb_heading = ((270. + self.heading_change) % 360.
                                 if fresh and self.heading_change is not None else None)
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
            self.record_status.setText(f'正在保存 · {self.recording.frames:,} 帧')
        busy = self.calibrator is not None or self.imu_calibrator is not None
        self.cal_button.setEnabled(bool(fresh and s.pen_ok and (not self.field_profile or s.board_ok)
                                        and not busy and self.field_poses is None))
        self.imu_button.setEnabled(bool(fresh and s.imu_ok and not busy and self.field_poses is None))
        self.field_button.setEnabled(bool(self.device_key and fresh and s.pen_ok and s.board_ok
                                          and not busy and not self.pose_capture))
        if s:
            prefix = '●  文件回放' if self.replay_path else '●  USB 实时'
            hz = (len(self.arrivals)-1)/(self.arrivals[-1]-self.arrivals[0]) if len(self.arrivals)>1 and self.arrivals[-1]>self.arrivals[0] else 0
            host_hz = (len(self.host_arrivals)-1)/(self.host_arrivals[-1]-self.host_arrivals[0]) if len(self.host_arrivals)>1 and self.host_arrivals[-1]>self.host_arrivals[0] else 0
            self.connection.setText(f'{prefix} · 采样 {hz:.0f} / 接收 {host_hz:.0f} Hz' if fresh else '○  数据已中断')
            self.health.setText('   '.join(f'{name} {"正常" if fresh and ok else "无数据"}'
                 for name,ok in [('笔头',s.pen_ok),('板载磁传感器',s.board_ok),('IMU',s.imu_ok)]))
            zero_note = '安装标定已保存 · 手动归零仅本次有效' if self.field_profile else '手动归零仅本次连接有效'
            self.footer.setText(f'已接收 {self.received:,} 帧   ·   丢帧 {self.gaps}   ·   无效行 {self.malformed}   ·   固件错误计数 笔头/板载/IMU：{s.errors}   ·   {zero_note}')
        self.curve_caption.setText(('地磁补偿后 ΔB' if self.field_profile else '归零后 ΔB' if self.baseline else '未归零 · 原始磁场 B')+' · µT  /  最近 30 秒')
        if self.history:
            arr = list(self.history); t = np.array([x[0] for x in arr], dtype=float); y = np.array([x[1] for x in arr])
            t -= t[-1]
            for i, curve in enumerate(self.curves):
                curve.setData(t, y[:,i])
        else:
            for curve in self.curves: curve.setData([],[])
        for i, value in enumerate(self.values):
            value.setText(f'{self.latest_delta[i]:+.2f} µT' if fresh and self.latest_delta is not None else '— µT')
        self.heading_button.setEnabled(self.dial.usb_heading is not None)
        self.heading_label.setText(f'纸面方向 · USB 面 {self.dial.usb_heading:.0f}°'
                                   if self.dial.usb_heading is not None else '纸面方向 · 等待有效 IMU 姿态')
        if fresh and self.baseline and self.latest_delta is not None and not self.calibrator:
            # The number is read against the rotating sensor scale, even if the
            # IMU is momentarily unavailable for drawing in the paper frame.
            _, deg, mag, dead = direction(self.latest_delta, self.baseline.sigma, snap_to_zero=False)
            self.deadzone_label.setText(f'噪声参考 {dead:.1f} µT')
            self.direction_value.setText(f'{round(deg, 1) % 360:05.1f}° (Bx, By)  ·  {mag:.1f} µT  ·  {mag/self.dial.full_scale:.0%} 满量程'+('  超量程' if mag>self.full_scale.value() else '')
                                         if mag > 0 else '中心 · 0.0 µT')
        else:
            self.direction_value.setText('归零采集中…' if self.calibrator else '等待纸面朝向' if fresh and s.pen_ok and self.baseline else '请先空载归零' if fresh and s.pen_ok else '等待笔头有效数据')
            self.deadzone_label.setText('噪声参考 —')
        if self.board_view.active:
            r,p,y = matrix_angles(self.board_view.matrix)
            self.angle_label.setText(f'Roll {r:+.1f}°    Pitch {p:+.1f}°    Yaw {y:+.1f}°')
        else:
            self.angle_label.setText('Roll —    Pitch —    Yaw —')
        state = (f'落笔 · 相对挤压 {self.board_view.paper.pressure:.0%}' if self.board_view.paper.down else '抬笔') if self.dial.active and self.board_view.active else '等待有效笔头与姿态' if self.baseline else '等待笔头归零'
        if fresh and self.baseline and self.baseline.board is not None and not s.board_ok:
            state = '等待板载磁场参考'
            if self.field_profile:
                self.direction_value.setText('等待板载霍尔 · 补偿暂停')
        self.paper_status.setText('纸面接触 · '+state)

    def closeEvent(self,event):
        self.timer.stop(); self.repaint_timer.stop(); self.disconnect(); event.accept()
