# brushbot.experiments

实验编排、采集、记录、服务与标定辅助。不依赖 GUI；真机适配器只在执行入口按需加载。

- `engine.py`、`trajectory.py`、`acquisition.py`、`recording.py`：实验状态机、轨迹、样本 hub 和 run 记录。
- `adapter.py`、`fake.py`：真机与合成实验装置；`service.py`、`ipc.py` 提供线程服务和本地 IPC。
- `cartesian_return.py`、`strokeplan_execution.py`、`strokeplan_entry.py`、`strokeplan_feedback.py`、`strokeplan_pi_feedback.py`：实验执行和反馈形态。
- 标定与专项实验：`calibration.py`、`z_identification.py`、`four_direction_sweep.py`、`feedforward_calibration_validation.py`、`contact_entry_test.py`、`strokeplan_character.py`。
- `config.py`：实验规格与安装参数校验。

常用脚本入口在 [`scripts/calibration/`](../../../scripts/README.md#分类目录)、
[`scripts/run_strokeplan_experiment.py`](../../../scripts/run_strokeplan_experiment.py) 和
[`scripts/run_strokeplan_trial.py`](../../../scripts/run_strokeplan_trial.py)；测试位于
`tests/experiments/` 与 `tests/scripts/`。
