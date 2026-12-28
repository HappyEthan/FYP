# Monitor（原 PenScope） · Windows 三维监测与触觉毛笔使用指南

> 文档主线称该平台为 Monitor；包名、目录、源码和单文件脚本名仍暂用 PenScope。板块文档见 [Monitor 数采平台](../../../docs/04-monitor/README.md)。

## Windows 三维监测

按下方说明安装依赖后，运行 `python apps/penscope/launchers/pen_monitor_app.py` 即可在 Windows 进入三维界面。默认使用模拟数据，无需接笔，也不会占用串口或写入采集文件。打开打包版 EXE 的效果相同。添加 `--classic` 可切回 0.18.4 版界面。其他平台默认保持原界面，用 `--demo` 可打开新版模拟界面。

| 操作 | 用法 |
|---|---|
| 模拟演示 | 底栏选择连续运笔、垂直提按或悬空转笔。可暂停、拖动进度、循环播放或切换 0.25 至 2 倍速。每组 16 秒，100 Hz，起点前预填 6 秒曲线。 |
| 观察笔锋 | 鼠标拖动旋转相机，滚轮缩放，双击复位。也可选择斜视、正视或俯视。放大图复用整笔的三维笔毛截面，随弯曲和接触变化。 |
| USB 实时 | 选择串口并连接，在「校准设置」中进行悬空归零、三姿态标定、IMU 校准或方向对准。切换到 USB 时清除模拟基线。可用 `--usb` 打开连接页，或用 `--port COM5` 直接连接指定端口。 |
| 文件回放 | 打开 PenScope 原始 CSV，支持 20 或 21 列。回放不会自动套用 JSONL 中的标定事件。需要形变预览时，在空载片段开始处以正常速度重新归零。跳转后会从最近 6 秒重建姿态，航向参考可能改变。 |
| 快捷键 | 空格播放或暂停，F11 进入或退出全屏，Esc 退出全屏。 |

右侧依次显示笔头与板载三轴磁场、IMU 加速度与角速度。数字是原始值，曲线分别减去各轴在当前时间窗内的均值，每组共用纵向比例。下方 ΔB 才是归零或补偿后的磁场变化。偏转方向采用笔头坐标系，接近零时不显示方向。倾角以笔尖朝下的竖直方向为零。Yaw 为相对航向，可能漂移。

挤压百分比是与显示量程相关的相对指示，不能换算为牛顿。笔杆在纸面上的位置固定。模拟模式按动作节奏演示提笔高度，硬件模式仅区分接触和悬空，未测量真实高度或纸面 XY 轨迹。三组演示由数学模型生成，不属于实测数据。

运行 `python -m pytest -q -o pythonpath=src tests/pen_monitor/test_pen_monitor.py tests/pen_monitor/test_pen_studio.py` 可验证原有功能和新版窗口。以下保留 0.18.4 的安装、接线和校准说明，其中罗盘和复位按钮的描述对应原版布局。

适用于 11 × 40 mm 四层笔杆板和双 MLX90393、LSM6DSOX 组合。电脑通过 USB 读数。**拿到已经烧好固件的笔，直接安装桌面端即可。** 仅在换板或需要恢复固件时参阅[编译、烧录及串口协议](../../../firmware/pen_strip_teammate/README.md)。

## 首次安装

准备 Git 和 64 位 Python 3.13。下面的命令只取 PenScope 所需的源码及测试目录，省去大型硬件文件。已有本分支完整副本时，直接在仓库根目录执行对应系统的安装命令。

```sh
git clone --depth 1 --single-branch --branch refactor/project-structure --filter=blob:none --sparse https://github.com/HappyEthan/FYP.git FYP-PenScope
cd FYP-PenScope
git sparse-checkout set src/brushbot/pen_monitor src/brushbot/simulation/tactile apps/penscope firmware/pen_strip_teammate scripts tests
```

**Windows · PowerShell**

```powershell
py -3.13 -m venv .venv-pen-monitor
.\.venv-pen-monitor\Scripts\python.exe -m pip install -r apps/penscope/requirements.txt
.\.venv-pen-monitor\Scripts\python.exe apps\penscope\launchers\pen_monitor_app.py
```

