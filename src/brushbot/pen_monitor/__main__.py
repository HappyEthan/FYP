import argparse
import os
from pathlib import Path
import sys

# Select a single Qt binding even if the legacy PyQt5 monitor is also installed.
os.environ['PYQTGRAPH_QT_LIB'] = 'PySide6'
from PySide6.QtWidgets import QApplication
from .window import MonitorWindow
from .recording import default_recording_dir


def main():
    parser = argparse.ArgumentParser(description='PenScope: USB pen-tip and IMU monitor')
    sources = parser.add_mutually_exclusive_group()
    sources.add_argument('--port', help='connect this serial port on launch')
    sources.add_argument('--replay', type=Path, help='replay bring-up CSV at original timing')
    parser.add_argument('--log-dir', type=Path, default=default_recording_dir())
    args = parser.parse_args()
    app = QApplication(sys.argv[:1]); app.setApplicationName('PenScope')
    window = MonitorWindow(args.port, args.replay, args.log_dir)
    window.show()
    sys.exit(app.exec())


if __name__ == '__main__':
    main()
