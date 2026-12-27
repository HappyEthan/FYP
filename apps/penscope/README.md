# PenScope 桌面应用与发布入口

本目录统一保存 PenScope 单文件发布版、桌面启动器、打包脚本、依赖和设计资料。
分模块主实现仍位于 [`src/brushbot/pen_monitor/`](../../src/brushbot/pen_monitor/README.md)；
单文件版是面向不需要安装整个仓库的发布入口。

## 目录

| 路径 | 用途 |
|---|---|
| `PenScope-监测脚本-v2.py` | 单文件发布入口；自带视觉、磁传感和三维界面逻辑 |
| `requirements.txt` | 单文件版与分模块桌面端运行依赖（含 OpenCV） |
| `docs/` | 系统设计、项目核查和白点识别方案复评；原报告中的相对链接已按新位置更新 |
| `dev/PenScope-白点识别测试.py` | 白点识别/相机取流的独立开发测试工具，不是主程序依赖 |
| `assets/` | 白点预览图、相机标定板等应用资料 |
| `launchers/pen_monitor_app.py` | 启动分模块主实现，也可作为 PyInstaller 入口 |
| `launchers/build_pen_monitor_app.sh` | macOS PyInstaller 打包脚本 |
| `launchers/启动笔杆监控.command` | macOS 一键启动分模块主实现 |
| `configs/`、`output/`、`tmp/` | 本机设备偏好、预览/构建产物和开发验证材料；按仓库规则不入 Git |

## 运行

单文件发布版，从仓库根目录执行：

```powershell
python -m pip install -r apps/penscope/requirements.txt
python apps/penscope/PenScope-监测脚本-v2.py
```

分模块主实现，从仓库根目录执行：

```powershell
python apps/penscope/launchers/pen_monitor_app.py
```

分模块版的详细接线、三姿态标定、数据回放和测试说明见
[`src/brushbot/pen_monitor/README.md`](../../src/brushbot/pen_monitor/README.md)。
单文件版与分模块版共享的数据格式、版本和接口约定以对应版本的文档和测试为准；
两套实现的报告、配置和本机数据分别保存在各自位置。
