---
project: 01-hardware
status: active
---

# 01 · Hardware（硬件与固件）

本板块保存笔杆板和其他实验平台的硬件、接线、烧录与固件文档；工程代码仍位于 [`hardware/`](../../hardware/README.md) 和 [`firmware/`](../../firmware/README.md)。当前笔杆板为 11 × 40 mm 四层板，历史圆板保留在代码仓库的 `archive/hardware/`。

## 当前入口

| 入口 | 内容 |
|---|---|
| [ESP32-S3-PICO-1 + MLX90393 + LSM6DSOX 实验采集固件](firmware/esp32-s3-pico1-firmware.md) | 原生 USB 采集固件的接线、编译、烧录和串口输出。 |
| [当前笔杆传感板工程](../../hardware/pen_sensor_strip_v1/README.md) | 长条板原理图、PCB、接口、供电和制造输出。 |
| [XZ 电机与触觉磁场采集平台](../../hardware/xz-control/README.md) | Linux 平台的点动、动作流程和原始/校正磁场记录。 |
| [长条板 USB 固件](../../firmware/pen_strip_teammate/README.md) | 当前笔杆板的 ESP32-S3 固件与 21 列快照协议。 |
| [固件目录说明](../../firmware/README.md) | 当前与历史固件的清单、编译和烧录说明。 |

## 板块边界

本板块负责硬件、固件、接线、烧录和板级验证记录。采集流程、数据验证和 Monitor 操作归 [04 Monitor](../04-monitor/README.md)，机械臂执行归 [02 Robot Control](../02-robot-control/README.md)。
