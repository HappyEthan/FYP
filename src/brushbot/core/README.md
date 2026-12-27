# brushbot.core

公共基础层，不导入 GUI、机器人硬件或实验引擎。

- `config.py`：各实验共享的数值常量与工作点。
- `types.py`：机械臂状态与命令数据结构。
- `filter.py`：EMA、Butterworth、One Euro 等实时滤波器和控制滤波工厂。
- `platform_support.py`：Windows/POSIX 路径、临时目录、默认串口和适配器根目录。
- `local_ipc.py`：跨平台本地 IPC（POSIX socket / Windows loopback TCP）。
