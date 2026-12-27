# brushbot.monitor

磁信号 Monitor 桌面应用。需要安装 `monitor` 可选依赖（PyQt5、pyqtgraph、pyserial）。

- `sources.py`：串口和样本源。
- `core.py`：信号解析、基线与显示模型。
- `control.py`：采样控制和录制桥接。
- `recorder.py`：本地记录。
- `window.py`：主窗口；`cartesian_return_panel.py`、`experiment_panel.py` 是实验工作区面板。

从仓库根目录运行：

```powershell
python -m brushbot.monitor
```

测试位于 `tests/monitor/`；实验服务与执行代码见 `brushbot.experiments`。
