"""Numerical and stream failure tests for the real strip-board protocol."""
import os
os.environ.setdefault('QT_QPA_PLATFORM', 'offscreen')
os.environ['PYQTGRAPH_QT_LIB'] = 'PySide6'
from dataclasses import replace
import math
import numpy as np
import pytest
from brushbot.pen_monitor.core import (Attitude, Calibrator, CalibrationError,
    Sample, direction, gravity_quaternion, parse_sample, rotation)


@pytest.fixture(scope='session', autouse=True)
def qt_session():
    from PySide6.QtWidgets import QApplication
    from PySide6.QtCore import QCoreApplication, QEvent
    app = QApplication.instance() or QApplication([])
    yield app
    app.closeAllWindows()
    QCoreApplication.sendPostedEvents(None, QEvent.DeferredDelete)
    app.processEvents()


def sample(i=0, pen=(-50,-60,-10), accel=(0,0,1), gyro=(0,0,0)):
    return Sample(i, i*.05, True, np.array(pen,dtype=float), True,
                  np.zeros(3), True, np.array(accel,dtype=float),
                  np.array(gyro,dtype=float), (0,0,0))


def test_protocol_and_invalid_sensor_isolation():
    s = parse_sample('2,100000,1,-1,2,3,1,4,5,6,1,0,0,1,2,0,0,0,0,0')
    assert s.t == .1 and s.pen_ok and s.imu_ok
    s = parse_sample('2,100000,1,nan,2,3,1,4,5,6,1,0,0,1,2,0,0,0,0,0')
    assert not s.pen_ok and s.imu_ok and s.board_ok
    assert parse_sample('2,100000,1,2,3') is None
    assert parse_sample('# restart') is None
    assert parse_sample('nan,100000,1,1,2,3,1,4,5,6,1,0,0,1,2,0,0,0,0,0') is None


def test_calibration_offset_and_gyro_bias():
    c = Calibrator(100)
    for i in range(41):
        s = sample(i,gyro=(1.8,.1,-.7))
        result = c.feed(s,100+i*.05)
    assert result.count == 41
    np.testing.assert_allclose(s.pen-result.pen,0)
    np.testing.assert_allclose(result.gyro,[1.8,.1,-.7])
    np.testing.assert_allclose(result.accel,[0,0,1])


@pytest.mark.parametrize('fault', ['missing','invalid','backlog','motion','magnetic_drift'])
def test_calibration_rejects_faults(fault):
    c = Calibrator(100)
    with pytest.raises(CalibrationError):
        for i in range(41):
            s = sample(i)
            if fault == 'missing' and i == 10: s = replace(s,seq=12)
            if fault == 'invalid' and i == 10: s = replace(s,pen_ok=False)
            if fault == 'motion': s = replace(s,gyro=np.array([20*(-1)**i,0,0]))
            if fault == 'magnetic_drift': s = replace(s,pen=np.array([i*2.,0,0]))
            now = 100+i*(.001 if fault == 'backlog' else .05)
            c.feed(s,now)


def test_gravity_initialization_keeps_starting_tilt():
    a = [0,math.sin(.6),math.cos(.6)]
    q = gravity_quaternion(a)
    np.testing.assert_allclose(rotation(q).T @ [0,0,1],a,atol=1e-10)
    imu = Attitude(); imu.update(sample(accel=a))
    np.testing.assert_allclose(imu.matrix,rotation(q),atol=1e-10)


def test_yaw_rotation_and_bias_removal():
    imu = Attitude()
    imu.calibrate([1.8,.1,-.7],[0,0,1])
    for i in range(21): imu.update(sample(i,gyro=(1.8,.1,89.3)))
    np.testing.assert_allclose(imu.angles,[0,0,90],atol=1e-8)
    still = Attitude(); still.calibrate([1.8,.1,-.7],[0,0,1])
    for i in range(100): still.update(sample(i,gyro=(1.8,.1,-.7)))
    np.testing.assert_allclose(still.matrix,np.eye(3),atol=1e-10)


def test_gap_not_integrated_and_bad_imu_not_used():
    imu = Attitude(); imu.update(sample())
    imu.update(replace(sample(1,gyro=(0,0,90)),t=10))
    np.testing.assert_allclose(imu.angles,0,atol=1e-10)
    assert not imu.update(replace(sample(2),imu_ok=False))
    imu.update(replace(sample(3,gyro=(0,0,90)),t=10.1))
    np.testing.assert_allclose(imu.angles,0,atol=1e-10)


def test_direction_deadzone_and_axis_mapping():
    v,theta,mag,dead = direction([1,1,0],[3,3,3])
    assert theta is None and np.linalg.norm(v) == 0 and mag > 0
    v,theta,_,_ = direction([50,0,0],[1,1,1],angle=90)
    assert abs(theta-90)<1e-8
    _,theta,_,_ = direction([0,0,50],[1,1,1],axes=(0,2),invert_y=True)
    assert theta == 270


def test_qt_stream_calibration_restart_and_stale(tmp_path):
    from PySide6.QtWidgets import QApplication
    from brushbot.pen_monitor.window import MonitorWindow
    import time
    app = QApplication.instance() or QApplication([])
    w = MonitorWindow(log_dir=tmp_path)
    w.timer.stop(); w.repaint_timer.stop()
    now = time.monotonic()
    w.calibrator = Calibrator(now-2)
    for i in range(41): w.accept(sample(i),now-2+i*.05)
    assert w.baseline is not None
    w.render_data()
    assert w.dial.active and w.board_view.tip_active and w.board_view.active
    assert '0.00' in w.values[0].text()
    # Failure must preserve the preceding calibration.
    old = w.baseline
    w.calibrator = Calibrator(now)
    w.accept(replace(sample(41),pen_ok=False),now+.05)
    assert w.baseline is old and w.calibrator is None
    w.last_arrival = time.monotonic()-2
    w.render_data()
    assert not w.dial.active and not w.board_view.active
    assert not w.cal_button.isEnabled()
    # Board reset must invalidate the session calibration.
    w.accept(sample(0),time.monotonic())
    assert w.baseline is None
    w.show(); app.processEvents()  # Exercise painter and pyqtgraph paths.
    for width,height in [(1320,940),(1160,900)]:
        w.resize(width,height); app.processEvents()
        assert w.dial.geometry().bottom() < w.direction_value.geometry().top()
        assert w.board_view.geometry().bottom() < w.angle_label.geometry().top()
    w.close()


