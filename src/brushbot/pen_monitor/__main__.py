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
    sources.add_argument('--demo', action='store_true', help='run the presentation view with simulated samples')
    sources.add_argument('--usb', action='store_true', help='start on the USB page without opening a port')
    parser.add_argument('--classic', action='store_true', help='run the original PenScope monitor')
    parser.add_argument('--log-dir', type=Path, default=default_recording_dir())
    args = parser.parse_args()
    if args.classic and (args.demo or args.usb):
        parser.error('--classic cannot be combined with --demo or --usb')
    app = QApplication(sys.argv[:1]); app.setApplicationName('PenScope')
    if not args.classic and (sys.platform == 'win32' or args.demo or args.usb):
        from .studio import StudioWindow
        window = StudioWindow(args.port, args.replay, args.log_dir, demo=not args.usb)
    else:
        window = MonitorWindow(args.port, args.replay, args.log_dir)
    window.show()
    sys.exit(app.exec())


if __name__ == '__main__':
    main()
