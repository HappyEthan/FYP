# FYP · 触觉毛笔与书写机器人

本仓库包含触觉毛笔的传感硬件、采集工具及书写机器人相关代码。当前硬件入口已更新为 **11 × 40 mm 四层笔杆传感板**；圆形板和早期双层方案保留为历史资料。

## 仓库结构

| 路径 | 内容 |
|---|---|
| [`apps/penscope/`](apps/penscope/README.md) | Monitor（原 PenScope）单文件发布版、启动器与打包脚本 |
| [`src/brushbot/`](src/brushbot/README.md) | 分模块主实现：`core/`、`planning/`、`control/`、`experiments/`、`simulation/`、桌面与展示应用 |
| [`scripts/`](scripts/README.md) | 按分析、标定、计划、操作、历史和分析工具分类的脚本入口 |
| [`tests/`](tests/README.md) | 按领域、脚本类别、GUI、浏览器和固件分组的测试 |
| [`firmware/`](firmware/README.md) | 当前笔杆板/USB 固件与历史固件 |
| [`hardware/`](hardware/README.md) | 当前板卡与实验平台；历史圆板在 `archive/hardware/` |
| [`docs/`](docs/README.md) | 四个板块的文档导航；跨板块与暂缓资料在 `90-other/` |
| `configs/` | 版本化的实验模板、安装模板和笔画模板 |
| `runs/`、`outputs/`、`recordings/`、`data/` | 本机采集与生成数据，不进入 Git |

> 文档中的 **Monitor** 指当前毛笔数采平台；早期磁信号监视器称 **Signal Monitor**。代码目录和单文件脚本仍保留 PenScope 名称。

## Monitor（原 PenScope）0.18.4 · 触觉毛笔交接

**拿到笔后先看 [Windows / macOS 安装与第一次试笔](src/brushbot/pen_monitor/README.md)。** 已有配套固件时无需重刷。将 SW1 拨到 USB，用数据线连接，确认三个传感器正常后悬空归零。连接默认 100 Hz，只做预览，按 **开始采集** 才保存数据。

- [分模块主实现](src/brushbot/pen_monitor/)提供三轴曲线、笔锋罗盘、IMU 整笔姿态和纸面挤压预览。换电脑时按指南重新做三姿态标定，地磁补偿参数保存在本机。
- [单文件发布版与启动器](apps/penscope/README.md)：`apps/penscope/` 保存可直接运行的 Python 单文件版、桌面启动器与打包脚本；依赖见 [Monitor 依赖](apps/penscope/requirements.txt)。
- [长条板 USB 固件](firmware/pen_strip_teammate/README.md)包含 ESP32-S3 引脚、编译烧录步骤和 21 列数据格式。
- [离线测试](tests/pen_monitor/test_pen_monitor.py)覆盖数据解析、校准、断流、记录和显示。个人采集数据、设备标定和应用构建产物留在本机。

## 当前笔杆板 · 2026-11-05

- [详细信息与操作指南](hardware/pen_sensor_strip_v1/README.md)：器件、接口、GPIO、USB/BAT 供电、接线、烧录、传感器和 BLE 使用。
- [工程交接与检查范围](hardware/pen_sensor_strip_v1/CAD_HANDOFF.md)：正式原理图、PCB、网表、保存重开与检查证据。
- [工程审核包](hardware/pen_sensor_strip_v1/deliverables/pen_sensor_11x40_4layer_VSYS_review_20261105.zip)：当前 PCB、原理图、Gerber、指南与检查记录。
- [含阻抗资料的送审包](hardware/pen_sensor_strip_v1/manufacturing/Gerber_11x40_4layer_VSYS_20261105_with_impedance.zip)：含参数、位置图，原制造文件未改。
- [Gerber 与钻孔文件](hardware/pen_sensor_strip_v1/manufacturing/Gerber_11x40_4layer_VSYS_20261105.zip)：可单独下载的最新四层制造审核输出。

当前设计采用 ESP32-S3-PICO-1-N8R8、板载 MLX90393、LSM6DSOX 和外接笔头 MLX90393。两颗磁传感器各用一路 I²C，IMU 使用四线 SPI。USB-C 位于笔尾，电池焊盘同端，笔头接口位于另一端。

SW1 强制选择 USB 或电池供电。所选电源接入即上电，缺失时不自动回退。板上不充电，SW1 只切换电源。本分支提供 USB 通信，BLE 演示固件尚未实现。

2026-11-05 正式 PCB 已将 U5 旁 VSYS 短颈改为 0.40 mm，并采用平滑渐变接入焊盘；此前 USB 孔避让和电池 GND 丝印调整均保留。原工程保存重开后 DRC 0、27/27 网络连通，新 Gerber 连通检查通过。以上是制板前的验证记录。实物 USB 采集及校准请按上方 Monitor（原 PenScope）指南操作。

![当前 Gerber 正反面 CAM 预览](hardware/pen_sensor_strip_v1/verification/20261105_vsys/PCB_Gerber_top_bottom.png)

## 其他项目入口

- [XZ 电机与触觉磁场采集工作台](hardware/xz-control/README.md)：Linux 键盘/鼠标点动、动作流程、空载基线校准和原始/校正磁场记录。采集数据保留在本地。
- [固件目录说明](firmware/README.md)：当前与历史固件清单。
- [旧单 MLX90393 固件](firmware/legacy/mlx90393_sensor/mlx90393_sensor.ino)：旧硬件迁移参考，不是当前笔杆板的完整固件。
- [Windows 环境与首次试笔](WINDOWS_SETUP.md)。
- [研究文档导航](docs/README.md)。
- [MuJoCo 仿真文档](docs/02-robot-control/simulation/README.md)。
- [机器人代码说明](src/brushbot/README.md)。
- [圆板历史入口](archive/hardware/round_sensor_v0/README.md)。

原有项目计划和实验记录按其记录日期阅读；当前笔杆板的接线、供电及验收状态以本页链接的长条板工程为准。