def test_pen_zero_is_independent_of_board_motion_and_imu_failure():
    c = Calibrator(100,mode='pen')
    for i in range(41):
        s = replace(sample(i,pen=(-500,3500,7000),gyro=(80*(-1)**i,0,0)),imu_ok=False)
        baseline = c.feed(s,100+i*.05)
    np.testing.assert_allclose(baseline.pen,[-500,3500,7000])
    imu = Calibrator(100,mode='imu')
    with pytest.raises(CalibrationError,match='IMU'):
        for i in range(41):
            imu.feed(sample(i,gyro=(80*(-1)**i,0,0)),100+i*.05)


def test_imu_calibrates_with_pen_disconnected():
    c = Calibrator(100,mode='imu')
    for i in range(41):
        baseline = c.feed(replace(sample(i,gyro=(1.8,.1,-.7)),pen_ok=False),100+i*.05)
    np.testing.assert_allclose(baseline.gyro,[1.8,.1,-.7])


def test_bottom_sensor_mapping_and_gravity_mode_preserve_real_tilt():
    from brushbot.pen_monitor.core import SENSOR_TO_BOARD, matrix_angles
    assert np.linalg.det(SENSOR_TO_BOARD) == 1
    imu = Attitude(SENSOR_TO_BOARD)
    imu.update(sample(accel=(0,0,-1)))  # U1 top side facing upward.
    np.testing.assert_allclose(imu.world_matrix,np.eye(3),atol=1e-10)
    # A 30-degree real board roll must stay 30 after gyro calibration.
    accel_body = np.array([0,.5,math.sqrt(3)/2])
    imu.calibrate([1.8,.1,-.7],SENSOR_TO_BOARD.T@accel_body)
    np.testing.assert_allclose(matrix_angles(imu.world_matrix),[30,0,0],atol=1e-8)
    np.testing.assert_allclose(imu.angles,[30,0,0],atol=1e-8)


def test_direction_filter_resets_at_new_zero_and_scale_expands_only():
    from brushbot.pen_monitor.core import DirectionFilter, expanded_scale
    f = DirectionFilter(); f.update(np.array([3000.,1000.,0]),0)
    f.reset(np.zeros(3),2.)
    np.testing.assert_allclose(f.update(np.array([3.,2.,0]),2.),0)
    assert np.linalg.norm(f.update(np.array([3.,2.,0]),2.05)) < 2
    assert expanded_scale(150,400,10) == 500
    assert expanded_scale(1000,30,10) == 1000


def test_qt_pen_calibration_does_not_reset_imu(tmp_path):
    from PySide6.QtWidgets import QApplication
    from brushbot.pen_monitor.window import MonitorWindow
    import time
    app = QApplication.instance() or QApplication([])
    w=MonitorWindow(log_dir=tmp_path);w.timer.stop();w.repaint_timer.stop()
    now=time.monotonic();w.calibrator=Calibrator(now-2,mode='pen')
    for i in range(41):w.accept(sample(i,gyro=(0,0,20)),now-2+i*.05)
    assert w.baseline is not None and not w.imu_calibrated
    assert abs(w.attitude.angles[2]) > 10
    w.render_data()
    np.testing.assert_allclose(w.dial.vector,0)
    w.calibrator=Calibrator(now,mode='pen');w.render_data()
    assert not w.dial.active and '采集' in w.direction_value.text()
    w.close()


def test_imu_waits_for_still_window_without_accepting_motion():
    from brushbot.pen_monitor.core import SettledImuCalibrator
    c = SettledImuCalibrator(100)
    result = None
    for i in range(61):
        result = c.feed(sample(i,gyro=(30*(-1)**i,0,0)),100+i*.05)
        assert result is None
    assert c.waiting_for_still
    for i in range(61,105):
        result = c.feed(sample(i,gyro=(1.8,.1,-.7)),100+i*.05)
        if result:break
    assert result is not None
    np.testing.assert_allclose(result.gyro,[1.8,.1,-.7])


def test_imu_wait_timeout_and_disconnect_still_rejected():
    from brushbot.pen_monitor.core import SettledImuCalibrator
    c=SettledImuCalibrator(100)
    with pytest.raises(CalibrationError,match='15'):
        c.feed(sample(301),115.05)
    c=SettledImuCalibrator(100)
    with pytest.raises(CalibrationError,match='无效'):
        c.feed(replace(sample(10),imu_ok=False),100.5)


def test_shared_unfiltered_delta_and_rate_command(tmp_path):
    from PySide6.QtWidgets import QApplication
    from brushbot.pen_monitor.window import MonitorWindow
    import time
    app = QApplication.instance() or QApplication([])
    w = MonitorWindow(log_dir=tmp_path); w.timer.stop(); w.repaint_timer.stop()
    now = time.monotonic(); w.calibrator = Calibrator(now-2, mode='pen')
    for i in range(41): w.accept(sample(i), now-2+i*.05)
    # Even tiny changes remain the same in the circle and plotted curve.
    w.accept(sample(41,pen=(-49.8,-59.7,-10)), time.monotonic()); w.render_data()
    np.testing.assert_allclose(w.dial.vector, [-w.curves[0].yData[-1], w.curves[1].yData[-1]])
    assert np.linalg.norm(w.dial.vector) > 0
    assert w.board_view.oblique and not w.auto_scale.isChecked()
    class Port:
        def write(self, value): self.sent = value
    port = Port(); w.serial = port
    w.set_sample_rate(3); assert port.sent == b'r200\n'
    w.serial = None; w.close()


@pytest.mark.parametrize('axis', [0,1,2])
def test_gravity_pose_at_start_during_rotation_and_after_restart(axis):
    import time
    from brushbot.pen_monitor.core import SENSOR_TO_BOARD
    from brushbot.pen_monitor.window import MonitorWindow
    w = MonitorWindow()
    w.timer.stop(); w.repaint_timer.stop()
    # Start tilted, so a forced vertical or relative orientation would be observable.
    gravity_at_start = np.array([.36, -.8, .48])
    unit = np.eye(3)[axis]
    def turn(degrees):
        half_angle = np.radians(degrees)/2.
        return rotation(np.r_[np.cos(half_angle), unit*np.sin(half_angle)])
    def feed(i, gravity, rate):
        w.accept(sample(i, accel=SENSOR_TO_BOARD.T@gravity, gyro=SENSOR_TO_BOARD.T@rate), time.monotonic())
        w.render_data()
    feed(0, gravity_at_start, np.zeros(3))
    initial = w.board_view.matrix.copy()
    np.testing.assert_allclose(initial.T@[0.,0.,1.],gravity_at_start,atol=1e-10)
    assert np.linalg.det(initial) == pytest.approx(1.)
    assert '已按重力初始化' in w.imu_status.text()
    for i in range(1,21):
        feed(i, turn(1.5*(i-1)).T@gravity_at_start, unit*30.)
    np.testing.assert_allclose(w.board_view.matrix, initial@turn(30.), atol=1e-9)
    feed(0, np.array([0.,0.,1.]), np.zeros(3))  # Firmware restart.
    np.testing.assert_allclose(w.board_view.matrix, np.eye(3), atol=1e-10)
    w.close()


