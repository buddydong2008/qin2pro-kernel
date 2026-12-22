# NOTES-057 — E-055：sprd_backlight（pwm_bl）brightness / bl_power sysfs 控制

## 实验 ID / 日期 / 当前 commit
- 实验 ID：E-055（2026-12-23 CST / 2026-12-22 UTC）。
- 起点 HEAD：`833a5d3639b4e32112ef8e2fa32cd853bfc0e30c`（main，E-054 之后）。
- 设备：Qin 2 Pro，TWRP 3.5.0_9-20210125，Windows adb 序列号 `qin2pro`（脱敏）；当前在 recovery，无新刷写。

## 主假设及可证伪条件
- H-067：E-052/E-050 的 TWRP 运行态（uname 4.4.147 #1 SMP PREEMPT 2026-12-23 04:00:00 UTC aarch64）下，`/sys/class/backlight/sprd_backlight/brightness` 可写并走 `pwm_backlight_update_status`：写 0 应读回 0 且 dmesg 出现 `backlight: pwm_bl: brightness = 0`，写 1/64/128/255 各读回同值并打印同值；写 256 应被钳到 max 255 并打印 warning；`bl_power` 写 1 应使有效 brightness=0（dmesg），写 0 恢复 255。
- 可证伪条件：写值后 brightness/actual_brightness 不回读为写入值，或无 pwm_bl dmesg 更新行；bl_power=1 后无有效亮度 0 的记录；最终 write 255/0 不能恢复。

## 对照组及已知状态
- 对照/基线：E-054 完成后同一 E-052 TWRP 运行态；recovery `905fbc874babed43ef94858d535e4b2d29b824135e0397eead25208d92a83c57`、boot `e0a0a46cca7b5aab38b065f78e408ff9fd52cc643e49b2a3ff908e7dc7ee284a`、vbmeta `b8e0bf43a1dc5f10947d152088cd98b6c84e2427442c4256abb826d4d1e429a2` 未改。
- 初始状态（pre_state_e055.txt，2026-12-22 20:57:13 GMT，uptime 1:17）：brightness=255、actual_brightness=255、max_brightness=255、bl_power=0、type=raw；dmesg_lines=3004；battery Charging/89%。

## 唯一因果变量 / 其余组件是否哈希相同
- 无构建、无新镜像、无刷写、无重启；唯一变量是运行时 sysfs 写 `/sys/class/backlight/sprd_backlight/{brightness,bl_power}` 的序列；其余状态未人工改。
- recovery/boot/vbmeta 哈希同上；uptime 从 pre 1:17 连续增长到 final 1:18（未重启）。

## 原厂/实验镜像 SHA-256 与大小
- 当前 recovery（E-052 signed）：41,943,040 B sha256 `905fbc874babed43ef94858d535e4b2d29b824135e0397eead25208d92a83c57`（未变）。
- 当前 boot：`e0a0a46cca7b5aab38b065f78e408ff9fd52cc643e49b2a3ff908e7dc7ee284a`；vbmeta：`b8e0bf43a1dc5f10947d152088cd98b6c84e2427442c4256abb826d4d1e429a2`（未变）。

## 构建环境、命令、退出码
- 无构建。Windows adb + TWRP toybox sh；日志目录 `C:/Users/drq-b/dsh/qin2pro-local/E-055/logs/`。
  1. 采 pre_state_e055.txt（264 B sha `247d87fe…`）：`adb shell date; uptime; uname -a; for f in brightness actual_brightness max_brightness bl_power type; cat /sys/class/backlight/sprd_backlight/$f; dmesg | wc -l`。
  2. 依次 `echo V > .../brightness` V=0,1,64,128,255；每条后读 brightness、actual_brightness 和 `dmesg | grep pwm_bl | tail -1`；再 `echo 256` 越界测试；再 `echo 1 > .../bl_power` 与 `echo 0`；最后 `echo 255 > .../brightness` 恢复。全部 rc=0；记录 `backlight_seq_e055.txt`（1135 B sha `bb87f86b…`）。
  3. 保存 `state_e055_final.txt`（276 B sha `a5e0978c…`）与 `dmesg_after_e055.txt`（213,741 B sha `fd3fb3b1…`）、`dmesg_pre_e055.txt`（213,658 B sha `ae629cfc…`）。

