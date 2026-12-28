# 脚本入口与分类

所有脚本从仓库根目录运行。`scripts/` 及其子目录按命名空间包导入，
例如测试可用 `from scripts.calibration import run_z_identification`。
默认离线、需要硬件的脚本会在各自的 `--help` 或文档中说明确认步骤。

## 常用入口（保留在 `scripts/` 根目录）

| 脚本 | 用途 |
|---|---|
| `run_monitor.py` | 启动新的 Monitor（模块化主实现） |
| `run_signal_monitor.py` | 启动旧信号监视器（Signal Monitor） |
| `clamp_brush.py` | 人工确认后只控制夹爪开口 |
| `return_to_origin.py` | 安全回固定笛卡尔原点 |
| `run_strokeplan_experiment.py` | 执行单个 StrokePlan 并录制磁数据与执行日志 |
| `run_strokeplan_trial.py` | 在文件顶部选择实验的统一实验入口 |
| `run_feedforward_strokeplan.py` | V3 目标与前馈编译/执行入口（默认离线） |
| `generate_strokeplan.py` | 生成合成 V3 目标 |
| `generate_strokeplan_from_json.py` | 从可编辑 JSON 配方生成 V3 目标 |
| `stroke_templates.py` | 模板准备、浏览、适配与组合 |
| `extract_character_xy.py` | 从整字图像提取 XY 几何 |
| `compare_strokeplan_xy.py` | 比较图像参考与 V3 计划 XY |
| `check_docs_layout.py` | 检查文档目录布局与元信息 |

## 分类目录

- `analysis/`：离线分析、比较、绘图和回放。
  `analyze_calligraphy_run.py`、`analyze_deltab.py`、`analyze_experiment_scan.py`、
  `analyze_z_identification.py`、`compare_calligraphy_runs.py`、`compare_filters.py`、
  `make_replay.py`、`merge_ladder_runs.py`、`plot_combined_ladders.py`、
  `plot_strokeplan_tracking.py`、`shadow_replay_strokeplan_feedback.py`、
  `split_ladder_run.py`
- `calibration/`：标定、辨识、接触测试和测量执行。
  `build_feedforward_table.py`、`run_contact_entry_test.py`、
  `run_feedforward_calibration_validation.py`、`run_four_direction_sweep.py`、
  `run_ladder_experiment.py`、`run_z_identification.py`
- `planning/`：目标/模板生成与只读预览。
  `generate_character_xy_examples.py`、`generate_strokeplan_suite.py`、
  `preview_strokeplan.py`
- `operations/`：日常 run 整理、实验回位、原始采集工具。
  `organize_runs.py`、`return_experiment_start.py`、`record_delta_b.py`
- `legacy/`：旧 V2/旧装配流程入口，仍保留供历史复现。
  `execute_strokeplan.py`、`generate_measured_strokeplan.py`、
  `generate_slow_press_plan.py`、`record_hanzi_openloop.py`
- `archive/brush2_202609/`：2026-09 brush2 历史实验脚本，冻结归档。
- `run_strokeplan_trial.py` 与 `examples/legacy/write_air.py` 等历史操作请结合对应项目文档阅读。

Monitor 的常用源码启动入口是 `scripts/run_monitor.py`；它需要安装
[apps/penscope/requirements.txt](../apps/penscope/requirements.txt) 所属依赖的 Python 环境
（例如仓库的 `.venv-pen-monitor`）。单文件发布版、打包脚本和 macOS 启动器仍位于
[`apps/penscope/`](../apps/penscope/README.md)；旧 Signal Monitor 可用
`scripts/run_signal_monitor.py` 或 `python -m brushbot.monitor` 启动。
各实验的理论边界、使用条件和原始记录请以 `docs/` 与对应 README 为准。