def test_teammate_snapshot_repeated_imu_not_integrated_twice():
    s = parse_sample('2,100000,1,-1,2,3,1,4,5,6,1,0,0,1,0,0,90,0,0,0,90000')
    assert s.imu_t == .09
    imu=Attitude(); imu.update(s)
    imu.update(replace(s,seq=3,t=.103,imu_t=.1))
    expected=imu.world_matrix.copy()
    imu.update(replace(s,seq=4,t=.106,imu_t=.1))
    np.testing.assert_allclose(imu.world_matrix,expected)


def test_serial_drains_chunk_limited_cdc_without_dropping_frames(tmp_path):
    from PySide6.QtWidgets import QApplication
    from brushbot.pen_monitor.window import MonitorWindow
    import time
    app=QApplication.instance() or QApplication([])
    w=MonitorWindow(log_dir=tmp_path); w.timer.stop();w.repaint_timer.stop()
    class ChunkedPort:
        def __init__(self):
            self.data=bytearray(''.join(f'{i},{i*3003},1,1,2,3,1,4,5,6,1,0,0,-1,0,0,0,0,0,0,{i*3003}\n' for i in range(120)).encode())
        @property
        def in_waiting(self): return min(512,len(self.data))
        def read(self,n):
            b=bytes(self.data[:n]);del self.data[:n];return b
        def close(self):pass
    port=ChunkedPort();w.serial=port
    for _ in range(5): w.tick()
    assert not port.data and w.received==120 and w.gaps==0 and w.malformed==0
    w.close()


def test_calibration_never_flushes_live_usb(tmp_path):
    from PySide6.QtWidgets import QApplication
    from brushbot.pen_monitor.window import MonitorWindow
    import time
    app=QApplication.instance() or QApplication([])
    w=MonitorWindow(log_dir=tmp_path); w.timer.stop();w.repaint_timer.stop()
    class Port:
        def reset_input_buffer(self): raise AssertionError('Must not flush active USB stream')
        def close(self): pass
    w.serial=Port();w.accept(sample(),time.monotonic())
    w.start_calibration();assert w.calibrator is not None
    w.calibrator=None;w.start_imu_calibration();assert w.imu_calibrator is not None
    w.close()


@pytest.fixture
def preview_window(tmp_path, monkeypatch):
    import serial
    from brushbot.pen_monitor.window import MonitorWindow
    def loop_port(**kwargs):
        return serial.serial_for_url('loop://', do_not_open=True, baudrate=kwargs['baudrate'],
                                     timeout=kwargs['timeout'], write_timeout=kwargs['write_timeout'])
    monkeypatch.setattr(serial,'Serial',loop_port)
    w = MonitorWindow(log_dir=tmp_path/'recordings')
    w.timer.stop(); w.repaint_timer.stop()
    w.port_box.setCurrentText('loop://')
    w.connect_button.click()
    assert w.serial is not None and w.record_button.isEnabled()
    yield w
    w.close()


def test_only_button_selected_frames_are_saved_and_preview_continues(preview_window):
    import json, time
    w = preview_window
    def frame(i):
        return f'{i},{i*50000},1,-40,-50,-10,1,0,0,0,1,0,0,-1,0,0,0,0,0,0\n'.encode()
    # Calibrate while previewing. The first recording must carry this reference.
    now=time.monotonic(); w.calibrator=Calibrator(now-2, mode='pen')
    for i in range(41):
        w.accept(sample(i),now-2+i*.05)
    w.serial.write(frame(41)); w.tick(); w.render_data()
    assert w.baseline is not None and w.dial.active and not w.log_dir.exists()
    w.serial.write(frame(42)+frame(43)[:7])
    w.record_button.click()
    first = w.recording.path
    assert w.record_button.text()=='停止采集'
    w.serial.write(frame(43)[7:]+frame(44)); w.tick()
    w.serial.write(frame(45)+frame(46)[:7]); w.record_button.click()
    assert first.read_bytes().splitlines()==(frame(44)+frame(45)).splitlines()
    events = [json.loads(s) for s in first.with_suffix('.jsonl').read_text(encoding='utf-8').splitlines()]
    assert events[0]['event']=='recording_started' and events[0]['baseline']['pen']==[-50,-60,-10]
    assert events[-1]['reason']=='manual' and events[-1]['frames']==2
    assert w.recording is None and w.record_button.text()=='开始采集'
    w.serial.write(frame(46)[7:]); w.tick()
    assert w.last.seq==46 and w.baseline is not None
    w.record_button.click()
    second = w.recording.path
    w.serial.write(frame(47)); w.tick(); w.connect_button.click()
    assert not w.record_button.isEnabled() and second!=first and second.read_bytes().splitlines()==frame(47).splitlines()
    assert json.loads(second.with_suffix('.jsonl').read_text(encoding='utf-8').splitlines()[-1])['reason']=='disconnect'
    w.connect_button.click()
    assert w.recording is None and len(list(w.log_dir.iterdir()))==4


def test_recording_error_leaves_live_preview_and_allows_retry(preview_window, monkeypatch):
    w = preview_window
    w.log_dir.touch()
    w.record_button.click()
    assert w.recording is None and w.serial is not None and '无法开始保存' in w.record_status.text()
    w.log_dir.unlink(); w.record_button.click()
    def fail_write(raw):
        raise OSError('disk full')
    monkeypatch.setattr(w.recording, 'sample', fail_write)
    w.accept(sample(1),1.,'raw')
    assert w.recording is None and w.serial is not None and w.last.seq==1
    assert '保存中断' in w.record_status.text()
    w.record_button.click()
    assert w.recording is not None


def test_replay_does_not_create_recordings(tmp_path):
    from brushbot.pen_monitor.window import MonitorWindow
    source = tmp_path/'original.csv'
    source.write_text('1,50000,1,-40,-50,-10,1,0,0,0,1,0,0,-1,0,0,0,0,0,0\n', encoding='utf-8')
    w=MonitorWindow(replay=source, log_dir=tmp_path/'output')
    w.tick(); w.render_data()
    assert w.last.seq==1 and not w.record_button.isEnabled() and not w.log_dir.exists()
    w.close()


