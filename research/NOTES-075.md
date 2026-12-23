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

## Round 53 离线补充（2026-12-24 05:25–05:50 UTC+0800；设备仍 ADB offline）
- 设备状态：`adb devices -l` 只有 `qin2pro offline transport_id:1`；`fastboot devices` 空；仓库 main `10cf07a` 干净。
- 分级路径定位（源码）：`pm_test devices` 在 `suspend_devices_and_enter`（`qin2pro-kernel-tree/kernel/power/suspend.c:451-459`）调用 `dpm_suspend_start` 后，`suspend_test(TEST_DEVICES)` 为真即 `goto Recover_platform` → `dpm_resume_end`，**不进入 `suspend_enter`**，故它不执行 late/noirq 回调或 `suspend_device_irqs`。`pm_test platform` 才进入 `suspend_enter`（L338-430）：`platform_suspend_prepare` → `dpm_suspend_late` → `platform_suspend_prepare_late`（SPRD `sprd_pm_ops` 无此回调）→ `dpm_suspend_noirq`（L355：`suspend_device_irqs()` + `device_suspend_noirq`）→ `platform_suspend_prepare_noirq` → `suspend_test(TEST_PLATFORM)`（L368，5 s；`pm_test_delay` 见 L251）→ `Platform_wake` → `dpm_resume_noirq`（L420）→ `dpm_resume_early`（L426）。
- `enter_state`（L529-610）在本 vendor 4.4.147 没有 mainline 的 wakeup_count 前置检查，因此即使 wakeup source（`musb-sprd`、`pm_message_wakelock`）活跃 `echo mem` 仍会进入 suspend；这解释了 `pm_test devices` 实测 ADB 断开后重连，不能据此推断 platform 测试不会卡。
- SPRD 相关 noirq/late 候选：`drivers/i2c/busses/i2c-sprd-v2.c`（r8p0，AP I2C，`is_suspended` 标志 + `suspend_noirq` 锁 adapter 后 `pm_runtime_force_suspend`）、`drivers/i2c/busses/i2c-sprd-v3.c`（r9p0，AON I2C，`suspend_noirq` 仅 `pm_runtime_force_suspend`，无 `is_suspended`）以及 genpd（`drivers/base/power/domain.c:785-841`）。genpd consumer：`disp-power-domain@402b0058`（`sprd,sharkl3-disp-domain`，phandle 0x5c）服务 `dispc@63000000`/`dsi@63100000`/`sprd-gsp`。
- 注意：`disp_power_off()` 在启动正常路径从未执行（E-056 boot dmesg 只有 `[0.635846] disp_power_on` 无 `disp_power_off`）；platform test 很可能是首次触发 `regmap_update_bits(PMU_APB, PD_DISP_CFG 0x58, bit25 FORCE_SHUTDOWN)` + `mdelay(10)`（`drivers/video/disp_pw_domain/disp_pm_domain_sharkl3.c:36-68`；`include/linux/mfd/syscon/sprd/sharkl3/pmu_apb.h:40`）。resume 反向 `disp_power_on`。
- 反汇编对照（stock #2 `E-059/stock/stock-boot-vmlinux.elf` vs E-056 Image，`qin2pro-local/E-074/logs/noirq_disasm_diff.txt`）：`sprd_i2c_suspend_noirq` 5/5 ratio 1.000、`sprd_i2c_resume_noirq` 5/5 1.000、`sprd_i2c_hw_suspend_noirq` 5/5 1.000、`disp_power_off` 25/25 0.880、`disp_power_on` 23/23 0.870、`pm_genpd_suspend_noirq` 36/36 1.000、`pm_genpd_resume_noirq` 41/41 1.000、`dpm_suspend_noirq` 235/235 0.872、`dpm_resume_noirq` 220/220 0.895、`suspend_device_irqs` 68/68 0.926、`pm_runtime_force_suspend` 59/59 0.966、`pm_runtime_force_resume` 66/66 0.955、`musb_suspend` 40/40 0.975、`musb_resume` 58/58 0.983。差异仅为结构体成员偏移/rodata/符号命名；控制流与 stock #2 一致。
- 混杂因素：E-074 测试在 E-073 之后运行，当时 `sprdwl_ng.ko` 已加载且 `/vendor` 只读挂载；`pm_test devices` dmesg 里 WCN suspend/resume 各出现 2 次（`drivers/misc/sprdwcn_bsp/sc23xx/boot/wcn_integrate_dev.c:68-77`）。恢复后应先做 **clean E-056（不加载 sprdwl_ng、不挂载 /vendor）** 的 A/B platform 测试，再判断是否 WCN 或 display genpd 首次 `disp_power_off` 路径导致。
- 崩溃现场取证：`CONFIG_PSTORE=y`、`PSTORE_CONSOLE=y`、`PSTORE_PMSG=y`、`PSTORE_RAM=y`；DT `pstore@877c0000`（reg 0x877c0000/0x40000，phandle 0x120）由 `ramoops` 引用（`memory-region=<0x120>`，record/console/pmsg-size 均 0x8000）。若 platform 测试卡死或 panic，重启后 `/sys/fs/pstore/dmesg-ramoops-0` 可能保留回溯；历史 804 B `console-ramoops-0` 仅 11 行。
- 已准备只读取证脚本 `scripts/capture-after-reboot-pstore.sh`（`bash -n` 通过）：自动选 `qin2pro`/`Qin2ProSM2001021418` serial，兼容 root shell 与 `su -c`，采集 `pm_test`/`uptime`/`cmdline`/`uname`/`printk`、`/sys/fs/pstore` 单文件与整包 tar、`/proc/last_kmsg`、三分区 sha256、wakeup_sources、interrupts、asound cards。修复后第一件事运行它，再考虑重启回 E-056 TWRP。
- 下一步顺序：(1) 用户长按电源约 10 s；(2) 首次 ADB 出现（Android GSI 或 TWRP）时先运行 `bash qin2pro-kernel/scripts/capture-after-reboot-pstore.sh <OUTDIR> <SERIAL>`，保留重启现场；(3) 确认 `pm_test` 默认 `[none]`、三分区哈希不变；(4) 在 clean E-056 TWRP 上做无 sprdwl_ng 的 platform A/B（仍需接受需人工重启），若再卡则记录 pstore 并转向串口/`initcall_debug` 定位。
- Round 54 离线补充：`disp_power_off()`/`disp_power_on()` 在 noirq 中调用 `regmap_update_bits()` 的 `pmu_apb` syscon；`drivers/mfd/syscon.c:42-46` 的 `syscon_regmap_config` 本身未设 `fast_io`，但 `drivers/base/regmap/regmap-mmio.c:238-239` 的 `regmap_mmio.fast_io = true`，`drivers/base/regmap/regmap.c:553-556` 因此选择 `regmap_lock_spinlock`，该调用在 noirq 上下文不会因 mutex 睡眠；此静态怀疑已排除。
- 为下一次复测准备 `scripts/e074_platform_marker.sh`（`bash -n` 通过）：在设备上以 detached `nohup` 运行，先写 `/data/local/tmp/e074_resume_marker.txt` 的 `START`，再写 `platform` 和 `echo mem > /sys/power/state`，返回后写 `RETURNED rc=... uptime=... pm_test=...` 并追加 `dmesg | tail -n 60`、`sync`。重启后若只看到 `START` 表示 `echo mem` 未返回（挂起/恢复链卡住），看到 `RETURNED` 则说明内核 suspend 已返回，可看追加的 dmesg 判断 USB/adbd 恢复问题。
- Round 55 离线静态候选：AP I2C 驱动 `drivers/i2c/busses/i2c-sprd-v2.c:632-641` 的 `sprd_i2c_suspend_noirq()` 在 noirq 上下文调用 `i2c_lock_adapter()` → `rt_mutex_lock(&adapter->bus_lock)`（`drivers/i2c/i2c-core.c:964-972`），随后 `pm_runtime_force_suspend()` → `runtime_suspend` 中 `clk_disable_unprepare()`（L654-660）；`resume_noirq` 同样先取 `bus_lock`（L643-651）。若冻结时仍有 I2C 事务持有 `bus_lock`（如 AP I2C 上的触摸/传感器线程），noirq 路径存在不可睡眠上下文阻塞/死锁风险。该代码与 stock #2 同构（反汇编 5/5 ratio 1.000），尚未证实；需 clean E-056 复测或串口/加 printk 才能定位。WCN 平台驱动之外，这是当前 no-pstore 情形下的重要候选。
- 追加边界：WCN 平台驱动 `drivers/misc/sprdwcn_bsp/sc23xx/boot/wcn_integrate_dev.c:825` 使用 `SIMPLE_DEV_PM_OPS(wcn_pm_ops, wcn_suspend, wcn_resume)`，没有 noirq 回调；但 out-of-tree `sprdwl_ng.ko` 的接口/线程在 `suspend_device_irqs()` 或 resume 阶段的行为仍未排除，因此 clean E-056（不加载模块）对照是必要的。若 clean E-056 仍在 platform 测试后 ADB offline，下一步用已备 E-059 signed recovery（stock #2 Image `d8fd3603…` + E-042 TWRP ramdisk，`00fe6cbf…`）做同条件 platform 对照（仅写 recovery，boot 保持 e0a0a46c），以区分 vendor 基线/TWRP 环境与 E-056 自研内核差异。