**macOS · 终端**

```sh
python3.13 -m venv .venv-pen-monitor
.venv-pen-monitor/bin/python -m pip install -r apps/penscope/requirements.txt
.venv-pen-monitor/bin/python apps/penscope/launchers/pen_monitor_app.py
```

以后只需在仓库根目录运行最后一行。macOS 也可以双击 [启动笔杆监控.command](../../../apps/penscope/launchers/启动笔杆监控.command)。此安装不需要机器人仿真依赖、Arduino IDE 或预先打包的应用。

## 第一次试笔

1. **接线。** 确认笔头已接好，SW1 拨到 **USB**，用支持数据传输的 USB-C 线连接电脑。开关只选电源，本版固件通过 USB 通信。
2. **连接。** 关闭 Arduino 串口监视器等占用串口的软件。点击 **刷新**，选择插入后出现的 `COM…` 或 `/dev/cu.usbmodem…`，点击 **连接**。等待 **笔头、板载磁传感器、IMU** 均显示 **正常**。界面默认 100 Hz，处于「仅预览」。
3. **归零。** 笔尖悬空，点击一次 **Recalibration · 笔头归零**，保持不动约两秒，看到绿色成功提示后再落笔。若要改善转笔时的空载漂移，先做下方三姿态标定。手动归零只影响本次连接。
4. **试写。** 轻压再松开。三轴曲线和罗盘应有响应，笔锋在纸面上弯曲或压缩，松手后回弹。转动笔杆时观察整笔姿态和罗盘刻度。模型只演示接触和相对挤压，纸面不留墨迹，百分比不能直接换算为牛顿。
5. **保存。** 点击 **开始采集**，试写几秒，点击 **停止采集**。确认已保存帧数和下方两份文件。停止后仍能预览，断开串口或退出也会关闭当前记录。

## 三种校准如何选

| 遇到的情况 | 操作 | 作用 |
| --- | --- | --- |
| 笔头悬空时曲线有偏置 | 笔头归零 | 用约两秒有效样本的均值更新当前零点，失败保留原值 |
| 换电脑、重装笔头，或转笔时空载偏移明显 | 三姿态标定 | 估计笔头相对板载霍尔的安装偏角，保存两颗霍尔的空载参考 |
| 静置时姿态缓慢漂移 | IMU 均值校准 | 任意姿态放稳，等待连续约两秒静止，最长等待 15 秒。更新陀螺零偏，以重力重新确定倾角 |

### 首次使用地磁补偿

远离磁铁和磁吸支架，两颗霍尔都要有数据。**笔尖始终悬空，每次先停稳再点按钮，保持约两秒。** 起始朝向任意。

1. 点击 **三姿态标定**，采第一组。
2. 绕笔杆中心轴转约四分之一圈，停稳后点 **采第 2 姿态**。
3. 再同向转约四分之一圈，稍微倾斜笔杆，停稳后点 **采第 3 姿态**。
4. 看到 **地磁补偿已启用**、安装偏角及残差，即已保存。若提示变化不足或残差过大，调整倾斜角、停稳后重采提示的姿态。最后悬空慢转，检查空载曲线是否更稳定。

标定按 USB 设备标识保存在本机 Qt 通用数据目录下的 `PenScope/hall/`，同一电脑重连同一块板时自动加载。电脑读不到 USB 序列号时仍可手动归零。拆装后须重新标定，勿套用其他笔的角度。两颗霍尔采样时间有差异，快速转动或靠近局部磁源时可能仍有残差。

### 方向、姿态和视角