@pytest.mark.parametrize('hz', [20,100,200,333])
def test_pen_zero_commits_mean_despite_signal_change(hz):
    c=Calibrator(100,mode='pen')
    points=[]
    for i in range(2*hz+1):
        # A valid varying signal must not turn the user's zero request into a veto.
        p=np.array([-150+12*i/(2*hz),-250,7800+45*math.sin(i/hz)])
        points.append(p)
        result=c.feed(replace(sample(i),t=i/hz,pen=p),100+i/hz)
    assert result is not None and result.warning
    np.testing.assert_allclose(result.pen,np.mean(points,axis=0))
    np.testing.assert_allclose(np.mean(np.array(points)-result.pen,axis=0),0,atol=1e-10)


def test_pen_zero_still_rejects_disconnect_at_333hz():
    c=Calibrator(100,mode='pen')
    c.feed(sample(),100)
    with pytest.raises(CalibrationError):
        c.feed(replace(sample(1),t=.003,pen_ok=False),100.003)


def test_imu_mean_calibration_accepts_small_hand_jitter_with_notice():
    c=Calibrator(100,mode='imu')
    values=[]
    for i in range(41):
        gyro=np.array([1.7+2*math.sin(i), .2, -.7])
        values.append(gyro)
        result=c.feed(sample(i,gyro=gyro),100+i*.05)
    assert result.warning
    np.testing.assert_allclose(result.gyro,np.mean(values,axis=0))
    np.testing.assert_allclose(result.accel,[0,0,1])
    imu=Attitude();imu.calibrate(result.gyro,result.accel)
    for i in range(41):imu.update(sample(i,gyro=result.gyro))
    np.testing.assert_allclose(imu.world_matrix,np.eye(3),atol=1e-10)


def test_usb_points_up_in_aligned_model_and_projection_preserves_rotation():
    from brushbot.pen_monitor.widgets import board_projection
    m=board_projection(np.eye(3))
    usb=m@np.array([0,-22,1])
    assert usb[1]>0  # Painter flips screen Y, so USB is above the center.
    assert np.linalg.det(m)==1
    q=np.array([math.cos(math.pi/4),0,0,math.sin(math.pi/4)])
    rotated=board_projection(rotation(q))@np.array([0,-22,1])
    assert rotated[0]<0 and abs(rotated[1])<1e-10


def test_brush_root_fixed_and_tip_tracks_corrected_press_polarity():
    from brushbot.pen_monitor.widgets import brush_tip_rings, board_projection
    straight = brush_tip_rings([0,0],400)
    for vector,expected in [([-400,0],[0,0,-1]),([400,0],[0,0,1]),
                            ([0,400],[-1,0,0]),([0,-400],[1,0,0])]:
        bent = brush_tip_rings(vector,400)
        np.testing.assert_allclose(bent[0], straight[0],atol=1e-10)
        center = bent.mean(axis=1)
        lateral = center[-1]-center[0]
        lateral[1] = 0
        np.testing.assert_allclose(lateral/np.linalg.norm(lateral),expected,atol=1e-10)
        np.testing.assert_allclose(brush_tip_rings(np.multiply(vector,2),400),bent,atol=1e-10)
        assert center[-1,1] < straight[-1,:,1].mean()
    front = board_projection(np.eye(3)) @ np.array([0,0,1])
    assert front[2] > 0


@pytest.mark.parametrize("dx,dy,angle", [(100,0,0), (0,100,90), (-100,0,180),
                                         (0,-100,270), (100,-100,315)])
def test_fixed_sensor_xy_after_zero_and_restart(dx,dy,angle):
    import time
    from brushbot.pen_monitor.window import MonitorWindow
    w = MonitorWindow()
    for _ in range(2):
        now = time.monotonic()
        w.accept(sample(0),now-2)
        w.render_data()
        assert not w.dial.active and not w.board_view.tip_active
        w.calibrator = Calibrator(now-2,mode='pen')
        for i in range(1,43):
            w.accept(sample(i),now-2+(i-1)*.05)
        paper = w.board_view.paper
        for i in range(43,48):
            w.accept(sample(i,pen=(-50+dx,-60+dy,7000)),now+(i-43)*.05)
        w.render_data()
        assert w.board_view.tip_active and w.dial.active
        assert float(w.direction_value.text().split('°')[0]) == pytest.approx(angle)
        np.testing.assert_equal(w.dial.vector,[-dx,dy])
        np.testing.assert_equal(w.board_view.vector,[dx,-dy])
        assert paper.down
    w.close()


def test_compass_draws_tuft_apex_at_correct_angle_and_radius():
    from brushbot.pen_monitor.widgets import DirectionDial, CYAN
    view = DirectionDial()
    view.resize(300,300)
    view.active = True
    view.full_scale = 400
    def rendered_point(x,y):
        view.vector = np.array([x,y])
        image = view.grab().toImage()
        dpr = image.devicePixelRatio()
        pixels = [(i,j) for j in range(30,271) for i in range(30,271)
                  if image.pixelColor(int(i*dpr),int(j*dpr)).name() == CYAN]
        assert pixels
        return np.mean(pixels,axis=0)

    center = rendered_point(0,0)
    for x,y in [(100,0),(0,200),(-300,0),(0,-400),(200,150),(-400,-400)]:
        offset = rendered_point(x,y)-center
        expected = 110*np.array([-x,-y]) / max(400,np.hypot(x,y))
        np.testing.assert_allclose(offset, expected, atol=1.)
    view.close()


def test_drag_orbit_and_home_do_not_change_imu_calibration():
    from PySide6.QtCore import Qt, QPoint
    from PySide6.QtTest import QTest
    from PySide6.QtWidgets import QPushButton
    from brushbot.pen_monitor.window import MonitorWindow
    w = MonitorWindow(); w.show()
    view = w.board_view
    w.attitude.q = np.array([.5,.5,.5,.5])
    before = w.attitude.q.copy()
    QTest.mousePress(view,Qt.LeftButton,pos=QPoint(30,40))
    QTest.mouseMove(view,QPoint(150,85))
    QTest.mouseRelease(view,Qt.LeftButton,pos=QPoint(150,85))
    assert not np.allclose(view.camera,np.eye(3))
    moved = view.camera.copy()
    for _ in range(6): view.orbit(100,0)
    np.testing.assert_allclose(view.camera,moved,atol=1e-12)
    next(b for b in w.findChildren(QPushButton) if b.text()=='回到平放视角').click()
    np.testing.assert_equal(view.camera,np.eye(3))
    np.testing.assert_equal(w.attitude.q,before)
    assert not view.oblique
    w.close()


