#!/usr/bin/env python3
"""启动 Monitor 主界面（模块化主实现），无需手动设置 PYTHONPATH。"""

from pathlib import Path
import os
import sys


def main() -> int:
    root = Path(__file__).resolve().parents[1]
    sys.path.insert(0, str(root / "src"))
    os.chdir(root)

    from brushbot.pen_monitor.__main__ import main as monitor_main

    monitor_main()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
