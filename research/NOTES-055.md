# NOTES-055 — E-053：sensorhub light/prox HAL_SEN_DATA 与 IIO 数据路径调查

## 实验 ID / 日期 / 当前 commit
- 实验 ID：E-053（2026-12-23 CST / 2026-12-22 UTC）。
- 起点 HEAD：`b7205f490f86392387f0c161708839c9b08d25f8`（main，E-052 之后）。
- 设备：Qin 2 Pro，TWRP 3.5.0_9-20210125，Windows adb 序列号 `qin2pro`（脱敏）；当前在 recovery，无新刷写。

## 主假设及可证伪条件
- H-065：E-052 自动启动 sensorhub（mcu_mode=2、version=543、light/prox 固件 init 成功）后，通过 `/sys/class/sprd_sensorhub/sensor_hub/enable` 启用 handle 5（light）/handle 8（prox）并在 IIO `iio:device1` 配置 trigger/buffer，应能从 `shub_data_callback` 收到完整 40 B `HAL_SEN_DATA` 事件并进入 IIO buffer；light 的字节 8..11 应映射到 `in_illuminance_raw`。
- 可证伪条件：enable 后没有任何 handle 5/8 的 40 B 事件；或事件只在 logctl 中可见、设置 IIO buffer 后仍无记录；或 `shub_send_event_to_iio` 报 `active_scan_mask = NULL` 且无法通过 buffer 解决。

## 对照组及已知状态
- 对照/基线：E-052（signed recovery `905fbc87…`，kernel 4.4.147 #1 SMP PREEMPT 2026-12-23 04:00:00 UTC）冷启动后 `mcu_mode=2`、`version=543`、hwsensor_id acc:1(0x0020)/prox:1(0x0058)/light:1(0x0058)；E-051 仅证明 light/prox 固件 init 成功，未验证数据路径（当时 `in_illuminance_raw=0`、`raw_data4` EPERM、IIO 0 B）。
- 设备基线：iio:device1 name=SPRDSensor；初始 trigger 空；buffer/length=2；buffer/enable=0；backlight brightness=0、max=255。

## 唯一因果变量 / 其余组件是否哈希相同
- 无新镜像、无构建、无刷写；同一 E-052 运行态。唯一变化是运行时 sysfs 操作：`logctl` dump 开关、`enable` 写 handle 5/8、IIO trigger=`SPRDSensor-dev1`/length=4/buffer enable=1、backlight 0→255（仅用于 light stimulus 尝试）。
- 其余保持：recovery `905fbc87…`、boot `e0a0a46c…`、vbmeta `b8e0bf43…` 未写；kernel uname 与 E-052 相同。

## 原厂/实验镜像 SHA-256 与大小
- E-052 signed recovery（当前设备）：41,943,040 B sha256 `905fbc874babed43ef94858d535e4b2d29b824135e0397eead25208d92a83c57`（未变）。
- 当前 boot：`e0a0a46cca7b5aab38b065f78e408ff9fd52cc643e49b2a3ff908e7dc7ee284a`；vbmeta：`b8e0bf43a1dc5f10947d152088cd98b6c84e2427442c4256abb826d4d1e429a2`。
- 新捕获二进制：`qin2pro-local/E-053/logs/iio_light_e053.bin` 40 B sha256 `34bdb633b5d4b93deed40ff602bb18e865b54a1f0adb958041f0259ccf3246f3`；`iio_prox_e053.bin` 40 B sha256 `184370c6568c6bf63734ba225a780c5899727075f3b67450e8c4d2246f9a382d`。