def test_preload_spikes_and_invalid_frames_do_not_hold_contact():
    import time
    from brushbot.pen_monitor.core import Baseline
    from brushbot.pen_monitor.window import MonitorWindow
    w = MonitorWindow()
    contact = w.board_view.paper
    w.baseline = Baseline(np.zeros(3), np.ones(3), np.zeros(3), np.zeros(3), 50)
    now = time.monotonic()
    def feed(i, xyz, valid=True):
        w.accept(replace(sample(i, pen=xyz), pen_ok=valid), now + i*.05)
    for i, xyz in enumerate([(0,0,0), (240,0,0), (0,0,0), (0,0,240), (1,2,1)]):
        feed(i, xyz)
        assert not contact.down
    for i in range(5, 10):
        feed(i, (0,0,-240))
    assert contact.down and contact.pressure > .5
    feed(10, (0,0,-240), valid=False)
    assert not contact.down and contact.pressure == 0.
    feed(20, (200,0,0))
    assert not contact.down
    feed(21, (200,0,0))
    assert contact.down
    feed(22, (0,0,0))
    assert not contact.down
    w.close()


@pytest.mark.parametrize('hz', [20, 50, 100, 200, 333])
def test_contact_reflects_current_load_at_every_rate(hz):
    from brushbot.pen_monitor.paper import PaperContact
    contact = PaperContact()
    for i in range(hz+1):
        contact.update(i/hz, (120.,160.,0.), np.ones(3), 400)
        if i/hz < .008:
            assert not contact.down
    assert contact.down and .45 < contact.pressure < .55
    light = contact.pressure
    for i in range(1,hz+1):
        contact.update(1.+i/hz, (0.,0.,400.), np.ones(3), 400)
    assert contact.pressure == 1.
    contact.update(2.+1/hz, (0.,0.,-200.), np.ones(3), 400)
    assert contact.pressure == pytest.approx(light)
    contact.update(4., (0.,0.,-200.), np.ones(3), 400)
    assert not contact.down
    contact.update(4.04, (0.,0.,-200.), np.ones(3), 400)
    assert contact.down
    contact.update(4.08, (0.,0.,0.), np.ones(3), 400)
    assert not contact.down and contact.pressure == 0.


@pytest.mark.parametrize('degrees', [0,45,90,135,180,225,270,315,17,123])
def test_pressed_hairs_spread_on_plane_in_sensor_bend_direction(degrees):
    from brushbot.pen_monitor.paper import PAPER_AXES, PAPER_CENTER, PAPER_NORMAL, PaperContact
    from brushbot.pen_monitor.widgets import TIP_ROOT, brush_on_paper
    angle = np.deg2rad(degrees)
    vector = np.array([np.cos(angle), np.sin(angle)]) * 250.
    contact = PaperContact()
    for t in (0.,.05):
        contact.update(t, (*vector, 100.), np.ones(3), 400)
    for pose in (np.eye(3), rotation([.5,.5,.5,.5]), rotation([0.,1.,0.,0.]),
                 rotation([np.cos(.31), 0., np.sin(.31), 0.])):
        normal = PAPER_NORMAL if pose[:,1]@PAPER_NORMAL <= 0 else -PAPER_NORMAL
        shift, rings = brush_on_paper(pose, vector, vector, 400, contact)
        height = (rings-PAPER_CENTER) @ normal
        assert height.min() >= -1e-10
        np.testing.assert_allclose(height[-2:], 0., atol=1e-10)
        centers = rings.mean(axis=1)
        np.testing.assert_allclose(centers[0], TIP_ROOT * pose[:,1]+shift, atol=1e-10)
        direction = centers[-1] - centers[-2]
        expected = np.array([np.cos(angle), -np.sin(angle)]) @ PAPER_AXES
        np.testing.assert_allclose(direction / np.linalg.norm(direction), expected, atol=1e-9)


def test_ambient_change_does_not_trigger_contact():
    from brushbot.pen_monitor.window import MonitorWindow
    w = MonitorWindow()
    w.calibrator = Calibrator(100, mode='pen')
    ref = np.array([10., -22., 35.])
    paper = w.board_view.paper
    def feed(i, tip_x=0, background=0, valid=True):
        s = sample(i, pen=(tip_x,0,3200), gyro=(0,35,65))
        w.accept(replace(s, board=ref+[0,0,background], board_ok=valid), 100+s.t)
    for i in range(41):
        feed(i)
    np.testing.assert_allclose(w.baseline.board, ref)
    for i in range(41,55):
        feed(i, tip_x=42, background=52)
    assert w.tip_direction[2] == 42 and not paper.down
    for i in range(55,65):
        feed(i, tip_x=180, background=52)
    assert paper.down
    feed(65, tip_x=180, valid=False)
    assert not paper.down
    w.close()


def test_paper_fills_contact_view_and_keeps_its_frame_under_load():
    from brushbot.pen_monitor.widgets import BrushView
    view = BrushView()
    view.resize(563,479)
    view.reset_view()
    view.active = True
    def paper_bounds():
        img = view.grab().toImage()
        dpr = img.devicePixelRatio()
        points = [(x,y) for x in range(0,view.width(),4) for y in range(0,view.height(),4)
                  if img.pixelColor(int(x*dpr),int(y*dpr)).name() == '#f1e7d4']
        return np.min(points,axis=0), np.max(points,axis=0)
    view.tip_active = True
    for pose in (np.eye(3), rotation([.5,.5,.5,.5])):
        view.matrix = pose
        view.paper.lift()
        low, high = paper_bounds()
        assert np.all(high-low > .85*np.array([view.width(),view.height()]))
        for t in (0., .05):
            view.paper.update(t, [0,0,400], np.ones(3), 400)
        np.testing.assert_equal(paper_bounds(), [low, high])
    view.close()


