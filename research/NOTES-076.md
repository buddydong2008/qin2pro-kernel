# NOTES-076 — E-075 离线准备：带 no_console_suspend+initcall_debug 的 E-056 调试 recovery（NOT_RUN）

## 实验 ID / 日期 / 当前 commit
- 实验 ID：E-075；日期：2026-12-24 06:33–06:48 UTC+0800；基线 commit：`a1e4d25`（本轮修改 `scripts/pack_bootimg_qin_full.py`，未提交前记载）。
- 目的：为 E-074 之后 `pm_test platform` ADB offline 的取证准备可选调试镜像（保留同一 E-056 内核/ramdisk/dtbo，仅在 boot header cmdline 增加 `no_console_suspend initcall_debug`），本轮不刷写、不运行。

## 主假设及可证伪条件
- 主假设：在 E-056 recovery 上仅增加 `no_console_suspend initcall_debug`，下一次 `pm_test platform` 时控制台不进入 suspend，`pm_print_times` 逐设备打印 PM callback 调用/返回，若内核挂死可由 pstore console 尾部的最后一条 `calling ...` 定位到最后执行的设备 noirq 回调。
- 可证伪条件：若加此 cmdline 后设备行为与 E-056 相同且无 suspend callback 日志（或日志被重启后的 boot 输出覆盖无法读出），不能据此定位，实验 INCONCLUSIVE。
- 本镜像只是诊断准备；由于 `console_suspend` 与 `pm_print_times` 均有运行时 sysfs 可写（见下），恢复设备后也可不刷镜像直接用运行时开关。

## 对照组及已知状态
- 对照模板为设备当前 E-056 signed recovery：`bd31e489b3341414989464c9985c6280ba0c36f8cb4e62ee32456cb642b5f65f`（41,943,040 B），kernel `249b9929ade296a19c2d4185d8aca1932c2302ebe5dadcfa379a8a9b8e6c9785`，ramdisk `aa93ef94d0d2f522b8faafb9203513068366c7e7ded3672c7eac83f8b1bc3b4a`，recovery_dtbo `67523e7baa3a6f5a1ccacb52f8844c3c339fd46d83b37909a28ddad19fb155af`。
- 设备当前 `qin2pro offline transport_id:1`（06:25 复测），fastboot 空；E-075 未上机。

## 唯一因果变量 / 其余组件是否哈希相同
- 唯一变化：boot header cmdline 在原有 `console=ttyS1,115200n8 buildvariant=user buildvariant=eng` 后追加 `no_console_suspend initcall_debug`（偏移 121..154，共 34 字节）；内核/ramdisk/dtbo SHA-256 与 E-056 相同；payload（前 31,225,856 B）除这 34 字节外与 E-056 一致。
- 由于 cmdline 改动导致 AVB hash 改变，重新用同一 `sign.pem`/同 salt 签名。

## 构建环境、命令、退出码
- 无内核构建；打包脚本增加 `--append-cmdline`（`scripts/pack_bootimg_qin_full.py`，Windows Python 3.14，py_compile RC=0）：
  `python qin2pro-kernel/scripts/pack_bootimg_qin_full.py --template qin2pro-local/E-056/recovery/recovery-qin2pro-e056-signed.img --kernel qin2pro-local/E-056/artifacts/Image --append-cmdline 'no_console_suspend initcall_debug' --out qin2pro-local/E-075/recovery/debug-unsigned.img`。
- 结果：`debug-unsigned.img` 41,943,040 B sha256 `bc273ad73089b7e539d21257b4f85472c633e51b6d7b831155ed1e33a0f499c7`；new_end=31,225,856；header_diff_offsets 仅 121..154；ramdisk/detbo preserved True。
- 签名：截取 payload `head -c 31225856`（sha256 `8dc05c8bca8882ddb0a72ad195f53b5ac3e17d6ca8745ecdc4c4ebbc11a0c66f`），`avbtool add_hash_footer --partition_size 41943040 --partition_name recovery --algorithm SHA256_RSA4096 --key keys/sign.pem --rollback_index 0 --flags 0 --salt 792b4a012f9b1a7f2b94791ee5cfbacf36eb26c65cd69bb9eb8df7a04ca05164 --internal_release_string 'avbtool 1.1.0'` → RC=0；`verify_image --image recovery.img --key keys/sign.pem` → RC=0（footer + SHA256_RSA4096 + 31,225,856 B hash 全过）。
- 最终镜像：`qin2pro-local/E-075/recovery/debug-recovery-signed.img`（41,943,040 B，sha256 `836f636f04c789a42b14062ebdcddc440086a9f55decf207afedc4277f66117f`）。Windows fl_bash 下 avbtool 找不到 openssl，经 `E-075/run_avb.py` 在子进程 PATH 前加 `C:\Program Files\Git\usr\bin;` 后成功；日志 `E-075/logs/{pack,sign,verify}.log`（sign.log 空、verify.log 334 B）。

