# NOTES-082 — E-082: E-074 platform/noirq 测试增量范围、watchdog 喂狗与 pstore 保留条件静态复核

实验 ID：E-082 | 日期：2026-12-24（UTC+0800，Round 65/96）| 当前 commit：6e9efb9174af5963073d823fd45fe0d9e28baea3
状态：INCONCLUSIVE（纯静态/源码 + 历史日志；设备 qin2pro offline，本轮未刷写、未构建、未重启、未发声）

## 主假设与可证伪条件
- 主问题：E-074 在 E-056 TWRP 上 `pm_test platform` 触发后 ADB offline 且需长按电源，为什么 watchdog 没有自动复位？是否必须刷 E-080 诊断镜像才能拿到 pstore 里的最后 PM 回调？
- 可证伪条件：若 platform 测试期间 watchdog 已被 syscore_suspend 停止或喂狗线程被 freezer 冻结，则挂死应触发 watchdog panic/reset，与 E-074 需长按矛盾；若 Android/原厂 cmdline 的 loglevel 与 printk console 过滤不适用于 pstore，E-080 loglevel=0 才是必要条件。本轮源码支持“喂狗线程不冻结、syscore 未到达、平台测试卡住不会自动复位”和“loglevel=1 下重启日志对 pstore 覆盖有限”。

## 对照/基线
- E-074：E-056 TWRP（recovery bd31e489…，boot e0a0a46c…，vbmeta b8e0bf43…，uname 4.4.147 #1 2026-12-23 06:00 UTC）。pm_test devices PASS（suspend 34872.455527 → devices complete 34872.897347/430.264 ms → Wait 5 s → resume complete 34877.930436/32.643 ms → suspend exit 34877.933400）。pm_test platform FAIL（adb offline；USB 仍枚举但 raw bulk 超时；无 dmesg、pm_test 未复位）。E-074 在 E-073 加载 sprdwl_ng.ko、只读挂载 /vendor 之后运行，属混杂。

## 本轮静态结论
1. platform 比 devices 多出的动作（suspend_enter）：`dpm_suspend_late`（仅有 genpd 壳；E-056 无启用的 SPRD late 回调）→ `dpm_suspend_noirq`（`suspend_device_irqs()` + 可达 noirq 回调：disp genpd、5×r8p0 i2c-sprd-v2 锁 adapter、1×r9p0 i2c-sprd-v3）→ 5 s → 逆序 resume；`arch_suspend_disable_irqs()/syscore_suspend()` 在 TEST_PLATFORM 门之后，platform 测试不进入 syscore。
2. Watchdog：DT `watchdog@40310000` compatible `sprd,sharkl2-wdt` → AP watchdog v2（irq 9s/rst 12s/feed 3s，dmesg 证实 probe OK）；feeder kthread 由 kthreadd 继承 PF_NOFREEZE，绑 CPU0、无 set_freezable，不进入 freezer；platform 测试时 CPU0 可调度/本地 IRQ 开，feeder 每 3 s 喂狗；syscore suspend 未到达。→ 挂死不触发 watchdog reset，需长按符合源码。debugfs 参数文件为 `/sys/kernel/debug/sprd_wdt/info`（不是 /proc/sprd_wdt）；调大 feed 受 irq_timeout 上限；en=0 只停狗。
3. Pstore/console：原厂 boot/recovery cmdline 是 `loglevel=1`（`qin2pro-local/logs/device/cmdline`）；`kernel/printk/printk.c:1493,1022` 对 level>=console_loglevel 的 console 输出过滤，pstore console 也是 console driver（`fs/pstore/platform.c:378-417,509`）。所以 Android 重启的普通 level≥1 日志少进 pstore console；`scripts/e080_platform_diag_pstore.sh:42-45` 在测试前把 `/proc/sys/kernel/printk` 写 `7 4 1 7`，正是让 PM pr_info calling/returned 行进入 pstore 的关键。E-080 镜像的 cmdline `loglevel=0` 只是额外抑制，不是首次 clean 运行必需。
4. 因此设备恢复后的第一轮实机不需要新镜像：clean E-056 → 运行 `scripts/e080_platform_diag_pstore.sh` → 若挂死则长按电源 → 启动 Android GSI（serial Qin2ProSM2001021418）→ 立即 `scripts/capture-after-reboot-pstore.sh <OUTDIR> Qin2ProSM2001021418`，检查 `console-ramoops*` 最后的 PM `calling/returned`、marker、pm_test。只有 pstore 空/覆盖时才回退 E-080 diag recovery (`f5501f04…`) 或 E-059 stock #2 (`00fe6cbf…`)。