## 操作与真实设备身份/分区（脱敏）
- 设备：`qin2pro recovery`（TWRP 3.5.0_9-20210125，uname `Linux localhost 4.4.147 #1 SMP PREEMPT 2026-12-23 04:00:00 UTC aarch64`）。未执行 fastboot/刷写/重启/分区写入；仅 sysfs 运行时读写。
- 源码（Hadenix 4.4.147 @02656cbf）：`drivers/video/backlight/pwm_bl.c:95-121`（update_status；:101-104 power != FB_BLANK_UNBLANK → brightness=0；:109 pr_info；:110-115 brightness>0 → duty/pwm_config/power_on，else power_off）；`drivers/video/backlight/backlight.c:167-205`（brightness_store，:182-184 `warning: brightness %lu > max_brightness %d` 并 clamp）；`:132-157`（bl_power_store）；`:248-262`（actual_brightness_show 无 get_brightness 时返回 props.brightness）。`dev_runtime.dts:12-20`：sprd_backlight compatible pwm-backlight、brightness-levels 256 项、default-brightness-level 0x21、pwms=<0x156 0 0x4e20>；`/sys/class/pwm/pwmchip0 -> .../40260000.pwm/pwm/pwmchip0`。

## 预期结果
- 写 0→255 应读回同值且每次 dmesg 出现对应 pwm_bl brightness 值；256 应钳到 255 并 warning；bl_power=1 应 dmesg brightness=0，=0 恢复到 255；最终 brightness=255 bl_power=0。任一不来即 H-067 否证。

## 实际观察与完整日志链接
- brightness 0→1→64→128→255：rc=0，读回 actual/brightness 均同比（0/1/64/128/255）；dmesg 各自一行，如 `[4678.848623] c0 2055 backlight: pwm_bl: brightness = 0`、`[4679.119539] ... = 1`、`[4679.297189] ... = 64`、`[4679.526216] ... = 128`、`[4679.764298] ... = 255`。
- 写 256：rc=0，brightness=255、actual=255；dmesg `[4680.042111] backlight: warning: brightness 256 > max_brightness 255` 随后 `[4680.042137] pwm_bl: brightness = 255`（clamp 不报错）。
- `echo 1 > bl_power`：rc=0，bl_power=1、brightness/actual 仍读 255，但 dmesg `[4680.245927] pwm_bl: brightness = 0`（有效亮度置 0）；`echo 0`: rc=0，bl_power=0，dmesg `[4680.532066] pwm_bl: brightness = 255`。最终恢复 brightness=255 actual=255 max=255 bl_power=0 type=raw（state_e055_final.txt，20:57:58 GMT，uptime 1:18，battery Charging/89%）。
- 注意：`actual_brightness` 在驱动未实现 get_brightness 时返回 `props.brightness`（backlight.c:255-257），所以 bl_power=1 时它仍 255，不代表有效亮度；有效亮度以 pwm_bl: brightness 日志为准。
- 完整日志：`qin2pro-local/E-055/logs/` 下 pre_state_e055.txt、backlight_seq_e055.txt、state_e055_final.txt、dmesg_pre_e055.txt、dmesg_after_e055.txt；汇总见 `research/evidence/2026-12-23/e055_backlight.txt`（3848 B sha256 `add074c1c5e7ef4216df1c94be188cb4bc42405b2ee5c70a6fa04ee743cb409d`）。

## 结论: PASS（TWRP 运行时，backlight sysfs 控制路径）
- H-067 / C-122 CONFIRMED（运行时，TWRP recovery scope）：brightness 0..255 逐级可写且 pwm_bl update_status 每次执行并打印对应值；256 被钳到 max 255 并 warning；bl_power 1→有效 brightness 0、0→恢复 255；最终恢复 brightness=255/bl_power=0。

## 替代解释 / 局限
- 仅 TWRP 运行时；未目视实际灯珠亮度或屏幕输出、未读 PWM 占空寄存器（当前 debugfs pwm 不可用），只见 sysfs 与 pwm_bl 的 pr_info 路径（代码路径对 pwm_config/power_on/off 的调用由 update_status 保证）。actual_brightness 非硬件反馈。
- 未测持续 brightness 扫描对功耗/闪烁；未测 Android display HAL/自动亮度；未测 suspend/resume。

## 回退结果
- 已恢复 brightness=255、bl_power=0（state_e055_final.txt 显示 type=raw）。设备仍 TWRP ADB 在线，未重启；运行时改动不持久化，重启恢复默认（节点默认启动时 TWRP 设 255）。

## 下一步
- 继续 P4：显示/背光验证可进一步读 PWM 状态或用户目视；继续音频功能、按键/电源、Wi-Fi/BT 等；Android HAL 验证需用户授权 boot 窗口；boot 保持原厂。