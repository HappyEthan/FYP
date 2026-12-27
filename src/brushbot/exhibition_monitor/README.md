# brushbot.exhibition_monitor

展示服务的桌面监控客户端；与 `brushbot.exhibition` 通过本地接口连接。

- `gateway.py`、`state_store.py`、`connection_panel.py`：连接、状态和本地同步。
- `window.py`、`navigation.py`、`monitor_page.py`、`writing_page.py`：页面框架与书写控制。
- `sensor_panels.py`、`pressure_plot.py`、`pressure_smoothing.py`：传感、压力和磁信号显示。
- `sz_template.py`、`sz_canvas.py`、`practice_panel.py`：字形模板和练习画布。

需要 `monitor` 可选依赖时从仓库根目录运行：

```powershell
python -m brushbot.exhibition_monitor
```

测试位于 `tests/exhibition_monitor/`。
