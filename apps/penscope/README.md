# Monitor（原 PenScope）桌面应用与发布入口

> 文档主线将该平台称为 **Monitor**；本目录、包和单文件脚本仍暂用 PenScope 名称。完整文档见 [docs/04-monitor](../../docs/04-monitor/README.md)。

本目录统一保存 Monitor 单文件发布版、桌面启动器、打包脚本和依赖。
分模块主实现的常用源码启动入口是 [`scripts/run_monitor.py`](../../scripts/run_monitor.py)，
实现仍位于 [`src/brushbot/pen_monitor/`](../../src/brushbot/pen_monitor/README.md)；
单文件版是面向不需要安装整个仓库的发布入口。

## 目录

| 路径 | 用途 |
|---|---|
| `PenScope-监测脚本-v2.py` | 单文件发布入口；自带视觉、磁传感和三维界面逻辑 |
| `requirements.txt` | 单文件版与分模块桌面端运行依赖（含 OpenCV） |
| `dev/PenScope-白点识别测试.py` | 白点识别/相机取流的独立开发测试工具，不是主程序依赖 |
| `assets/` | 白点预览图、相机标定板等应用资料 |
| `launchers/pen_monitor_app.py` | PyInstaller 打包入口；源码启动新 Monitor 使用 `scripts/run_monitor.py` |
| `launchers/build_pen_monitor_app.sh` | macOS PyInstaller 打包脚本 |
| `launchers/启动笔杆监控.command` | macOS 一键启动分模块主实现 |
| `configs/`、`output/`、`tmp/` | 本机设备偏好、预览/构建产物和开发验证材料；按仓库规则不入 Git |

## 运行

单文件发布版，从仓库根目录执行：

```powershell
python -m pip install -r apps/penscope/requirements.txt
python apps/penscope/PenScope-监测脚本-v2.py
```

分模块主实现，从仓库根目录使用安装了依赖的 Python 环境执行（安装示例见
[`src/brushbot/pen_monitor/README.md`](../../src/brushbot/pen_monitor/README.md)）：

```powershell
python scripts/run_monitor.py
```

`apps/penscope/launchers/pen_monitor_app.py` 保留为 PyInstaller 打包入口。

## 文档

设计与评审文档已移至 docs/04-monitor：

- [Monitor 数采平台文档](../../docs/04-monitor/README.md)
- [系统设计与开发报告](../../docs/04-monitor/design/system-design.md)
- [白点识别方案复评](../../docs/04-monitor/design/white-dot-tracking.md)
- [项目核查报告](../../docs/04-monitor/archive/project-review.md)

分模块版的详细接线、三姿态标定、数据回放和测试说明见
[`src/brushbot/pen_monitor/README.md`](../../src/brushbot/pen_monitor/README.md)。
单文件版与分模块版共享的数据格式、版本和接口约定以对应版本的文档和测试为准；
设计与评审报告统一保存在 docs/04-monitor，配置和本机数据分别保存在各自本地目录。
