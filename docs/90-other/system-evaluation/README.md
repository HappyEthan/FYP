---
project: other
status: active
---

# System Evaluation（跨板块评价与实验索引）

> 本页位于 `90-other/`，是论文研究任务和实验证据的跨板块入口，不单独构成主板块。A/B 方案在 [signal-research](../signal-research/)，C 任务方案在 [03-strokeplan/evaluation](../../03-strokeplan/evaluation/)，研究阅读可用[研究问题导航](research-navigation.md)。

正式系统评价仍以纯前馈、无容差反馈、有容差反馈三组对照为主；过程表征、完整分类和参考曲线应用分别维护自己的实验协议，不把它们混成一项总分。

完整阶段关系见[根计划](../../../plan.md)。下面的 A/B/C/D 入口是研究阅读视图；实验记录按记录日期解释。

实验结果集中维护在[实验总览](实验清单.md)，生成方法与正式评价设计继续独立保留。按论文研究问题阅读时，使用下面的 A/B/C/D 入口；按工程实现阅读时，回到对应板块 README。

## 研究任务入口

| 入口 | 研究问题 | 方案与依赖 | 结论边界 |
|---|---|---|---|
| **A · 过程表征** | 横、竖的幅值曲线是否呈现预定义的阶段性下压调制；横折的方向曲线是否呈现转折过渡？ | [磁响应笔法操作分析方案](../signal-research/磁响应笔法操作分析方案.md)；依赖采集协议、阶段边界和有效区间 | 只支持所测笔画、装配和条件下的过程观察；不直接等同于绝对压力或笔锋角度 |
| **B · 完整笔画分类** | 时间归一化的完整磁响应曲线能否区分七类笔画？ | [磁响应曲线笔画分类方案](../signal-research/磁响应曲线笔画分类方案.md)；依赖运行级划分、预处理版本和独立测试 | 支持类别与条件范围内的曲线可区分性；不解释为自动恢复局部笔法 |
| **C · 书写参考应用** | 采集曲线能否经必要处理组装为 StrokePlan，并被执行或再次复用？ | [多笔画拆分实验计划](../../03-strokeplan/evaluation/multi-stroke-experiment-plan.md)、[StrokePlan 前置工作](../../03-strokeplan/evaluation/StrokePlan前置工作梳理.md)；依赖 Robot Control、Monitor 与笔画模板库 | 以执行记录、目标/实测曲线和同次成品界定应用可行性；少量实例不证明通用库 |
| **D · 结果与证据** | 每条主张对应哪些运行、指标、对照和失败记录？ | [实验总览](实验清单.md)、[评价设计](evaluation-design.md)、[XY 离线比较](../../03-strokeplan/evaluation/xy-offline-comparison.md) | 统一追溯口径；`completed` 只表示流程结束，不等于效果达标 |

## 主题文件

| 文档 | 内容 |
|---|---|
| [磁响应笔法操作分析方案](../signal-research/磁响应笔法操作分析方案.md) | A 任务的阶段窗口、幅值/方向曲线、阶段指标和结论边界。 |
| [磁响应曲线笔画分类方案](../signal-research/磁响应曲线笔画分类方案.md) | B 任务的七类标签、切割、预处理、SVC 比较、分组评价和鲁棒性对照。 |
| [multi-stroke-experiment-plan.md](../../03-strokeplan/evaluation/multi-stroke-experiment-plan.md) | C 任务的 brush2 五档磁响应与宽度意图对照、阶段表和候选曲线；正式参数仍待定。 |
| [StrokePlan前置工作梳理.md](../../03-strokeplan/evaluation/StrokePlan前置工作梳理.md) | C 任务的前馈适用范围、参考笔画、经验目标曲线和生成路线边界。 |
| [实验总览与脚本索引](实验清单.md) | D 任务的历史运行入口：21 组、196 次运行的用途、脚本、条件、结果和证据链接。 |
| [evaluation-design.md](evaluation-design.md) | D 任务的评价范围、输入输出、阶段验证和待定问题。 |
| [xy-offline-comparison.md](../../03-strokeplan/evaluation/xy-offline-comparison.md) | D 任务的单笔图片参考路径、StrokePlan XY 对照、误差指标与离线比较工具。 |

## 维护方式

本页保持为跨板块评价与实验索引；A/B/C 的专门方案留在各自目录，实验总览按记录日期解释。确需追溯的结果由各板块 `archive/` 保存。
