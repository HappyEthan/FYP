from pathlib import Path
import shutil
import subprocess

import pytest


ROOT = Path(__file__).resolve().parents[2]
FIRMWARE = ROOT / "firmware" / "legacy" / "xiao_esp32s3_mlx90393_monitor_fixed90"
pytestmark = pytest.mark.skipif(
    shutil.which("g++") is None, reason="firmware host tests require g++"
)


def test_frame_guard_accepts_sustained_signal_and_rejects_corrupt_frames(tmp_path):
    """A missing retry decision or bad retry resolution must fail this host test."""
    binary = tmp_path / "frame_guard_test"
    compile_result = subprocess.run(
        [
            "g++", "-std=c++11", "-Wall", "-Wextra", "-Werror",
            "-I", str(FIRMWARE),
            str(ROOT / "tests" / "firmware" / "frame_guard_test.cpp"),
            "-o", str(binary),
        ],
        text=True,
        capture_output=True,
    )
    assert compile_result.returncode == 0, compile_result.stderr
    run_result = subprocess.run([str(binary)], text=True, capture_output=True)
    assert run_result.returncode == 0, run_result.stderr


def test_serial_commands_accepts_only_complete_reboot_commands(tmp_path):
    binary = tmp_path / 'serial_commands_test'
    compiled = subprocess.run([
        'g++', '-std=c++11', '-Wall', '-Wextra', '-Werror', '-I', str(FIRMWARE),
        str(ROOT / 'tests' / 'firmware' / 'serial_commands_test.cpp'), '-o', str(binary),
    ], text=True, capture_output=True)
    assert compiled.returncode == 0, compiled.stderr
    result = subprocess.run([str(binary)], text=True, capture_output=True)
    assert result.returncode == 0, result.stderr
