# PenScope · 11 × 40 mm 笔杆板 USB 固件

本目录配套 [PenScope 桌面端](../../src/brushbot/pen_monitor/README.md)。交接的笔若能在界面看到三个传感器均正常，直接使用即可。下文用于需要重新编译或换板的情况。

## 硬件和采样

| 器件 | 总线与 GPIO | 配置 |
| --- | --- | --- |
| 笔头 MLX90393 | Wire，SDA 1、SCL 2 | 上电扫描，优先 `0x0C`，20 / 50 / 100 / 200 / 333 Hz |
| 板载 MLX90393 | Wire1，SDA 6、SCL 7 | `0x10`，目标最高 50 Hz |
| LSM6DSOX | SPI，CS 10、MOSI 11、SCK 12、MISO 13 | 芯片 104 Hz，读取约 100 Hz，±4 g、±500 °/s |

两颗霍尔分别使用独立 I²C 总线。当前固件按地址管理传感器槽位，板载占用 `0x10`，更换笔头时避免与其同址。磁场采用单次测量模式，HALLCONF 0xC、OSR 0、FILTER 2，关闭 TCMP_EN，不写传感器 NVRAM。

## 编译和烧录

1. 在 Arduino IDE 的开发板管理器中安装 **esp32 by Espressif Systems 3.3.10**。如缺少索引，在附加开发板管理器网址中添加 `https://espressif.github.io/arduino-esp32/package_esp32_index.json`。
2. 在库管理器安装 **Adafruit MLX90393 2.0.5** 及依赖。编译环境使用 Adafruit BusIO 1.17.4 和 Adafruit Unified Sensor 1.1.15。IMU 驱动已随本目录提供。
3. 打开 [pen_strip_teammate.ino](pen_strip_teammate.ino)，保留同目录的 [frame_guard.h](frame_guard.h)、[lsm6dsox.h](lsm6dsox.h)、[serial_commands.h](serial_commands.h)。
4. 选择 **ESP32S3 Dev Module**，USB Mode 选 **Hardware CDC and JTAG**，USB CDC On Boot 选 **Enabled**，Flash Size 选 **8 MB**，Partition Scheme 选 **8M with spiffs** 对应的 `default_8MB`，PSRAM 选 **Disabled**。下方命令给出完整编译选项。
5. 先验证编译。仅在需要重刷时，断开 PenScope、关闭其他串口程序，SW1 选 USB，接上数据线，选择实际串口并上传。若无法进入下载模式，按住 BOOT，按一下 RESET，再松开 BOOT，刷新并重新选择串口。
6. 上传完成后确保笔头已接好，按一下 RESET。回到 PenScope 重新选择串口，确认笔头、板载磁传感器、IMU 均正常，采样和接收接近 100 Hz。若只有 `init failed`，先检查笔头接口。

已安装上述核心和库、且 `arduino-cli` 在 PATH 中时，也可在仓库根目录执行以下命令。第一条只编译，第二条会覆盖板上程序。上传前将示例 `COM5` 换成 `arduino-cli board list` 列出的实际端口，macOS 通常为 `/dev/cu.usbmodem…`。

```sh
arduino-cli compile --fqbn esp32:esp32:esp32s3:USBMode=hwcdc,CDCOnBoot=cdc,FlashSize=8M,PartitionScheme=default_8MB,PSRAM=disabled --output-dir tmp/pen_strip_binary firmware/pen_strip_teammate
arduino-cli upload --port COM5 --fqbn esp32:esp32:esp32s3:USBMode=hwcdc,CDCOnBoot=cdc,FlashSize=8M,PartitionScheme=default_8MB,PSRAM=disabled --input-dir tmp/pen_strip_binary firmware/pen_strip_teammate
```

## 串口协议

原生 USB CDC，串口参数 115200。固件上电初始目标为 333 Hz，PenScope 每次连接时主动请求 100 Hz。手动调试时发送 `r100` 加单个 LF 换行，收到 `# RATE 100` 即已接受。可用频率见上表。另支持 `IMU?`、`IMU ON`、`IMU OFF` 和 `REBOOT`。

每行一帧。PenScope 提取以下 21 列快照，保存为无表头 CSV。读取原始串口时还会看到兼容旧版的四列笔头流、`# sensor`、`# imu`、状态消息和 `READY`，请按列数和内容区分。

```text
seq,t_us,pen_ok,pen_bx,pen_by,pen_bz,board_ok,board_bx,board_by,board_bz,imu_ok,ax,ay,az,gx,gy,gz,pen_errors,board_errors,imu_errors,imu_t_us
```

| 列号 | 含义 |
| --- | --- |
| 1–2 | 递增序号和设备端快照时刻，单位 µs |
| 3–6、7–10 | 笔头、板载霍尔各自的有效位和 XYZ 原始磁场，单位 µT |
| 11–17 | IMU 有效位、XYZ 加速度（g）、XYZ 角速度（°/s） |
| 18–20 | 笔头、板载霍尔、IMU 的累计读取错误数 |
| 21 | IMU 自己的读取时刻，单位 µs。做姿态积分时跳过重复时间戳 |

有效位 1 表示可用，0 表示应跳过该传感器。固件启动本轮磁场转换后，在等待期间输出上轮磁场值并读取 IMU，因此磁场有约一帧延迟。板载磁场和 IMU 在相邻快照中可能重复。分析时请区分快照频率与各器件的独立采样频率，三者没有硬件同步。时间戳使用 32 位微秒计数，长时间采集需留意回绕。

## 代码来源

基于队友在 `windows-adapted` 分支的 [fixed90 版本](https://github.com/HappyEthan/FYP/tree/a7736fae945416fc14bbf3a11c28a19b889c59e1/firmware/esp32s3_pico1_mlx90393_lsm6dsox_monitor_fixed90)。保留多地址初始化、预热、FrameGuard 异常帧复读和故障恢复，针对长条板加入双 I²C、SPI IMU、可选频率及 PenScope 快照。
