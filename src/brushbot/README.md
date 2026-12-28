# brushbot 源码入口

本目录包含触觉毛笔机器人的公共基础、笔画计划、控制、实验、仿真和展示代码。
完整研究路线见仓库根目录 [`plan.md`](../../plan.md)；各项目边界见
[`docs/README.md`](../../docs/README.md)。

## 包结构

| 包 | 职责 |
|---|---|
| `core/` | 公共基础：配置、类型、滤波、平台辅助、进程间通信 |
| `planning/` | StrokePlan V3 与 V2 兼容契约、编译、前馈、图像/字形几何、模板、XY 比较、书法路径 |
| `control/` | 机械臂接口、运行时、Z 控制、夹爪、开环控制和厂商通信 |
| `experiments/` | 实验引擎、采集、记录、服务、标定和数据分析 |
| `simulation/` | 闭环仿真、MuJoCo 触觉模型和机器人模型资产 |
| `monitor/` | 旧磁信号监视器（Signal Monitor）桌面应用 |
| `pen_monitor/` | Monitor（原 PenScope）分模块主实现 |
| `exhibition/`、`exhibition_monitor/` | 展示工作站服务与客户端 |
| `legacy/` | 旧 V2 演示管线与旧示例；新入口不依赖它 |

`planning/` 中 `target_strokeplan.py` 是当前 V3 目标契约，`strokeplan.py` 是仍被
历史实验和兼容测试使用的 V2 契约。`simulation/tactile/` 的合成磁信号是模型结果，
不能替代实测装配标定；`simulation/assets/elfin5/` 是机器人模型资产。

## 使用

在仓库根目录安装后，业务代码通过包路径导入，例如：

```python
from brushbot.planning.target_strokeplan import StrokePlan
from brushbot.control.runtime import RealClock
```

新 Monitor 可用 `python scripts/run_monitor.py` 启动，旧 Signal Monitor 可用
`python scripts/run_signal_monitor.py` 或 `python -m brushbot.monitor` 启动；也可直接使用
`python -m brushbot.pen_monitor` 等模块入口。
所有实验脚本入口的索引见 [`scripts/README.md`](../../scripts/README.md)，测试说明见
[`tests/README.md`](../../tests/README.md)。
