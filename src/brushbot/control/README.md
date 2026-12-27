# brushbot.control

机械臂执行与控制基础设施。

- `runtime.py`：时钟、触觉执行器、回放传感器和接线容器。
- `controller.py`：开环路径执行。
- `z_control.py`：Z 轴磁响应标定与反馈控制。
- `gripper.py`：DH AG-160-95 夹爪命令层。
- `run.py`：最小闭环运行帮助器。
- `backends/`：仿真、假设备、华沿 Elfin 适配器和厂商 CPS 协议实现。

真机运行必须结合现场安装配置、确认步骤和执行门禁；这些模块自身不代替实验入口。
