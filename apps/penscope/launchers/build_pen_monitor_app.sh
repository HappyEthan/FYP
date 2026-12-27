#!/bin/sh
set -eu
cd "$(dirname "$0")/../../.."
.venv-pen-monitor/bin/python -m PyInstaller --noconfirm --windowed --onedir \
  --name PenScope --osx-bundle-identifier com.fyp.penscope --paths src \
  --distpath output/pen_monitor --workpath tmp/pen_monitor_build \
  --specpath tmp --exclude-module PySide6.QtWebEngineCore \
  --exclude-module PySide6.QtWebEngineWidgets --exclude-module PySide6.QtQml \
  --exclude-module PySide6.QtQuick --exclude-module PySide6.QtPdf \
  apps/penscope/launchers/pen_monitor_app.py
