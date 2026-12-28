---
project: 04-monitor
status: active
---

# 04 · Monitor（数采平台）

Monitor 是当前毛笔数采平台的主线名称。原 **PenScope** 是同一平台的历史名称；代码目录 `apps/penscope/`、包 `brushbot.pen_monitor` 和单文件脚本名暂时保留原名。早期磁信号监视器现称 **Signal Monitor**，展示工作站归 **Exhibition Monitor**；两者都不在本板块，见 [Signal Monitor](../90-other/signal-monitor/README.md) 与 [展示工作站](../90-other/exhibition/README.md)。

平台在同一工作流中整合相机白点定位、笔杆 IMU、笔头与板载磁传感器数据、记录与回放以及桌面显示。当前集成主线是 Monitor；硬件与固件、StrokePlan 契约和机械臂执行分别由其他三个板块承接。

## 运行与实现入口

| 入口 | 内容 |
|---|---|
| [scripts/run_monitor.py](../../scripts/run_monitor.py) | 新 Monitor 的常用源码启动入口（模块化主实现）。 |
| [apps/penscope/README.md](../../apps/penscope/README.md) | 单文件发布版、打包入口、依赖与运行方式。 |
| [src/brushbot/pen_monitor/README.md](../../src/brushbot/pen_monitor/README.md) | 分模块主实现、连接、校准、记录和回放指南。 |
| [硬件与固件板块](../01-hardware/README.md) | 笔杆板、PICO 固件和长条板固件入口。 |

## 设计与评审

| 文档 | 内容 |
|---|---|
| [系统设计与开发报告](design/system-design.md) | 原 PenScope Windows 单脚本版的系统设计、数据处理和使用说明。 |
| [白点识别方案复评](design/white-dot-tracking.md) | 白点检测、显示和时序传递的复核与重新设计建议。 |
| [首轮数采与前馈控制验证](validation.md) | 原 Data Acquisition 项目的短轨迹采集与前馈控制验证方案。 |
| [项目核查报告](archive/project-review.md) | 原 PenScope 单脚本版在评审阶段的问题、证据和后续项。 |

## 采集与记录边界

采集记录保存原始磁信号、时间、命令位姿、baseline 和毛笔／装配／姿态条件；逐拍实际位姿不作为命令线程的同步采集要求。原始视频和大体积时序数据留在本机，`docs/` 只保存协议、清单和少量验收样例。文件字段、保存流程和回放方法以两个运行入口为准。

跨板块的实验证据、对照和长期指标见[系统评价与实验索引](../90-other/system-evaluation/README.md)。

## 历史资料

| 文档 | 内容 |
|---|---|
| [legacy-data-acquisition.md](archive/legacy-data-acquisition.md) | 已并入 Monitor 的 Data Acquisition 项目说明。 |
| [data-collection-history.md](archive/data-collection-history.md) | 早期相机与触觉示范采集构思。 |
| [legacy-acceptance/](archive/legacy-acceptance/) | 旧采集验收数据产物。 |
