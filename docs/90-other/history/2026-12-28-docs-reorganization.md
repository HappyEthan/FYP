---
project: other
status: stable
---

# 2026-12-28 四板块 Docs 重组记录

本轮把原来的八个项目目录重组为四个主线板块，旧工具、暂缓研究和跨板块评价移入 `90-other/`。当前导航见 [docs/README.md](../../README.md)。

## 主要目录映射

| 原位置 | 新位置 |
|---|---|
| `docs/01-monitor-filter/` | `docs/90-other/signal-monitor/`；`exhibition-monitor.md` 移到 `docs/90-other/exhibition/README.md` |
| `docs/02-strokeplan/` | `docs/03-strokeplan/` |
| `docs/03-transformer/` | `docs/90-other/transformer/`（暂缓） |
| `docs/04-robot-control/` | `docs/02-robot-control/` |
| `docs/05-data-acquisition/` | `README.md` → `docs/04-monitor/archive/legacy-data-acquisition.md`；PICO 固件 → `docs/01-hardware/firmware/`；验证 → `docs/04-monitor/validation.md`；历史与验收数据 → `docs/04-monitor/archive/` |
| `docs/06-mujoco-simulation-platform/` | `docs/02-robot-control/simulation/` |
| `docs/07-image-to-strokeplan-baseline/` | `docs/03-strokeplan/stroke-library/` |
| `docs/08-system-evaluation/` | `docs/03-strokeplan/evaluation/`（C 任务）、`docs/90-other/signal-research/`（A/B 任务）、`docs/90-other/system-evaluation/`（评价与实验索引） |
| `apps/penscope/docs/` | `docs/04-monitor/design/`、`docs/04-monitor/archive/project-review.md` |

## 命名

- 当前毛笔数采平台在文档中称 **Monitor**；原 PenScope 继续作为代码目录、包和单文件脚本的历史名称，代码改名另行处理。
- 原 Monitor + Filter 改称 **Signal Monitor**；展示工作站保留 **Exhibition Monitor** 名称。两者都不是当前 Monitor。
- Transformer 研究暂缓，内容保留在 `docs/90-other/transformer/`。

## 资源与工具

- 资源目录随所有者迁移：旧 `02` 与 `07` 资源归 `03-strokeplan`，旧 `04` 与 `06` 资源归 `02-robot-control`，旧 `01` 资源归 `assets/other/signal-monitor`，旧 `08` 资源归 `assets/other/signal-research`。
- `.gitignore` 改为跟踪四个板块、`90-other/` 和总导航。
- `scripts/check_docs_layout.py` 的合法顶层、项目列表与 `90-other` 的 `project: other` 规则已更新，测试同步修改。
- 迁移后的相对链接按新旧路径映射更新；`docs/其他/` 保持本地，其中到正式 docs 的链接也同步修复。