## 操作与真实设备身份/分区（脱敏）
- 本轮未操作设备、未刷写。设备仍 E-056 TWRP、ADB offline。

## 预期结果
- 若后续经授权刷入 E-075 并复测 platform：启动后 `/proc/cmdline` 应含 `no_console_suspend initcall_debug`，`/sys/power/pm_print_times` 读 1；测试时 dmesg/pstore console 应出现 `calling  <dev>+ @ <pid>, parent: ...`。
- 若挂死点前的最后日志为某设备的 noirq 回调（如 `disp_power_off`、I2C/IRQ 相关设备），可据此缩小范围；若返回并仅 ADB offline，则核实 `e074_platform_marker.sh` 的 `RETURNED` 行。

## 实际观察与完整日志链接
- 未运行（NOT_RUN）。本地产物：`qin2pro-local/E-075/recovery/debug-unsigned.img`、`debug-recovery-signed.img`、`E-075/logs/pack.log`（1,452 B）、`sign.log`（0 B）、`verify.log`（334 B）；公开证据摘要 `research/evidence/2026-12-24/e075_debug_recovery_prep.txt`。

## 结论: NOT_RUN（诊断镜像准备完成）
- 已准备与 E-056 仅 cmdline 差异的 signed recovery 调试镜像（AVB 校验通过），未刷写/未启动。对应新增 C-144（准备/OBSERVED 离线产物）与 H-082（HYPOTHESIS：cmdline 日志可定位 platform/noirq 挂死点）。

## 替代解释 / 局限
- `console_suspend` 与 `pm_print_times` 支持运行时切换：`kernel/printk/printk.c:2137-2147`（module_param console_suspend，S_IWUSR 可写）、`kernel/power/main.c:245-281,666`（CONFIG_PM_SLEEP_DEBUG，`pm_print_times_enabled = !!initcall_debug`，sysfs `/sys/power/pm_print_times` 可写）。恢复后可不刷机直接 root 写 `echo 0 > /sys/module/printk/parameters/console_suspend` 与 `echo 1 > /sys/power/pm_print_times` 再测；本轮未验证设备上这两个 sysfs 路径是否可写。
- pstore console 容量仅 0x8000（32 KB），重启后的启动日志可能覆盖挂死前尾部；若 pstore 读不到有效尾行，需要依赖 marker（`e074_platform_marker.sh` 的 START/RETURNED）和 A/B（clean E-056 vs stock #2）判断，或另找串口。
- E-075 的 `initcall_debug` 同时会让启动期 initcall 日志增多，可能加速覆盖 pstore；若采用刷镜像路线，可考虑仅 `no_console_suspend` 并运行时写 `pm_print_times=1`。

## 回退结果
- 未刷写，无需回退；设备分区哈希仍以恢复后采集为准（最近一次 E-074 前记录 recovery bd31e489…、boot e0a0a46c…、vbmeta b8e0bf43…）。

## 下一步
1. 用户长按电源约 10 s 重启；ADB 出现后先运行 `capture-after-reboot-pstore.sh` 保留现场并确认 pm_test=none、三分区哈希。
2. 回 E-056 TWRP 后优先做 clean E-056（不加载 sprdwl_ng、不挂 /vendor）的 platform A/B：先尝试运行时写 `console_suspend=0` + `pm_print_times=1`，用 `e074_platform_marker.sh` 留下 START/RETURNED；必要时再考虑刷入本 E-075 诊断镜像。
3. 若 clean E-056 仍挂死，用 E-059 stock #2 signed recovery（`00fe6cbf…`）做同条件对照，区分 vendor 基线与自研内核差异。
