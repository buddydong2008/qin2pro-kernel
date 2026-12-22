# NOTES-056 — E-054：battery_charging_enabled sysfs 双向切换充电控制

## 实验 ID / 日期 / 当前 commit
- 实验 ID：E-054（2026-12-23 CST / 2026-12-22 UTC）。
- 起点 HEAD：`3298d014142d3b0f915cd7146ca01555b396adb0`（main，E-053 之后）。
- 设备：Qin 2 Pro，TWRP 3.5.0_9-20210125，Windows adb 序列号 `qin2pro`（脱敏）；当前在 recovery，无新刷写。

## 主假设及可证伪条件
- H-066：E-052/E-053 的 TWRP 运行态（uname 4.4.147 #1 SMP PREEMPT 2026-12-23 04:00:00 UTC aarch64）下，`/sys/class/power_supply/battery/battery_charging_enabled` 可写且双向生效：写 0 应使 `status=Not charging`、dmesg 出现 `battery charging enabled 0`/`sprdbat_stop_charge`、fan54015 charge control 寄存器 reg0 从 `208/d0` 变为 `192/c0`；写 1 应恢复 `status=Charging`、dmesg `battery charging enabled 1`/`sprdbat_start_charge`、reg0 恢复 `208/d0`。
- 可证伪条件：写 0 后 `status` 仍为 Charging，或无 stop_charge dmesg，或 reg0 不变化；写 1 后不能恢复 Charging 或 reg0 不恢复。

## 对照组及已知状态
- 对照/基线：E-053 完成后同一 E-052 TWRP 运行态；recovery `905fbc874babed43ef94858d535e4b2d29b824135e0397eead25208d92a83c57`、boot `e0a0a46cca7b5aab38b065f78e408ff9fd52cc643e49b2a3ff908e7dc7ee284a`、vbmeta `b8e0bf43a1dc5f10947d152088cd98b6c84e2427442c4256abb826d4d1e429a2` 未改。
- 初始状态（pre_state.txt, uptime 3060.25）：`status=Charging`、`capacity=90`、`voltage_now=4197000`、`voltage_ocv=4201000`、`current_now=15000`、`current_avg=14000`、`temp=296`、`charging_enabled=1`、`battery_charging_enabled=-1`、`input_current_limit=500000`、`charge_counter=1917000`、`charge_full=2130000`、`charge_full_design=3200`、`health=Good`、`present=1`、`online=1`；usb `online=1`/`present=1`/`current_max=550000`/`voltage_max=5000000`，ac `online=0`。

## 唯一因果变量 / 其余组件是否哈希相同
- 无构建、无新镜像、无刷写、无重启；同一 E-052 运行态。唯一变量是运行时两次 sysfs 写：`echo 0` 再 `echo 1` 到 `/sys/class/power_supply/battery/battery_charging_enabled`。
- 其余保持：recovery/boot/vbmeta 哈希同上；uptime 从 3060.25 连续增长到 3206.41（未重启）；没有写其他 power_supply 属性或分区。E-053 遗留的 backlight=255 未改动。

## 原厂/实验镜像 SHA-256 与大小
- 当前 recovery（E-052 signed）：41,943,040 B sha256 `905fbc874babed43ef94858d535e4b2d29b824135e0397eead25208d92a83c57`（未变）。
- 当前 boot：`e0a0a46cca7b5aab38b065f78e408ff9fd52cc643e49b2a3ff908e7dc7ee284a`；vbmeta：`b8e0bf43a1dc5f10947d152088cd98b6c84e2427442c4256abb826d4d1e429a2`（未变）。

## 构建环境、命令、退出码
- 无构建。Windows adb + TWRP toybox sh；日志目录 `C:/Users/drq-b/dsh/qin2pro-local/E-054/logs/`。
  1. 采集初始状态：`adb shell` 读 `/sys/class/power_supply/{battery/uevent,usb/uevent,ac/uevent}` 与 uptime，保存 `pre_state.txt`（588 B sha256 `6025b542…`）。
  2. 写 0：`echo 0 > /sys/class/power_supply/battery/battery_charging_enabled`，rc=0；随后 15 s 每秒读 battery uevent/uptime，保存 `write0_poll.txt`（1498 B sha256 `47aafc2e…`）；抓 `dmesg_after_write0.txt`。
  3. 写 1：`echo 1 > /sys/class/power_supply/battery/battery_charging_enabled`，rc=0（dmesg 3088.858662，约 26.5 s 后）；随后 15 s 每秒读 battery uevent/uptime，保存 `write1_poll.txt`（1428 B sha256 `9474e406…`）；抓 `dmesg_after_write1.txt`。
  4. 保存 `post_state.txt`（uptime 3116.09）、稍后保存 `state_e054_final.txt`（uptime 3206.41）；抓取全量 dmesg 为 `dmesg_full_e054.txt`（213,288 B sha256 `bee5f3ab…`）。