def test_axial_contact_shortens_and_flares_at_a_fixed_position_then_releases_cleanly():
    from brushbot.pen_monitor.paper import PAPER_CENTER, PAPER_NORMAL
    from brushbot.pen_monitor.widgets import BrushView, brush_on_paper
    view = BrushView()
    view.resize(520, 460)
    view.active = view.tip_active = True
    view.matrix = rotation([np.sqrt(.5), -np.sqrt(.5), 0., 0.])
    def geometry():
        return brush_on_paper(view.matrix, view.vector, view.paper_vector, view.full_scale, view.paper)
    def draw():
        return view.grab().toImage()
    blank = draw()
    rest_shift, rest_tip = geometry()
    assert ((rest_tip-PAPER_CENTER) @ PAPER_NORMAL).min() == pytest.approx(6.)
    def axial(t, z):
        view.paper.update(t, [0.,0.,z], np.ones(3), 400)
    axial(0., 50.); axial(.05, 50.)
    gentle_shift, gentle = geometry()
    axial(.10, -400.)
    strong_shift, strong = geometry()
    assert rest_shift[2] > gentle_shift[2] > strong_shift[2]
    np.testing.assert_allclose([rest_shift[:2],gentle_shift[:2]], [strong_shift[:2]]*2, atol=1e-10)
    np.testing.assert_allclose(strong[-1].mean(axis=0), PAPER_CENTER, atol=1e-10)
    assert np.ptp(strong[-1,:,0]) > np.ptp(gentle[-1,:,0]) + 4.
    pressed = draw()
    assert pressed != blank
    for i in range(1,50):
        axial(.10 + i*.05, -400.)
    assert draw() == pressed
    for _ in range(6):
        view.orbit(100., 0.)
    np.testing.assert_allclose(view.camera, np.eye(3), atol=1e-12)
    axial(2.6, 0.)
    view.reset_view(True)
    assert draw() == blank
    view.close()


def test_tip_camera_orbits_independently_and_returns_home():
    from PySide6.QtCore import Qt,QPoint
    from PySide6.QtTest import QTest
    from PySide6.QtWidgets import QPushButton
    from brushbot.pen_monitor.window import MonitorWindow
    w=MonitorWindow(); w.timer.stop(); w.repaint_timer.stop(); w.show()
    w.dial.active=True; w.dial.vector=np.array([120.,-330.])
    w.board_view.orbit(17,83); original=w.board_view.camera.copy()
    flat=w.dial.grab().toImage()
    QTest.mousePress(w.dial,Qt.LeftButton,pos=QPoint(25,45))
    QTest.mouseMove(w.dial,QPoint(145,120))
    QTest.mouseRelease(w.dial,Qt.LeftButton,pos=QPoint(145,120))
    assert w.dial.grab().toImage()!=flat
    moved=w.dial.camera.copy()
    for _ in range(6): w.dial.orbit(100,0)
    np.testing.assert_allclose(w.dial.camera,moved,atol=1e-12)
    next(b for b in w.findChildren(QPushButton) if b.text()=='笔锋回到平放视角').click()
    assert w.dial.grab().toImage()==flat
    np.testing.assert_equal(w.board_view.camera,original)
    w.close()


@pytest.mark.parametrize('tilt', [0., 35., 85.])
def test_brush_heading_separates_tilt_from_spin(tilt):
    from brushbot.pen_monitor.core import brush_heading
    def rot(deg, axis):
        half = math.radians(deg) / 2
        return rotation(np.r_[math.cos(half), math.sin(half)*np.eye(3)[axis]])
    # Tip-down reference. Tipward +body Y points along -world Z.
    upright = rot(-90, 0)
    for turn in (0, 45, 90, 180, 270, 360):
        yaw = rot(turn, 2)
        for pose in (yaw @ rot(tilt, 0) @ upright, rot(tilt, 0) @ upright @ rot(-turn, 1)):
            error = (brush_heading(pose) - turn + 180) % 360 - 180
            assert abs(error) < 1e-9
    assert brush_heading(rot(90, 0)) is None


@pytest.mark.parametrize('turn', [-90., 90., 180., 360.])
def test_twist_changes_compass_and_contact_in_the_same_paper_frame(turn):
    import time
    from brushbot.pen_monitor.core import Baseline
    from brushbot.pen_monitor.window import MonitorWindow
    w = MonitorWindow()
    w.baseline = Baseline(np.zeros(3), np.ones(3), np.zeros(3), np.zeros(3), 41)
    paper = w.board_view.paper
    seq = 0
    def feed(x=0., y=0., angular_speed=0., valid=True):
        nonlocal seq
        # Upright with the nib pointing down. Positive sensor gyro Y
        # is positive world Z and therefore counterclockwise from above.
        s = sample(seq, pen=(x,y,0), accel=(0,1,0), gyro=(0,angular_speed,0))
        w.accept(replace(s, imu_ok=valid), time.monotonic())
        seq += 1
    for _ in range(5):
        feed(-200)
    w.render_data()
    np.testing.assert_allclose(w.dial.vector, [200, 0], atol=1e-9)
    for _ in range(40):
        feed(angular_speed=turn/2.)
    w.render_data()
    assert w.dial.usb_heading == pytest.approx((270.+turn)%360,abs=1e-9)
    assert not paper.down
    phi = math.radians(turn)
    for x, y, expected in [(-200, 0, [math.cos(phi), math.sin(phi)]),
                           (-200*math.cos(phi), -200*math.sin(phi), [1, 0])]:
        paper.lift()
        for _ in range(4):
            feed(x, y)
        w.render_data()
        sensor_angle = round(math.degrees(math.atan2(y,x)) % 360, 1) % 360
        assert float(w.direction_value.text().split('°')[0]) == sensor_angle
        np.testing.assert_allclose(w.dial.vector, 200*np.array(expected), atol=1e-8)
        assert paper.down
        np.testing.assert_allclose(w.board_view.paper_vector, -w.dial.vector)
        np.testing.assert_allclose(w.board_view.vector, [x,-y])
    feed(-200, valid=False)
    w.render_data()
    assert not w.dial.active and not paper.down and w.dial.usb_heading is None
    assert w.direction_value.text().startswith("180.0°")
    feed()
    w.render_data()
    w.heading_button.click()
    feed(-200)
    w.render_data()
    assert w.dial.usb_heading == pytest.approx(270)
    np.testing.assert_allclose(w.dial.vector, [200,0], atol=1e-9)
    assert not paper.down
    w.close()


@pytest.mark.parametrize('turn_deg', [0., 38., 90., -90., 180.])
def test_rotating_scale_places_sensor_zero_on_the_displayed_positive_bx_tip(monkeypatch, turn_deg):
    from brushbot.pen_monitor import widgets

    labels = {}
    points = []
    class InstrumentedPainter(widgets.QPainter):
        def drawText(self, rect, alignment, text):
            labels[text] = np.array([rect.center().x(), rect.center().y()])
            return super().drawText(rect, alignment, text)

        def drawEllipse(self, point, rx, ry):
            points.append(np.array([point.x(), point.y()]))
            return super().drawEllipse(point, rx, ry)

    monkeypatch.setattr(widgets, 'QPainter', InstrumentedPainter)
    dial = widgets.DirectionDial()
    dial.resize(320, 320)
    dial.active = True
    dial.usb_heading = (270. + turn_deg) % 360.
    angle = math.radians(turn_deg)
    dial.vector = -100. * np.array([math.cos(angle), math.sin(angle)])
    dial.grab()
    center = np.array([160.,160.])
    zero = labels['0°'] - center
    apex = points[-1] - center
    np.testing.assert_allclose(zero/np.linalg.norm(zero), apex/np.linalg.norm(apex), atol=1e-8)
    # At an oblique angle the 3-D apex has parallax; the engraved labels
    # stay in the disk plane as the camera moves independently of the pen.
    dial.orbit(24, -18)
    dial.grab()
    ninety = labels['90°'] - center
    projected_by = (dial.camera @ [math.sin(angle),math.cos(angle),0.])[:2] * [1,-1]
    np.testing.assert_allclose(ninety/np.linalg.norm(ninety),
                               projected_by/np.linalg.norm(projected_by), atol=1e-8)
    dial.close()


