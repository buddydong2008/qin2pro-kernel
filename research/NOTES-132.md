# NOTES-132 — E-142：Android 环境传感器实数据与输入设备映射

- 日期：2026-12-25 22:52–22:57 UTC+0800；Android 11 GSI + stock 4.4.147 #2。目的：闭合 P5 剩余缺口里的「传感器实数据需在 Android 环境」一项，并取输入子系统基线。

## 传感器（实数据）

- `dumpsys sensorservice`：**36 个硬件传感器全部 running**，厂商均为 `Sprd Group Ltd.` ver 1；活跃客户端 `Wake Gesture (0x49)`、`Pick Gesture (0x4b)`，采样 1.00 ms。
- 清单含 Accelerometer（5–100 Hz，FIFO 100）、Light、Step Detector/Counter、Tilt、Device Orientation、Stationary/Motion Detect、Accelerometer WAKE_UP（FIFO 200）、Light WAKE_UP、Proximity WAKE_UP、Significant Motion 等。
- **真实事件值**：Proximity 6 条全 `5.00`；Light 47 条在 `3.00/4.00/5.00` 间变化（如 22:06:49.442=4.00 → 22:06:49.645=5.00 → 22:06:49.849=3.00 … 22:32:52.047=3.00）。
- 结论：sensor HAL → kernel sensorhub 通路在本机固件上真实出数，作为自研内核对照基线。

## 输入设备映射

- `event0 fts_ts`（`INPUT_PROP_DIRECT`），sysfs `/devices/platform/soc/soc:ap-apb/70800000.i2c/i2c-3/3-0038/input/input0`；ABS：SLOT max 9（10 指）、TOUCH_MAJOR max 255、**POSITION_X max 576**、**POSITION_Y max 1440**、TRACKING_ID、PRESSURE max 255；KEY 含 `0x74 (KEY_POWER)` 等。
- `event1 sprd-gpio-keys`（`/devices/platform/gpio-keys/input/input1`）：KEY `0x72/0x73/0x74/0xd5`（音量下/音量上/电源 + 0xd5）。
- `event2 sprdphone Headset Jack`：SW `0x02/0x04`（耳机插入/麦克插入）。
- `event3 sprdphone Headset Keyboard`：KEY `0x72/0x73/0xe2/0x103/0x104`。
- 结论：面板几何 **576×1440**、触摸 I2C **3-0038** 由输入子系统独立二次确认，与 RM67191 576×1440 DSI 记录及 BoardConfig 手势节点一致；电源键同时挂在 GPIO keys 与 fts_ts 上报。

## 备注

- 未写任何分区；相机取帧与 AudioFlinger 播放仍等用户解锁。
