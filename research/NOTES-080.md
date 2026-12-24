# NOTES-080 — E-080 离线准备：低 loglevel 诊断 recovery、PM 回调日志与 pstore 保留方案（NOT_RUN）
## 实验 ID / 日期 / 当前 commit
- 实验 ID：E-080；日期：2026-12-24 08:14–08:45 UTC+0800；基线 commit：`a3e90ec`（本轮仅本地/仓库修改，未提交前记载）。
- 目的：为 E-074 之后 `pm_test platform` 挂死定位准备一套可读回最后设备回调的离线工具：E-080 诊断 recovery（仅 cmdline 增加 `loglevel=0 no_console_suspend initcall_debug`）、E-080 运行时脚本与 pstore dump 脚本；并更正 E-076 的 noirq 候选枚举。未操作设备、未刷写。
## 主假设及可证伪条件
- 主假设（H-085）：以 E-080 诊断 recovery（boot cmdline `loglevel=0`）运行时先把 `/proc/sys/kernel/printk` 设为 `7 4 1 7`，再执行 platform/noirq suspend；PM 回调日志写入 ramoops pstore console；挂死后再次以同镜像（loglevel=0）启动，boot 日志不再覆盖 pstore，可读出最后一条 `calling ...` 设备名，定位挂死回调。
- 可证伪条件：挂死后无法以 E-080 诊断 recovery 启动、pstore 在重启后被覆盖、或日志中没有 callback 打印；此时只能依赖 marker START/RETURNED 与 A/B。
## 对照组及已知状态
- 模板 E-056 signed recovery sha256 `bd31e489…`（41,943,040 B）；设备当前 `qin2pro offline transport_id:1`，fastboot 空（08:14 复测）；未上机。
## 唯一因果变量 / 其余组件是否哈希相同
- E-080 与 E-056 的 kernel（`249b9929…`）、ramdisk（`aa93ef94…`）、recovery_dtbo（`67523e7b…`）均相同；payload 前 31,225,856 B 中仅 121..165 共 45 B 的 cmdline 不同。
- Cmdline：`console=ttyS1,115200n8 buildvariant=user buildvariant=eng` → 追加 `loglevel=0 no_console_suspend initcall_debug`。
## 构建环境、命令、退出码
- 无内核构建。打包：`python qin2pro-kernel/scripts/pack_bootimg_qin_full.py --template qin2pro-local/E-056/recovery/recovery-qin2pro-e056-signed.img --kernel qin2pro-local/E-056/artifacts/Image --append-cmdline 'loglevel=0 no_console_suspend initcall_debug' --out qin2pro-local/E-080/recovery/diag-unsigned.img` → RC=0，unsigned sha256 `4034a1a0…`（41,943,040 B），new_end=31,225,856。
- payload `head -c 31225856` → sha256 `73ab86ae…`；`avbtool add_hash_footer`（同 sign.pem、salt `792b4a01…`、internal_release_string 'avbtool 1.1.0'）→ RC=0；`verify_image` RC=0（footer+vbmeta SHA256_RSA4096 与 recovery 31,225,856 B hash 通过）。
- 产物 `qin2pro-local/E-080/recovery/diag-recovery-signed.img` 41,943,040 B sha256 `f5501f04…`；日志 `E-080/logs/{pack,verify,sign}.log`。
- 新增脚本：`scripts/e080_platform_diag_pstore.sh` 2,917 B sha256 `f589cc05…`、`scripts/e080_dump_pstore.sh` 754 B sha256 `86d547e4…`，均 `bash -n` RC=0。
## 操作与真实设备身份/分区（脱敏）
- 本轮未操作设备；设备仍应处于 E-056 recovery、pm_test 可能残留；需长按电源约 10 s 后再只读核对。
## 预期结果
- 设备恢复后用 E-080 诊断镜像做 platform 测试：marker 应记录 START/ARMED；若挂死，重启进入 E-080 recovery 后 `/sys/fs/pstore/console-ramoops*` 应保留末段含 `calling  <dev>+` 的 PM 回调日志。
- 若 platform 自动返回，marker 应出现 RETURNED，dmesg tail 可查 USB/adbd resume 异常。
## 实际观察与完整日志链接
- 未运行（NOT_RUN）。离线证据：`research/evidence/2026-12-24/e080_diag_prep.txt`（含逐项哈希与源码行号）。
## 结论: NOT_RUN（离线准备与候选更正完成）
- 新增 C-148（OBSERVED：E-080 镜像与脚本准备、PM 回调日志开关源码证据、v3 noirq 更正）、H-085（HYPOTHESIS：低 loglevel 启动保留 pstore 挂死日志）。
- 源码确认 `pm_print_times_enabled` 是 `initcall_debug_start/report` 的真实条件（`drivers/base/power/main.c:194-225,388-396,1331-1338`），因此运行时写 `/sys/power/pm_print_times=1` 就足够打印每设备 `calling/returned`，无需先刷带 `initcall_debug` 的镜像。
## 替代解释 / 局限
- E-074 platform 失败仍可能是 USB gadget/adbd resume 而非内核挂死；marker 的 RETURNED 与 dmesg 才能区分。
- 进入 E-080 recovery 的按键组合未本机验证；如果挂死后正常启动 Android，Android 启动日志仍可能覆盖 ramoops console。TWRP init 是否改 printk 级别亦未实测。
- i2c-sprd-v3 的 noirq 回调（`i2c-sprd-v3.c:532-540`）无 adapter 锁，独立于 v2 的锁候选；display genpd 的 `disp_power_off` 只 mdelay+regmap_update_bits，无现场证据。
## 回退结果
- 未刷写，无需回退；E-056 signed recovery 仍为现用镜像（最近记录 `bd31e489…`）。
## 下一步
1. 用户长按电源约 10 s 重启；ADB 出现后先 `scripts/capture-after-reboot-pstore.sh` 只读取证并确认三分区哈希、`pm_test=none`。
2. 在 clean E-056（不加载 sprdwl_ng、不挂 /vendor）上先做运行时 e077 marker 的 platform A/B（marker 判 START/RETURNED）；若仍挂死，再刷入 E-080 诊断镜像复测以取得 PM 回调最后日志。
3. 若 E-080 platform 也挂死且 pstore 可读，按最后 `calling` 设备定位 genpd/display 或 i2c-v2/v3；必要时用 E-059 stock #2 对照（H-083）。
4. 以上均在用户提供设备恢复后进行；音频声测仍仅本地 10:00–12:00 / 19:00–23:00。

