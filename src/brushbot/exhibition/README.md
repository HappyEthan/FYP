# brushbot.exhibition

书写机器人展示服务与本地 GUI 的共享协议层。

- `contracts.py`：展示状态契约。
- `robot_service.py`、`sensor_service.py`：机械臂和传感服务。
- `hanzi_preview.py`：输入字形到笔画预览。
- `server.py`：本地 HTTP 服务；`windows_launcher.py` 是 Windows 启动辅助。

从仓库根目录运行 `python -m brushbot.exhibition`。依赖和安装范围见
[`docs/README.md`](../../../docs/README.md) 及当前硬件/笔杆使用说明；离线测试位于
`tests/exhibition/`。
