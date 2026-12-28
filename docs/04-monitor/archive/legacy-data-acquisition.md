---
project: 04-monitor
status: archived
---

# Data Acquisition（旧项目，已并入 Monitor）

> 原 `05 · Data Acquisition` 项目不再单独保留；采集协议、验证和平台实现归 [Monitor 数采平台](../README.md)。本页保留原项目范围与历史链接，状态为归档。

原项目记录原始磁信号、命令位姿、时间、baseline 和毛笔／装配／姿态条件，支撑重复性与前馈关系。逐拍实际位姿不作为命令线程的同步采集要求。

截至 2026-10-19，已保留 brush2 的方向、前馈及接触测试记录。冻结方向模型首轮独立验证尚未支持可靠使用；采集流程完成与物理效果达标分别判断。

完整阶段关系见[根计划](../../../plan.md)。先读下面的主题文件；历史材料集中在 `archive/`，按记录日期解释。

## 项目目的

建立可复现的数据采集流程，当前服务命令 Z 与 `|ΔBxy|` 的对应关系及重复性验证，再逐步扩展到 StrokePlan 执行记录和 Transformer 所需的数据集。

## 范围

- 定义时间戳、坐标系、采样频率、标定编号和元数据。
- 记录控制指令与必要的触觉信号；实际机械臂状态若可用，应注明采集时机与来源，不以同步读取阻塞命令周期。
- 管理原始层、处理层和结果报告之间的关系。
- 对缺帧、时序抖动、量纲和坐标系进行质量检查。

原始视频和大体积时序数据不放进 `docs/`；`docs/` 只保存协议、清单、少量验收样例和结果报告。

## 已知限制与后续讨论

- 第一轮不建设 Transformer 训练数据集。
- 触觉和机械臂状态若来自不同设备，必须验证共同时间基或对齐误差。
- 当前实验应记录笔杆／TCP 姿态并与前馈表适用条件关联；逐点姿态是否进入 StrokePlan 留待 Transformer 阶段。原始信号应保留以支持以后重算。

## 主题文件

| 文档 | 内容 |
|---|---|
| [validation.md](../validation.md) | 后续短轨迹采集与前馈验证方案。 |
| [esp32-s3-pico1-firmware.md](../../01-hardware/firmware/esp32-s3-pico1-firmware.md) | ESP32-S3-PICO-1 + MLX90393 + LSM6DSOX 原生 USB 固件、接线与烧录说明。 |

## 实验记录

已做的阶梯、方向、前馈和接触测试统一见[实验总览与脚本索引](../../90-other/system-evaluation/实验清单.md)。

## 历史资料

| 文档 | 内容 |
|---|---|
| [data-collection-history.md](data-collection-history.md) | 早期相机与触觉示范采集构思。 |

现存历史验收数据保留在 [results/legacy-acceptance/](legacy-acceptance/)；该目录存放数据产物。

## 维护方式

本部分采用一个总 README 与按主题命名的 Markdown 文件；同主题继续修订原文件。只有确需追溯的旧设计或结果才进入 `archive/`，不再为单篇文档建立多层目录。