## Round 62 离线补充（2026-12-24 09:10 UTC+0800，未操作设备）
- 状态：设备仍 `qin2pro offline transport_id:1`，fastboot 空；未刷写/未重启/未构建。
- E-056 TWRP init/init.rc 静态证据：E-056 signed recovery ramdisk raw cpio 39,361,912 B；其中 init 2,146,648 B sha256 `84c407b8…`、init.rc 3,152 B sha256 `dc644a16…`，与 `qin2pro-local/E-052/ramdisk_orig/init.rc`（sha256 `dc644a16…`）及抽出 init 完全一致。`init.rc:47-48` 只写 panic_on_oops=1、max_map_count=1000000；`:51` `mount pstore pstore /sys/fs/pstore`；全部 `*.rc` 无 printk/klogd/dmesg/loglevel/console/sysctl 调节，init 二进制字符串无 `/proc/sys/kernel/printk`/console_loglevel。静态支持 H-085 的“TWRP init 不改 loglevel”前提（仍待上机读 `/proc/sys/kernel/printk` 验证）。
- display genpd 先例：`E-052/logs/dmesg_e052.txt:2323,2352-2357` 显示 panel/dphy/dsi/dispc suspend OK 后 `[disp-pm-domain] disp_power_off: disp power domain off` 成功执行，随后 `adf_runtime_suspend end`；同一事件见 E-046:1771、E-048:1770、E-057:1754、E-059 Android:2447。→ `disp_power_off` 在普通 runtime suspend 多次成功，不是必然死锁；noirq 上下文仍未验证。
- PMU APB syscon hwlock 候选：`dev_runtime.dts:163-169` PMU APB syscon 有 `hwlocks=<0x02 0x01>; hwlock-names="syscon"`；`dev_runtime.dts:844-854` hwspinlock@40060000 为 sprd,hwspinlock-r3p0（32 locks）；E-056 config `CONFIG_HWSPINLOCK=y`、`CONFIG_HWSPINLOCK_SPRD=y`、`HWSPINLOCK_SPRD_WA` 未启。`drivers/mfd/syscon.c:116-128` 为带 hwlocks 的 syscon 设置 `hw_lock=syscon_lock/hw_unlock` 并 `regmap_init_mmio`；`syscon.c:54-60` 调 `hwspin_lock_timeout_irqsave(hwlock, ~0U, ...)` 且不检查返回，`regmap-mmio.c:238-239` fast_io=true → `regmap.c:553-556` 用 spinlock；`hwspinlock_core.c:182-215` 循环 trylock 至 `jiffies+msecs_to_jiffies(~0U)`，`sprd_hwspinlock.c:329-331` relax=`ndelay(10)`。→ 若 noirq 期间 hwlock 1 被 remote CP/WCN 或其它上下文持有，disp_power_off 的 regmap_update_bits 会长时间 busy-wait；仅静态候选、无争用现场，且正常 runtime 已通过，需 E-080 pstore 的最后 `calling` 行定位。
- 完整返回路径：platform test 在 `suspend.c:330-445` 依次 platform_suspend_prepare_noirq → suspend_test(5 s) → platform_resume_noirq → dpm_resume_noirq → platform_resume_early → dpm_resume_early → platform_resume_finish，随后 dpm_resume_end(dpm_resume) → resume_console → platform_resume_end，再 suspend_finish(thaw/notifier/restore_console)；挂死可位于任一阶段。
- 证据文件：`research/evidence/2026-12-24/e080_recovery_env_static.txt`；新增 C-149、H-085 静态补充。

## Round 64 更正（E-081，2026-12-24 09:50 UTC+0800，未操作设备）
- 更正 Round 62 的 PMU APB syscon hwlock 候选：普通 `regmap_update_bits`（`regmap.c:2590-2601`）只取 `map->lock`（fast_io 时 spinlock），不调用 `map->hw_lock`；仅显式 `regmap_hwlock_write`（`:1544-1559`）/`regmap_hwlock_update_bits`（`:2614-2634`）才取硬件锁。`disp_power_off`（`disp_pm_domain_sharkl3.c:61-64`）使用普通 `regmap_update_bits`，因此不获取 hwlock，原 busy-wait 候选被静态否证。
- 本 Notes 的 `loglevel`/pstore/E-080 方案部分不受影响：`scripts/e080_platform_diag_pstore.sh:42-45` 已设 `console_suspend=0`、`pm_print_times=1`、printk `7 4 1 7`；E-056 可达 noirq 候选仅剩 i2c-sprd-v2/v3 与 display genpd。详见 `research/NOTES-081.md` 与 `research/evidence/2026-12-24/e081_noirq_hwlock_correction.txt`。
