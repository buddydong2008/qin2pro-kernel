# NOTES-075 — E-074 TWRP pm_test 设备/平台 suspend-resume 初测（Round 52）

## 实验 ID / 日期 / 当前 commit
- 实验 ID：E-074；日期：2026-12-24（04:09–04:28 UTC+0800）；当前 commit：`347b3d7`（执行时工作树干净）。

## 主假设及可证伪条件
- 主假设：E-056 TWRP 的 4.4.147 内核在 pm_test 分级挂起测试中可走过设备 suspend/resume；进一步 platform/noirq 测试可暴露或通过其平台恢复路径。
- 可证伪条件：若 pm_test devices 无完整 suspend→resume dmesg 或设备不复位，则设备级 suspend/resume 失败；若 pm_test platform 后 USB/ADB 不恢复且 bulk 不响应，则 platform 测试路径失败（至少对 ADB 可达性）。

## 对照组及已知状态
- 同一设备 E-056 TWRP（recovery `bd31e489…`，boot `e0a0a46c…`，vbmeta `b8e0bf43…` 未改）；/vendor 只读挂载、sprdwl_ng 模块已加载（wlan0 down）；未刷写/未重启（实验前）。
- 基线：/sys/power/state=`freeze mem`；/sys/power/pm_test 默认 none；RTC wakealarm 空；uptime 34813.80；dmesg 周期出现 `PM: has wakeup events in progressing`，active wakeup source `musb-sprd`/`pm_message_wakelock`。

## 唯一因果变量 / 其余组件是否哈希相同
- 本实验唯一改变量是 /sys/power/pm_test 与 /sys/power/state 写值（先 devices 后 platform）；无内核/分区/模块/ramdisk 变更，分区哈希未变。

## 构建环境、命令、退出码
- 无构建。ADB 路径 `C:/platform-tools/adb.exe -s qin2pro`。
- 测试 A：`echo devices > /sys/power/pm_test; echo mem > /sys/power/state`（adb shell 在测试期间断开，后续 `echo none > /sys/power/pm_test` 复位，ALIVE）。
- 测试 B：`echo platform > /sys/power/pm_test; echo mem > /sys/power/state`（本地 timeout 20 → ADB_RC=255，输出 0 B）。

## 操作与真实设备身份/分区（脱敏）
- 设备 `qin2pro recovery`，4.4.147 #1 SMP PREEMPT 2026-12-23 06:00:00 UTC aarch64；未写任何分区；测试 B 后 ADB `qin2pro offline`，需物理重启。

## 预期结果
- TEST_DEVICES：suspend of devices complete → `suspend debug: Waiting for 5 second(s)` → resume complete → suspend exit，ADB 重新连接。
- TEST_PLATFORM：noirq suspend 后等待 5 s，Platform_wake 恢复 devices，ADB 继续可用。

## 实际观察与完整日志链接
- TEST_DEVICES 实际：dmesg 34872.455527 suspend entry → 34872.897347 `PM: suspend of devices complete after 430.264 msecs` → 34872.897352 `suspend debug: Waiting for 5 second(s).` → 34877.930436 `PM: resume of devices complete after 32.643 msecs` → 34877.933400 suspend exit（2026-12-23 20:09:56.484418477 UTC）。ADB 重连成功（transport_id=4）。完整摘录见 `research/evidence/2026-12-24/e074_pmtest_devices_platform.txt`；本地原始 `qin2pro-local/E-074/logs/pm_grep.txt`（sha256 `fb1710d5…`）、`pmtest_devices_dmesg.txt`（`b0ec6215…`）。
- TEST_PLATFORM 实际：写 `mem` 后本地 timeout（rc=255，输出空）；等待 8 s 后 `adb.exe: device offline`；之后 `adb devices -l` 为 `qin2pro offline`（多次 reconnect/kill-server 不变）。Windows PnP Android ADB Interface 仍 present OK（VID_18D1 PID_4EE7 QIN2PRO）；pyusb GET_DESCRIPTOR 在 reset 前后均成功（18 B，1201000200000040d118e74e040401020301），但 raw ADB CNXN bulk OUT 0x01 写超时 `[Errno 10060] Operation timed out`。dmesg 因 ADB offline 无法采集。
- 源码参照：`qin2pro-kernel-tree/kernel/power/suspend.c:251,257-268,368-369,418-430`（pm_test_delay=5；suspend_test 用 mdelay；TEST_PLATFORM 在 platform_suspend_prepare_noirq 后触发，随后 Platform_wake）。

## 结论: PASS（devices）/ FAIL（platform，ADB 可达性）— 总 INCONCLUSIVE
- TEST_DEVICES PASS：设备级 suspend/resume 路径在 5 s 测试中完整走过，WCN/codec/cpufreq/thermal/SensorHub 回调均有 suspend/resume 配对日志。
- TEST_PLATFORM FAIL（可达性）：ADB 在测试后 offline，USB 控制传输有响应但 ADB bulk 端点超时；未取得内核 dmesg，尚不能区分是 platform/noirq resume 失败、USB gadget 未恢复还是 adbd 停止；当前需要人工强制重启恢复设备。
- 对应主张：C-143（OBSERVED）；假设 H-081（HYPOTHESIS，根因待证）。

## 替代解释 / 局限
- 仅测试了 TWRP recovery 环境（E-056）；未测 Android 正常运行环境或完整 suspend/resume 循环，也未做真实 deep sleep 唤醒（USB 连接时 musb-sprd active 阻断全系统挂起）。
- TEST_PLATFORM 后无 dmesg/串口，无法定位卡在 suspend_enter 的哪一步；`pm_test devices` 只覆盖设备回调，不代表平台低功耗状态。
- 设备当前 ADB offline；pm_test 可能仍为 `platform`（未能在重启前复位），重启后应恢复默认 none。

## 回退结果
- 未刷写/未重启；分区哈希在测试前 E-073/E-072 记录为 recovery `bd31e489…`、boot `e0a0a46c…`、vbmeta `b8e0bf43…`。测试 B 后设备需电源键重启；恢复后先读 pm_test/分区哈希，再决定是否继续。

## 下一步
1. 请用户长按电源键约 10 秒重启，待 Android GSI（serial `Qin2ProSM2001021418`）或 TWRP 恢复后，用 `adb -s Qin2ProSM2001021418 reboot recovery` 回到 E-056 TWRP（若直接回到 recovery 则直接使用）。
2. 恢复后只读确认 `cat /sys/power/pm_test` 为 `[none]`、三分区哈希未变，并采集 dmesg 中是否残留 suspend 日志。
3. 进一步做安全的 `pm_test` 分级复测（先 devices，platform 仅在可接受需人工重启的前提下），或改查 platform suspend 驱动/USB gadget resume 源码与串口日志；在确认恢复路径前不继续过夜挂起测试。