## 唯一因果变量 / 组件哈希
- 未构建/未刷写，无镜像变化；建议的 clean E-056 A/B 与 E-074 的差异是“不加载 sprdwl_ng.ko、不挂 /vendor”，并新增 runtime 诊断开关（console_suspend=0、pm_print_times=1、printk=7 4 1 7）与 marker 文件。

## 预期结果
- clean E-056 platform 测试：若仍 offline 且重启后 pstore 可读，预期 console-ramoops 末尾出现 `call <dev>+` 或 `calling <dev>+` 中最后一条（即挂死 noirq 回调），marker 文件仅 START/ARMED 无 RETURNED；若返回，marker 有 RETURNED 且脚本恢复设置。
- 若 pstore 空白/被覆盖，预期回退 E-080 镜像以 loglevel=0 启动并读取。

## 实际观察与完整日志链接
- 本轮无新设备日志。静态证据：`research/evidence/2026-12-24/e082_platform_test_scope_static.txt`（9,842 B，sha256 `47703714612cfb79a7de5075f9455ee1de00f7462a35b0f96e6fdaf36ea0368a`）。
- 历史日志：`qin2pro-local/logs/device/cmdline`（loglevel=1）；`E-074/logs/pmtest_devices_dmesg.txt`；`E-074/logs/pm_grep.txt`；`E-056/logs/dmesg_boot2_e056.txt:552-556`；`E-059/logs/e059_run_v2`/Android 日志。

## 结论: INCONCLUSIVE（静态支持；运行时未测）
- 解释 E-074 需长按且无 watchdog 复位；给出 clean E-056 不需新镜像的 pstore 捕获路径。H-085/H-086 仍为 HYPOTHESIS，C-150/C-151/C-152 为 OBSERVED/INFERRED 静态。

## 替代解释 / 局限
- 全部为代码/历史日志静态推断；未测设备 watchdog feeder 实际喂狗、pstore 跨长按复位保留、`pm_print_times`/`console_suspend`/`printk` 运行时写入是否可写。
- E-074 的混杂（sprdwl_ng.ko + /vendor）仍未排除；clean E-056 A/B 可能不挂死。若 clean E-056 仍挂死，再用 E-059 stock #2（同 TWRP ramdisk，仅换 stock #2 kernel）作为控制。
- pstore console 仅 32 KB，KERN_EMERG 级别（level 0）日志即便 loglevel=1 仍可能写入；bootloader/DDR 复位行为未知。

## 回退结果
- 设备当前 offline，未操作；恢复后先 `capture-after-reboot-pstore.sh`，不写分区。若 clean E-056 运行返回，脚本会自动恢复 pm_test=none 与 printk/console_suspend/pm_print_times 原值。

## 下一步
1. 等待用户长按电源约 10 秒重启；2. 只读采集 pstore/pm_test/三分区哈希；3. 确认 clean E-056（无 sprdwl_ng.ko、无 /vendor、pm_test=none）；4. 运行 e080_platform_diag_pstore.sh（nohup 分离）；5. 若 offline>20 s 长按电源，重启后立即用捕获脚本读 pstore 最后 calling；6. 若空则 E-080/E-059 对照；7. E-079 BT/FM 载荷测试放到 suspend A/B 之后。