## 构建环境、命令、退出码
- 无构建。Windows adb + TWRP toybox sh。关键运行时命令（路径 `/sys/class/sprd_sensorhub/sensor_hub` 与 `/sys/bus/iio/devices/iio:device1`）：
  1. 初始：`cat .../enable` → Permission denied（enable 属性 0200 write-only）；`cat .../mcu_mode`=2、`version`=543。
  2. light 轻量尝试：`echo '5 1' > .../enable`、`echo '5 1 10000 0' > .../batch`、sleep 2；读 `in_illuminance_raw`、`raw_data3`、`raw_data4`（RC 记录见 `light_enable_attempt.txt`）。
  3. logctl：`printf '5 1\n' > .../logctl` 开启事件 dump，`echo '5 1' > .../enable` 后 dmesg 打印完整 `data[i]=`；完成后 `printf '5 0\n' > .../logctl`。
  4. prox：`echo '8 1' > .../enable`、`echo '8 1 10000 0' > .../batch`，logctl dump 后 `echo '8 0' > .../enable`。
  5. IIO light：`echo SPRDSensor-dev1 > .../trigger/current_trigger`；`echo 4 > .../buffer/length`；`echo 1 > .../buffer/enable`；`echo '5 1' > .../enable`；`timeout 3 dd if=/dev/iio:device1 of=/data/local/tmp/iio_light_e053.bin bs=40 count=4`（dd 退出码 142=timeout，读到 1 条 40 B 后超时；属预期）；`echo '5 0' > .../enable`；`echo 0 > .../buffer/enable`。
  6. IIO prox：同上 buffer 开启；`echo '8 1' > .../enable`；dd 得 1 条 40 B；`echo '8 0' > .../enable`；`echo 0 > .../buffer/enable`。

## 操作与真实设备身份/分区（脱敏）
- 设备：`qin2pro recovery`（TWRP 3.5.0_9-20210125，uname `Linux localhost 4.4.147 #1 SMP PREEMPT 2026-12-23 04:00:00 UTC aarch64`）。
- 未执行 fastboot/刷写/重启/分区写入；仅 sysfs 运行时读写与 `/data/local/tmp` 临时文件；无用户数据修改。
- 读取/验证的源码（Hadenix 4.4.147 @02656cbf）：`drivers/iio/sprd_hub/shub_core.c` L329-339 channel_data_hook、L341-353 shub_data_callback、L683-709 shub_send_event_to_iio、L897-937 logctl_store、L1096-1117 active_set、L1119-1147 batch_set、L1432-1477 get_raw_data3/4、L1705-1716 属性权限。

## 预期结果
- 启用 handle 5 应产生 40 B `HAL_SEN_DATA`（header 0x81、len 0x20、handle 5），其中 light 值位于 bytes 8..11 并可由 `in_illuminance_raw` 读出；启用 handle 8 应产生 handle 8 的 40 B 事件；配置 IIO trigger/buffer 后两条事件应可经 `/dev/iio:device1` 读到。若 `active_scan_mask=NULL` 且 buffer 配置后仍无记录，则假设被否证。

## 实际观察与完整日志链接
- **事件格式确认**：无 IIO buffer 时启用 handle 5，`shub_send_event_to_iio` 先打印 `data[0]=129, data[1]=32, data[2]=5, data[8..23]=0, data[24]=224 …`（40 B），随后报 `[1593.078976] active_scan_mask = NULL, event might be missing`；说明事件已从 sensorhub 回调到驱动，但无 scan mask 时被丢弃。日志 `dmesg_logctl_light.txt:60-82`。
- **light handle 5**：logctl 捕获事件解码为 40 B `81 20 05 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 b0 8e 34 64 00 00 00 00 00 00 00 00 00 00 00 00`；handle=5，bytes 8..23 全 0（4 个 float 均 0.0），timestamp=1,593,068,000 us（`0x5ef449e0`）。`in_illuminance_raw=0`。日志 `dmesg_logctl_light.txt`、`logctl_light_attempt.txt`。
- **light 背光尝试**：将 `/sys/class/backlight/sprd_backlight/brightness` 从 0 写为 255（`max_brightness=255`）后再启用 handle 5，dmesg `[1662.940503..]` 事件 bytes 8..23 仍全 0（`light_with_backlight.txt`、`dmesg_light_with_backlight.txt`）。
- **light IIO buffer**：设置 trigger=`SPRDSensor-dev1`、length=4、buffer/enable=1 后启用 handle 5，`dd` 得到 1 条 40 B 记录（sha `34bdb633…`，hex 同上），解码 handle=5、floats=(0.0,0.0,0.0,0.0)、ts=1,681,166,000 us；dmesg `[1681.064045] active_set handle=5 enabled=1`、`[1684.365906] enabled=0`，无 `active_scan_mask` 警告。日志 `light_iio_capture.txt`、`dmesg_light_iio_capture.txt`、`iio_light_e053.bin`。
- **prox handle 8**：logctl 捕获 40 B 事件，`data[0]=129, data[1]=32, data[2]=8`，dmesg `[1610.672280..]`；`raw_data4` 仍 `Operation not permitted`，dmesg 有 `get_raw_data4 1472:read RegMapR_GetProximityRawData failed!`（`dmesg_light_attempt.txt:28`、`prox_enable_attempt.txt`、`dmesg_logctl_prox.txt`）。
- **prox IIO buffer**：启用 handle 8 后 `dd` 得到 1 条 40 B 记录 `iio_prox_e053.bin`（sha `184370c6…`，hex `81 20 08 00 00 00 00 00 00 00 a0 40 00 00 00 00 00 00 10 41 00 00 00 00 30 a8 c6 65 00 00 00 00 00 00 00 00 00 00 00 00`）；解码 handle=8、floats=(5.0, 0.0, 9.0, 0.0)、u32=(1084227584,0,1091567616,0)、ts=1,707,518,000 us；dmesg `[1707.396164] active_set handle=8 enabled=1`、`[1710.678216] enabled=0`，无 `active_scan_mask` 警告。日志 `prox_iio_capture.txt`、`dmesg_final_e053.txt`。
- **清理后状态**：`state_e053_final.txt`：mcu_mode=2、version=543、hwsensor_id acc/prox/light=1；iio name=SPRDSensor；trigger=`SPRDSensor-dev1`、length=4、buffer/enable=0；backlight=255。未重启。`dmesg_final_e053.txt` 末尾仍有 `version_show ... Check FW Version[3-0]`（读取 version 的既有日志）。
- **修正 E-051 记录**：E-051 的“light/prox IIO buffer 0 B”是本轮之前未正确形成 IIO 读取条件/时机的观察；E-053 在正确设置 trigger/length/buffer 并 `dd bs=40` 后确实读到 40 B 记录。E-051 中 light/prox 固件 init 成功仍成立。