## 操作与真实设备身份/分区（脱敏）
- 设备：`qin2pro recovery`（TWRP 3.5.0_9-20210125，uname `Linux localhost 4.4.147 #1 SMP PREEMPT 2026-12-23 04:00:00 UTC aarch64`）。
- 未执行 fastboot/刷写/重启/分区写入；仅 sysfs 运行时读与两次写；无用户数据修改。
- 源码（Hadenix 4.4.147 @02656cbf）：`drivers/power/sprd_battery.c:849-860`（setter：val==0 → `SPRDBAT_CHG_FORCE_STOP_E` + `stop_charge()`；否则 `SPRDBAT_CHG_FORCE_START_E` + `start_charge()`）；`:906-926`（property_is_writeable 返回 1）；`:783-787`（getter 在 `get_charge_status==NULL` 时返回 `-EPERM`，故读回 `-1` 属正常，不是写入失败）；`:767-769`（CURRENT_NOW = `bat_current * (-1000)`）。

## 预期结果
- 写 0 后应停止充电：`status=Not charging`，dmesg stop_charge，fan54015 reg0 0xd0→0xc0；写 1 后应恢复 `status=Charging`，dmesg start_charge，reg0 0xc0→0xd0；若任一方向无变化则 H-066 否证。

## 实际观察与完整日志链接
- **写 0（stop）**：`dmesg_charge_events_e054.txt:3-8` 显示 `[3062.350376] sprdbat: battery charging enabled 0` → `[3062.350404] sprdbat_change_module_state event :0x12` → `[3062.350414] _sprdbat_set_stopflags flags:0x200` → `[3062.350906] sprdbat: sprdbat_stop_charge`。`write0_poll.txt` 15/15 秒 `status=Not charging`，current_now 1-4 s=14000、5-15 s=270000..298000，capacity=90、temp=296、charging_enabled=1 不变。`dmesg_full_e054.txt:464`（3061.990190）reg0=`208/d0` → `:702`（3071.989511）`192/c0`（3071/3081 均 `192/c0`）。
- **写 1（start）**：`dmesg_charge_events_e054.txt:18-38` 显示 `[3088.858662] battery charging enabled 1` → `[3088.858690] event :0x13` → `[3088.858704] _sprdbat_clear_stopflags flag_msk:0xffffffff flag:0x0` → `[3088.861030] sprdbat_start_charge,cur_temp=297` → `[3088.868749] sprdbat_start_charge health:1,chg_start_time:3088,chg_current_type:550`。`write1_poll.txt` 15/15 秒 `status=Charging`，current_now 1 s=298000 → 2 s=-20000 → 3-6 s=-18000 → 7 s=-9000 → 8-12 s=-8000 → 13 s=-3000 → 14-15 s=-2000。`dmesg_full_e054.txt:1064`（3091.989634）reg0=`208/d0` 恢复，之后 3101..3201 周期均为 `208/d0`。
- **恢复后状态**：`post_state.txt`（uptime 3116.09）status=Charging、capacity=90、current_now=-2000、temp=296、charge_counter=1917000；`state_e054_final.txt`（uptime 3206.41）status=Charging、capacity=89、voltage_now=4197000、voltage_ocv=4199000、current_now=8000、current_avg=8000、temp=296、charging_enabled=1、battery_charging_enabled=-1、input_current_limit=500000、charge_counter=1895700、charge_full=2130000、health=Good、present=1、online=1。
- **完整日志**：`qin2pro-local/E-054/logs/` 下 `pre_state.txt`、`write0_poll.txt`、`write1_poll.txt`、`post_state.txt`、`state_e054_final.txt`、`dmesg_charge_events_e054.txt`、`dmesg_full_e054.txt`、`dmesg_after_write0.txt`、`dmesg_after_write1.txt`；汇总见 `research/evidence/2026-12-23/e054_charge_control.txt`（sha256 `c3a2d5995ebcaedd76c3adafa44640fb6e7dbd5819e43649ee0f98586af62d34`）。

## 结论: PASS（TWRP 运行时，双向充电控制）
- H-066 / C-121 CONFIRMED（运行时，TWRP recovery scope）：写 `battery_charging_enabled=0` 使状态转 `Not charging`、dmesg 走 stop_charge、fan54015 reg0 0xd0→0xc0；写 1 恢复 `Charging`、dmesg 走 start_charge、reg0 恢复 0xd0，之后持续保持充电。
- 读回 `battery_charging_enabled=-1` 与写入无矛盾：源码 getter 在无 `get_charge_status` 时返回 `-EPERM`；判据采用 `status`、dmesg 与充电 IC 寄存器变化。

## 替代解释 / 局限
- 仅 TWRP recovery 运行时，未做真实 USB 插拔、长时充电曲线、JEITA 温控、关机充电、充电超时/故障恢复、Android power HAL 或 suspend/resume。
- 观察窗口内 capacity 90→89、charge_counter 1917000→1895700，屏幕（backlight=255）常亮及测试期消耗可能影响；不能据此评估充电效率。
- 只测 `battery_charging_enabled` 一个属性；`charging_enabled`、`input_current_limit`、`stop_charge` caliberate 等其他可写路径未逐一测试。

## 回退结果
- 已写回 1，`state_e054_final.txt` 显示 Charging；设备仍为 TWRP ADB 在线，未重启；运行时改动不持久化，重启恢复默认。

## 下一步
- 继续 P4 电源/充电稳定性：长时充电观测（在授权窗口内）、充电电流/温度边界、JEITA、`charging_enabled` 与 `input_current_limit` 对照；继续其他子系统（音频功能输出、灯珠目视、按键/电源、Wi-Fi/BT 等）。
- Android/HAL 验证需用户明确授权 boot 测试窗口；boot 仍保持原厂。
