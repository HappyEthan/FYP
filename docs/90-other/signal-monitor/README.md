---
project: other
status: active
---

# Signal Monitor（旧磁信号监视器）

> 本目录保存原 **Monitor + Filter** 的文档，不是当前 [Monitor 数采平台](../../04-monitor/README.md)。旧软件仍位于 `src/brushbot/monitor/`，可用 `python -m brushbot.monitor` 或 [scripts/run_signal_monitor.py](../../../scripts/run_signal_monitor.py) 启动；展示工作站已独立到 [90-other/exhibition](../exhibition/README.md)。

前期软件基础已完成。这里记录信号观测、录制和历史的滤波比较；当前实验的正式滤波／统计口径仍待确定。

完整阶段关系见[根计划](../../../plan.md)。先读下面的主题文件；历史材料集中在 `archive/`，按记录日期解释。

## 主题文件

| 文档 | 内容 |
|---|---|
| [Exhibition Monitor／展示工作站](../exhibition/README.md) | 桌面展示工作站与人工页原型的合并设计。 |
| [Signal Monitor 使用与边界](signal-monitor.md) | 旧 `brushbot.monitor` 的信号监视与录制，以及可选实验／返回面板的接入边界。 |

## 历史资料

| 文档 | 内容 |
|---|---|
| [filter-history.md](archive/filter-history.md) | 滤波器原理、选型设计和早期验收记录。 |
| [monitor-history.md](archive/monitor-history.md) | 早期信号源、滤波界面、工作台与审查记录。 |

## 维护方式

本部分采用一个总 README 与按主题命名的 Markdown 文件；同主题继续修订原文件。只有确需追溯的旧设计或结果才进入 `archive/`，不再为单篇文档建立多层目录。