def hall_pose(board, degrees, force=(0., 0., 0.)):
    """Synthetic pen with a permanent magnetic bias and a known installation twist."""
    from brushbot.pen_monitor.field import Pose
    hx, hy, hz = board
    c, s = np.cos(np.deg2rad(degrees)), np.sin(np.deg2rad(degrees))
    pen = np.array([1850+c*hy+s*hz, -260+s*hy-c*hz, 3200-hx]) + force
    ref = np.asarray(board, dtype=float)
    return Pose(np.tile(pen, (41, 1)), np.tile(ref, (41, 1)), (pen, ref))


@pytest.mark.parametrize('degrees', [0., 31.5, -89., 179.9, -179.9])
def test_three_pose_recovers_twist_and_force_in_an_unseen_orientation(degrees):
    from brushbot.pen_monitor.field import FieldProfile
    profile = FieldProfile.fit(*(hall_pose(h, degrees) for h in
                                 [(45, 22, -4), (45, 4, 22), (38, -21, 7)]))
    assert profile.angle == pytest.approx(degrees)
    assert profile.validation_error < 1e-10
    assert np.linalg.det(profile.matrix) == pytest.approx(1)
    p, h = hall_pose((-12, 35, 19), degrees, (-7, 12, 22)).centers
    np.testing.assert_allclose((p - profile.pen) - profile.matrix @ (h - profile.board),
                               [-7, 12, 22], atol=1e-10)


def test_field_validation_rejects_weak_collinear_and_contaminated_poses():
    from brushbot.pen_monitor.field import FieldProfile
    a, b, c = [hall_pose(h, 35.) for h in [(45, 22, -4), (45, 4, 22), (38, -21, 7)]]
    for third in (a, b, hall_pose((45, -14, 48), 35.),
                  hall_pose((38, -21, 7), 35., (0, 0, 18))):
        with pytest.raises(CalibrationError):
            FieldProfile.fit(a, b, third)
    with pytest.raises(CalibrationError):
        FieldProfile.fit(a, a, c)


def test_field_profile_is_keyed_by_physical_usb_device_and_validated(tmp_path, monkeypatch):
    import json
    from types import SimpleNamespace
    from brushbot.pen_monitor import field
    dev = SimpleNamespace(device='/dev/cu.usbmodem1', serial_number='brush-A', vid=0x303a, pid=0x1001)
    key = field.device_key('/dev/tty.usbmodem1', [dev])
    dev.device = '/dev/cu.usbmodem2'
    assert key and field.device_key(dev.device, [dev]) == key
    dev.serial_number = None
    assert field.device_key(dev.device, [dev]) is None
    profile = field.FieldProfile.fit(*(hall_pose(h, 29.) for h in
                                      [(45, 22, -4), (45, 4, 22), (38, -21, 7)]))
    field.save_profile(tmp_path, key, profile)
    path = field.profile_path(tmp_path, key)
    original = path.read_bytes()
    assert field.load_profile(tmp_path, key).as_dict() == profile.as_dict()
    assert field.load_profile(tmp_path, 'another board') is None
    def fail_replace(*args):
        raise OSError('disk failure')
    monkeypatch.setattr(field.os, 'replace', fail_replace)
    with pytest.raises(OSError):
        field.save_profile(tmp_path, key, profile)
    assert path.read_bytes() == original and list(tmp_path.iterdir()) == [path]
    data = json.loads(original)
    for changes in ({'angle_deg': float('nan')}, {'board': [0, 0]}, {'device': 'wrong'}):
        path.write_text(json.dumps(dict(data, **changes)), encoding='utf-8')
        with pytest.raises(ValueError):
            field.load_profile(tmp_path, key)


@pytest.mark.parametrize('hz', [20, 100, 333])
def test_field_capture_still_window_at_all_rates(hz):
    from brushbot.pen_monitor.field import PoseCapture
    capture = PoseCapture(100.)
    for i in range(2*hz+1):
        pose = capture.feed(replace(sample(i), t=i/hz), 100.+i/hz)
    np.testing.assert_allclose(pose.centers[0], sample().pen)
    with pytest.raises(CalibrationError):
        PoseCapture(100.).feed(replace(sample(), board_ok=False), 100.)
    with pytest.raises(CalibrationError, match='转笔'):
        capture = PoseCapture(100.)
        for i in range(2*hz+1):
            capture.feed(replace(sample(i, gyro=(0, 0, 35)), t=i/hz), 100.+i/hz)


def test_three_pose_button_persists_zero_and_compensates_only_common_field(tmp_path, monkeypatch):
    from brushbot.pen_monitor import window
    now = [40.]
    monkeypatch.setattr(window.time, 'monotonic', lambda: now[0])
    w = window.MonitorWindow(log_dir=tmp_path/'recordings', profile_dir=tmp_path/'cal')
    w.timer.stop(); w.repaint_timer.stop()
    w.device_key = 'usb:303a:1001:simulated'
    w._reset_session()
    seq = 0

    def feed(ref, count=1, force=(0., 0., 0.), valid=True):
        nonlocal seq
        p, h = hall_pose(ref, -37., force).centers
        for _ in range(count):
            seq += 1
            now[0] += .05
            w.accept(replace(sample(seq, pen=p), board=h, board_ok=valid), now[0])
        w.render_data()

    poses = [(45, 22, -4), (45, 4, 22), (38, -21, 7)]
    for ref in poses:
        feed(ref)
        assert w.field_button.isEnabled()
        w.field_button.click()
        feed(ref, 43)
    assert not (tmp_path/'recordings').exists()
    assert w.field_profile.angle == pytest.approx(-37.)
    assert '已启用' in w.field_status.text()
    feed((0, 20, -30))
    np.testing.assert_allclose(w.latest_delta, 0., atol=1e-10)
    feed(poses[0], 4, force=(41, -20, 17))
    np.testing.assert_allclose(w.history[-1][1], [41, -20, 17], atol=1e-10)
    assert w.tip_direction[2] == pytest.approx(np.hypot(41, 20))
    feed(poses[2], valid=False)
    assert w.latest_delta is None and np.isnan(w.history[-1][1]).all()
    assert not w.board_view.paper.down
    w._reset_session()
    feed(poses[1])
    np.testing.assert_allclose(w.latest_delta, 0., atol=1e-10)
    baseline = w.baseline
    w.field_button.click()
    feed(poses[0], 43)
    w.field_button.click()
    feed(poses[0], 43)
    assert '变化不足' in w.field_status.text() and w.baseline is baseline
    w.field_cancel.click()
    # A session re-zero after local bias drift must preserve the mapping on rotation.
    feed(poses[2], force=(3, 4, 5))
    w.cal_button.click()
    feed(poses[2], 43, force=(3, 4, 5))
    feed(poses[0], force=(3, 4, 5))
    np.testing.assert_allclose(w.latest_delta, 0., atol=1e-10)
    w.device_key = 'different unit'
    w._reset_session()
    assert w.baseline is None and w.field_profile is None
    w.close()


