# 机械臂与夹爪示例

这些文件用于直接观察机械臂、夹爪和协议行为，不是自动化测试或生产入口。

| 目录 | 文件 | 用途 |
|---|---|---|
| `diagnostics/` | `read_state.py`、`bench_hrif.py`、`gripper_probe.py` | 状态读取、HRIF 往返延迟和夹爪协议排查 |
| `hardware/` | `gripper_test.py`、`move_test.py`、`servo_scan.py` | 夹爪动作、首次小幅动臂和伺服周期扫描 |
| `legacy/` | `write_air.py` | 旧装配参数下的开环纸上写字脚本；实际会落纸并控制机械臂 |

运行前确认机械臂、夹爪和现场安全条件；涉及运动的示例都需要人工确认。