## 结论: PASS（数据通路；物理测量语义 NOT_TESTED）
- H-065 CONFIRMED（运行时，TWRP recovery scope，数据通路）：handle 5/8 的 40 B `HAL_SEN_DATA` 事件在 sensorhub 启动后可生成，并在配置 IIO trigger/buffer 后进入 `/dev/iio:device1`（各捕获 1 条 40 B 记录）。
- 未确认：light 值全 0（无法区分实际暗环境/传感器值未就绪/驱动值映射不完整）；prox floats (5.0,0.0,9.0,0.0) 的物理含义未确认（未做遮挡/靠近物理刺激）；raw_data3/raw_data4 sysfs 路径仍不可用；Android HAL、批量采样/中断频率、suspend/resume 未测。

## 替代解释 / 局限
- light 事件 40 B 结构正确但数据区全 0，可能因 TWRP 环境下光敏传感器无光照（背光 255 未照到传感器），也可能是 stk3339 的 light 值需其他通道/校准数据；当前无法判定。
- prox 事件含非零 float（5.0 与 9.0）但含义未知，可能是原始/校准/多轴字段；未通过物理遮挡验证 near/far 切换。
- `raw_data3` 打印 `0 0 0 0`、`raw_data4` 返回 EPERM 且 dmesg 报 `read RegMapR_GetProximityRawData failed!`，说明 sysfs raw-data 查询路径不能作为数据有效性判据；本轮以 HAL_SEN_DATA/IIO 事件路径为准。
- 事件由 enable 触发一条，未验证持续采样周期；`dd` 的退出码 142 是 `timeout 3` 到期后的终止信号，不是传感器失败。

## 回退结果
- 已执行 `echo '5 0' > .../enable`、`echo '8 0' > .../enable`、`echo 0 > .../buffer/enable`；设备仍为 TWRP ADB 在线，未重启；未写分区。运行时改动（trigger=`SPRDSensor-dev1`、length=4、backlight=255）未持久化，重启恢复默认。

## 下一步
- 若需确认 light/prox 物理测量：由用户在设备顶部光照/遮挡（或用外部光源/遮挡物）下重跑 `echo '5 1'`/`echo '8 1'` 并记录事件/`in_illuminance_raw`；或研究 TWRP 下是否可调 screen/白色界面作为 light 刺激。
- 继续 P4：sensorhub 其他通道（light/prox 的 batch/持续采样、mag/gyr/prs 固件与校准路径）、按键/电源、音频功能输出、充电曲线；Android HAL 需用户授权 boot 测试窗口。boot 保持原厂。
