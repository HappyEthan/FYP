"""No ports or files from an actual user session are needed."""

from dataclasses import replace
import os
import time

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
os.environ["PYQTGRAPH_QT_LIB"] = "PySide6"
import numpy as np
import pytest
from PySide6.QtWidgets import QApplication
from PySide6.QtCore import Qt
from brushbot.pen_monitor import simulation as sim
from brushbot.pen_monitor.core import parse_sample
from brushbot.pen_monitor.instruments import Trends
from brushbot.pen_monitor.studio import StudioWindow


@pytest.fixture
def view(tmp_path, monkeypatch):
    app = QApplication.instance() or QApplication([])

    def no_port(*a, **kw):
        pytest.fail("Demo must not open any serial port")

    monkeypatch.setattr("brushbot.pen_monitor.window.serial.Serial", no_port)
    monkeypatch.setattr("brushbot.pen_monitor.window.list_ports.comports", lambda: [])
    w = StudioWindow(log_dir=tmp_path / "logs", profile_dir=tmp_path / "calibration")
    w.timer.stop()
    w.repaint_timer.stop()
    w.setAttribute(Qt.WA_DontShowOnScreen)
    yield w
    w.close()
    app.processEvents()


def test_simulator_matches_firmware():
    for mode in range(3):
        for i in (0, 140, 1580):
            line = sim.snapshot(i, mode)
            assert len(line.split(",")) == 21
            s = parse_sample(line)
            assert s.pen_ok and s.imu_ok and s.board_ok
            np.testing.assert_array_equal(s.board, sim.sample(i + 1, mode).board)
            assert s.imu_t == pytest.approx(s.t - 0.00054)
            assert np.linalg.norm(s.accel) == pytest.approx(1, abs=1e-5)
            np.testing.assert_allclose(s.pen, sim.sample(i + 1600, mode).pen)
            np.testing.assert_allclose(s.gyro, sim.sample(i + 1600, mode).gyro)


def test_status_tracks_raw_values_and_contact(view, tmp_path):
    w = view
    assert w.mode == "demo" and w.serial is None and w.recording is None
    assert w.scene.active and w.scene.valid_nib and w.scene.contact.down
    t, x = w.signals.data.series()
    assert x.shape[1] == 13 and t[-1] == 1
    np.testing.assert_allclose(x[-1, :12], np.r_[w.last.pen, w.last.board, w.last.accel, w.last.gyro])
    assert not np.allclose(w.response.delta, x[-1, :3])
    assert w.response.contact == pytest.approx(x[-1, 12])
    w.seek_to(229)
    assert not w.scene.contact.down
    w.seek_to(600)
    assert w.scene.contact.down
    assert not (tmp_path / "logs").exists()
    assert not (tmp_path / "calibration").exists()


def test_demo_transport(view):
    w = view
    w.play.click()
    assert w.paused
    t = w.elapsed
    w.tick()
    assert t == w.elapsed
    w.progress.seek.emit(780)
    assert w.elapsed == 7.8 and w.paused
    w.play.click()
    w._clock -= 0.04
    w.tick()
    assert not w.paused and w.elapsed > 7.8
    w.speed.setCurrentIndex(4)
    assert w._speed == 2
    w.seek_to(1599)
    before = w.last.seq
    w._clock -= 0.04
    w.tick()
    assert 0 <= w.elapsed < 0.35 and w.last.seq > before
    assert w.gaps == 0
    w.repeat.click()
    w.seek_to(1599)
    w._clock -= 0.05
    w.tick()
    assert w.paused and w.elapsed == w.duration


def test_slow_first_paint_does_not_generate_a_lift(view, monkeypatch):
    w = view
    assert w.response.contact > 0
    next_time = time.monotonic() + 1
    monkeypatch.setattr("brushbot.pen_monitor.studio.time.monotonic", lambda: next_time)
    w.elapsed = 0.01
    w._advance()
    assert w.signals.data.values[-1][12] > 0


def test_three_motion_presets(view):
    w = view
    w.motion.setCurrentIndex(2)
    w.start_demo()
    w.seek_to(200)
    assert w.response.contact == 0.0
    pose = w.scene.pose.copy()
    w.seek_to(600)
    assert w.response.contact == 0.0 and not np.allclose(w.scene.pose, pose)
    w.motion.setCurrentIndex(1)
    w.start_demo()
    w.seek_to(40)
    assert w.response.contact > 0.8
    w.seek_to(140)
    assert w.response.contact == 0.0


def test_bounds_and_views(view):
    w = view
    w.show()
    for i in range(3):
        w.resize(*[(940, 600), (1280, 740), (1440, 900)][i])
        w.views.button(i).click()
        QApplication.processEvents()
        assert w.scene.width() > 520 and w.scene.height() > 290
        assert w.scene.geometry().right() < w.signals.geometry().left()
        assert w.scene.geometry().bottom() < w.response.geometry().top()
        assert w.views.checkedId() == i
        assert not w.grab().isNull()


def test_invalid_sensor_and_gap_are_not_displayed_as_zero():
    t = Trends()
    t.append(sim.sample(0), 0.5)
    t.append(replace(sim.sample(2), imu_ok=False), np.nan)
    _, x = t.series()
    assert np.isnan(x[1]).all()
    assert np.isnan(x[2, 6:]).all() and np.isfinite(x[2, :6]).all()


def test_switches_flush_demo_and_do_not_open_ports(view, tmp_path):
    w = view
    w.sources.button(1).click()
    assert w.mode == "usb" and w.last is None and not w.scene.active
    assert w.baseline is None and w.field_profile is None and not w.signals.data.times
    path = tmp_path / "source.csv"
    path.write_text("\n".join(sim.snapshot(i) for i in range(100)), encoding="ascii")
    assert w.open_recording(path)
    w.seek_to(33)
    assert w.mode == "replay" and w.scene.active and w.serial is None and w.baseline is None
    assert w.response.contact is None and w.recording is None
    w.sources.button(0).click()
    assert w.mode == "demo" and w.scene.valid_nib


def test_usb_preview_recording_and_disconnect(view, tmp_path, monkeypatch):
    w = view
    w.enter_usb()

    class Serial:
        in_waiting = 0
        is_open = False

        def __init__(self, **kw):
            self.writes = []

        def open(self):
            self.is_open = True

        def reset_input_buffer(self):
            pass

        def read(self, n):
            return b""

        def write(self, s):
            self.writes.append(s)

        def close(self):
            self.is_open = False

    monkeypatch.setattr("brushbot.pen_monitor.window.serial.Serial", Serial)
    w.port_box.setCurrentText("COM8")
    w.connect_button.click()
    assert w.serial and w.serial.writes == [b"\nr100\n"]
    w.record_button.click()
    assert w.recording is not None
    w.buffer = (sim.snapshot(0) + "\n" + sim.snapshot(1) + "\n").encode("ascii")
    w._consume_serial_buffer(time.monotonic())
    w._redraw(True)
    assert w.scene.active and not w.scene.valid_nib and w.signals.fresh
    assert w.recording.frames == 2 and w.cal_button.isEnabled()
    w.record_button.click()
    assert w.recording is None
    (csv,) = (tmp_path / "logs").glob("*.csv")
    assert csv.read_text(encoding='utf-8').splitlines() == [sim.snapshot(0), sim.snapshot(1)]
    w.last_arrival -= 1
    w._redraw(True)
    assert not w.scene.active and not w.signals.fresh
    w.connect_button.click()
    assert w.serial is None
