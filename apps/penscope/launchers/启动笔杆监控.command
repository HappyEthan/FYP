#!/bin/zsh
REPO_ROOT="$(cd "${0:A:h}/../../.." && pwd)"
cd "$REPO_ROOT"
if [[ ! -x .venv-pen-monitor/bin/python ]]; then
  echo '未找到运行环境，请参考 src/brushbot/pen_monitor/README.md 安装。'
  read '?按回车退出…'
  exit 1
fi
export PYTHONPATH="$REPO_ROOT/src${PYTHONPATH:+:$PYTHONPATH}"
export PYQTGRAPH_QT_LIB=PySide6
exec .venv-pen-monitor/bin/python -m brushbot.pen_monitor "$@"
