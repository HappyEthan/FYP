# FYP 项目文档导航

文档按当前工作主线分为四个板块；跨板块、暂缓和已退出主线的资料统一放在 `90-other/`。同一主题只保留一份正文。研究阅读入口见[研究问题导航](90-other/system-evaluation/research-navigation.md)，完整研究路线见[根计划](../plan.md)。

## 命名约定

- **Monitor**：当前毛笔数采平台。自 2026-12-28 文档重组起，文档用 Monitor 指代该平台；原 **PenScope** 作为代码历史名称保留在目录、包和发布脚本中。
- **Signal Monitor**：早期磁信号监视器（原 Monitor + Filter），对应 `src/brushbot/monitor/`；文档已移入 [90-other/signal-monitor](90-other/signal-monitor/README.md)。不要再把旧工具简称为 Monitor。
- **Exhibition Monitor / 展示工作站**：原桌面展示与人工页支线，文档在 [90-other/exhibition](90-other/exhibition/README.md)，也不是当前 Monitor。

代码目录 `apps/penscope/`、包 `brushbot.pen_monitor` 和单文件脚本名仍沿用 PenScope；代码改名不在本轮 docs 重组的范围内。

## 四个板块

| 板块 | 入口 | 范围 |
|---|---|---|
| **01 · Hardware（硬件与固件）** | [01-hardware](01-hardware/README.md) | 笔杆板、XZ 平台、接线、烧录和固件说明 |
| **02 · Robot Control（机械臂控制）** | [02-robot-control](02-robot-control/README.md) | 机械臂与夹爪、开环控制、StrokePlan 执行、MuJoCo 仿真 |
| **03 · StrokePlan** | [03-strokeplan](03-strokeplan/README.md) | 计划契约、笔画模板库、图像到计划基线和相关应用评价 |
| **04 · Monitor（数采平台）** | [04-monitor](04-monitor/README.md) | 当前主线：相机白点、IMU、磁传感采集与显示、记录和验证 |

当前集成主线是 **Monitor 数采平台**。运行与使用说明从 [apps/penscope/README.md](../apps/penscope/README.md) 和 [分模块实现指南](../src/brushbot/pen_monitor/README.md) 进入。

## 暂存与跨板块

[90-other](90-other/README.md) 保存 Signal Monitor、展示工作站、暂缓的 Transformer、A/B 磁响应研究、系统评价与实验索引，以及本轮文档重组记录。它由 Git 跟踪，但不等同于四个主板块。

## 本地资料与维护规则

- `docs/其他/`：仅本地的研究原文、跨项目架构、决策和历史，不进入 Git。
- `docs/assets/`：资源按所有者保存；合法所有者目录为四个板块和 `other`。Markdown 不放入资源目录。
- `docs/tmp/`：未定归属的临时入口，任务结束前必须清空。
- 新 Markdown 放入对应板块或 `90-other/`，并填写与目录一致的 YAML 元信息；归属不明时先放 `docs/tmp/`。
- 每次新增或移动文档后运行 `python scripts/check_docs_layout.py`。本地政策见[文档归类规范](其他/policy/document-policy.md)。

Git 跟踪本页、四个板块和 `90-other/`；`docs/其他/`、`docs/assets/` 和 `docs/tmp/` 保留在本地。

## 代码与入口导航

- [仓库结构总览](../README.md#仓库结构)
- [brushbot 源码包](../src/brushbot/README.md)
- [Monitor 启动脚本（scripts/run_monitor.py）](../scripts/run_monitor.py)
- [Monitor 单文件发布版与启动器](../apps/penscope/README.md)
- [分模块实现（brushbot.pen_monitor）](../src/brushbot/pen_monitor/README.md)
- [脚本分类与常用入口](../scripts/README.md)
- [测试分类](../tests/README.md)
- [固件目录](../firmware/README.md)与[硬件目录](../hardware/README.md)