- 罗盘读数取笔头坐标的 `atan2(ΔBy, ΔBx)`，范围为 [0°, 360°)。在平放视角、USB 面对准自己时，+Bx 指右、+By 指上。转笔时刻度随笔杆旋转。曲线和笔锋共用同一份磁场变化量。
- IMU 用重力初始化倾角。航向是相对值，会漂移。首次有效姿态把 USB 面方向记作 270°。如需重新指定纸面方向，把 USB 面朝自己，点击 **USB 面朝自己 · 对准 270°**。这一操作与三姿态地磁补偿相互独立。
- 在整笔或笔锋窗口拖动鼠标、滚轮或触控板可环绕观察。**回到平放视角** 和 **笔锋回到平放视角** 只恢复相机视角。
- 建议保留 100 Hz。可选 20、50、100、200、333 Hz，调整的是笔头和快照的目标频率。观察顶部采样率、接收率和底部丢帧计数，板载霍尔与 IMU 各自独立采样。

## 数据与回放

源码启动时默认保存到仓库内 `recordings/pen_monitor/`。macOS 打包应用默认保存到 `~/Documents/PenScope/recordings/`。每次开始采集会生成一对同名文件，交给队友分析时请一起保留。

| 文件 | 内容 |
| --- | --- |
| `*_usb.csv` | 无表头的原始传感器快照，保留未扣零点的磁场。当前固件 21 列，见[字段与单位](../../../firmware/pen_strip_teammate/README.md#串口协议) |
| `*_usb.jsonl` | 每行一个 JSON 对象，含开始时的校准状态、采集中发生的校准、固件消息和结束信息 |

在启动命令末尾附加参数即可。例如 `--log-dir my-data` 修改保存目录，`--port COM5` 自动连接指定串口。将 `--replay "recordings/pen_monitor/文件名_usb.csv"` 中的文件名替换为实际记录即可离线回放。`--port` 和 `--replay` 只能选一个。

回放按 CSV 时间戳播放，兼容旧 20 列格式。回放不占用串口，不创建采集文件，也不会自动应用 JSONL 的标定事件。播放结束后显示数据中断。

## 常见问题

| 现象 | 检查 |
| --- | --- |
| 找不到串口、拿起笔就断开 | 核对 SW1 选 USB、数据线与尾端插口，直连电脑并刷新。若串口号改变，重新选择 |
| 端口被占用 | 关闭其他 PenScope、Arduino 串口监视器及串口助手 |
| 已连接却无快照或笔头无数据 | 检查笔头接口和供电，接好后按 RESET，必要时重新连接。仅输出四列磁场的旧固件无法驱动此界面 |
| 无法归零或三姿态按钮不可用 | 等待有效数据、检查丢帧，先回到 100 Hz。三姿态还要求两颗霍尔正常且可识别 USB 设备 |
| 数据变灰 | 超过 0.5 秒没有新帧会停用显示，检查连接和错误计数。若是回放，检查是否已播完 |

## 开发与验证

| 文件 | 负责内容 |
| --- | --- |
| [core.py](core.py) · [field.py](field.py) | 快照解析、重力姿态、均值校准和地磁补偿 |
| [window.py](window.py) · [recording.py](recording.py) | 串口、回放、界面及手动采集 |
| [widgets.py](widgets.py) · [paper.py](paper.py) | 罗盘、整笔模型与纸面接触，复用 [antenna_model.py](../simulation/tactile/antenna_model.py) 的弯曲计算 |

补偿使用 `ΔB = (P − P₀) − Rz(ε) M₀ (H − H₀)`。P 是笔头磁场，H 是板载磁场，M₀ 将板载坐标变为 `(Hy, −Hz, −Hx)`。前两姿态拟合安装偏角 ε，第三姿态检验预测残差。

在虚拟环境安装 `pytest` 后，从根目录运行[离线测试](../../../tests/pen_monitor/test_pen_monitor.py)。测试使用模拟数据和离屏 Qt，不需连接实物。

```sh
.venv-pen-monitor/bin/python -m pip install pytest
.venv-pen-monitor/bin/python -m pytest -q -o pythonpath=src tests/pen_monitor/test_pen_monitor.py
```

Windows 将两行开头换成 `.\.venv-pen-monitor\Scripts\python.exe`。macOS 如需本机应用，安装 `pyinstaller` 后执行 `sh apps/penscope/launchers/build_pen_monitor_app.sh`，输出到 `output/pen_monitor/PenScope.app`。该构建未做 Apple 开发者签名和公证。