def test_noisy_three_pose_compensation_keeps_tip_response():
    from brushbot.pen_monitor.field import FieldProfile, PoseCapture
    rng = np.random.default_rng(2026)
    positions = [(42, 25, -3), (42, 3, 25), (34, -23, 7)]
    poses = []
    for ref in positions:
        p, h = hall_pose(ref, 27.).centers
        cap = PoseCapture(10.)
        for i in range(201):
            if i % 2 == 0:
                ref_reading = h + rng.normal(0, .65, 3)
            s = replace(sample(i), t=i/100, pen=p+rng.normal(0, 1.4, 3), board=ref_reading)
            pose = cap.feed(s, 10.+s.t)
        poses.append(pose)
    profile = FieldProfile.fit(*poses)
    assert abs(profile.angle - 27.) < 1.
    assert .9 < min(profile.sigma) <= max(profile.sigma) < 2.
    for i in range(16):
        ref = [28., 30*np.sin(i), 30*np.cos(i)]
        force = np.array([20., -7., 5.]) if i % 2 else np.zeros(3)
        p, h = hall_pose(ref, 27., force).centers
        delta = p-profile.pen-profile.matrix @ (h-profile.board)
        np.testing.assert_allclose(delta, force, atol=.7)


@pytest.mark.parametrize('turn_deg', [0., 67., 90., 180.])
def test_rendered_nib_preserves_horizontal_bend_polarity_at_every_heading(monkeypatch, turn_deg):
    import time
    from brushbot.pen_monitor import widgets
    from brushbot.pen_monitor.core import Baseline, brush_heading
    from brushbot.pen_monitor.window import MonitorWindow

    apex = []
    class TipPainter(widgets.QPainter):
        def drawEllipse(self, point, rx, ry):
            apex.append(np.array([point.x(), point.y()]))
            return super().drawEllipse(point, rx, ry)

    monkeypatch.setattr(widgets, 'QPainter', TipPainter)
    w = MonitorWindow()
    w.dial.setFixedSize(320, 320)
    w.baseline = Baseline(np.zeros(3), np.ones(3), np.zeros(3), np.zeros(3), 40)
    seq = 0
    def feed(pen):
        nonlocal seq
        w.accept(sample(seq, pen=pen, accel=(0, 1, 0)), time.monotonic())
        seq += 1

    def rendered_apex():
        w.render_data()
        w.dial.grab()
        return apex[-1].copy()

    try:
        feed((0, 0, 0))
        w.heading_reference = brush_heading(w.attitude.world_matrix) - turn_deg
        feed((0, 0, 0))
        center = rendered_apex()
        angle = np.deg2rad(turn_deg)
        c, s = np.cos(angle), np.sin(angle)
        for right, down in [(1., 0.), (-1., 0.), (0., 1.), (0., -1.), (.6, -.8)]:
            # Generate sensor XY for a known paper stroke at this barrel yaw.
            pen = (-200*(c*right-s*down), -200*(s*right+c*down), 0.)
            paper = w.board_view.paper
            paper.lift()
            for _ in range(5):
                feed(pen)
            tip = rendered_apex() - center
            assert paper.down
            np.testing.assert_allclose(tip/np.linalg.norm(tip), [-right, down], atol=1e-7)
            assert np.linalg.norm(tip) == pytest.approx(60., abs=.5)
    finally:
        w.close()


def test_preview_presents_latest_sample_between_readout_refreshes(monkeypatch):
    from brushbot.pen_monitor import window
    from brushbot.pen_monitor.core import Baseline
    now = [50.]
    monkeypatch.setattr(window.time, 'monotonic', lambda: now[0])
    w = window.MonitorWindow()
    w.timer.stop(); w.repaint_timer.stop()
    w.baseline = Baseline(np.zeros(3), np.ones(3), np.zeros(3), np.zeros(3), 50)
    try:
        for i in range(6):
            now[0] = 50. + i*.01
            w.accept(replace(sample(i, pen=(10*i, 0., 0.)), t=i*.01), now[0])
            if i in (0, 2, 5):
                w.present_latest()
                assert abs(w.dial.vector[0]) == pytest.approx(10*i)
            if i == 2:
                assert w.curves[0].yData[-1] == pytest.approx(0.)
        # Some frames were never painted individually; all were retained for the plots.
        now[0] += .02
        w.accept(replace(sample(6, pen=(60.,0.,0.)), t=.06), now[0])
        w.present_latest()
        now[0] += .05  # no more USB frames; flush the trailing plot update
        w.present_latest()
        np.testing.assert_array_equal(w.curves[0].yData, np.arange(0., 61., 10.))
        assert w.received == 7
        now[0] += .6
        w.present_latest()
        assert not w.dial.active and not w.board_view.active and not w.board_view.paper.down
    finally:
        w.close()


def test_contact_confirmation_is_fast_for_clear_pressure_but_rejects_a_single_spike():
    from brushbot.pen_monitor.paper import PaperContact
    contact = PaperContact()
    sigma = np.ones(3)
    def push(ms, z):
        contact.update(ms/1000., [0.,0.,z], sigma, 400)
        return contact.down
    assert not push(0, 100) and not push(10, 0)
    assert not push(20, 100) and push(30, 100)  # 2 USB frames at 100 Hz
    assert not push(40, 0)
    assert not push(50, 9) and not push(60, 100) and not push(70, 9)
    assert push(81, 9)  # light contact still needs the full 30 ms
    assert not push(90, 0)
    assert not push(100, 100) and not push(400, 100)  # a gap starts confirmation again
