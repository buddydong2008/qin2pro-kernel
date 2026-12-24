# NOTES-084 — E-084 Platform Suspend 诊断自愈脚本与 ConfigFS/UDC 核查（离线准备）

- 实验 ID / 日期 / 当前 commit：E-084 / 2026-12-24（Round 67）/ 基线 `0e3165a94cd1108f5cb9d1550a2fa82b5816c28b`（提交后见 git log）
- 主假设及可证伪条件：承接 H-081/H-086；若 E-074 `pm_test platform` 返回后仅 USB/adbd 失联，则 `scripts/e084_platform_diag_selfheal.sh` 可记录 `RETURNED`、ConfigFS/UDC/adbd/wdt 快照与 `dmesg_after.txt`（并在显式 `AUTO_REBOOT_SYSRQ=1` 时经 `sysrq-b` 自动重启恢复可达性）；若内核卡死在 noirq 回调内未返回，则仅见 `START`/`ARMED` 且仍需长按电源重启读 pstore。
- 对照组及已知状态：设备仍处于 E-074 后的 `qin2pro offline`（transport_id:1113），fastboot 空；分区未变动（E-056 recovery `bd31e489…`、boot `e0a0a46c…`、vbmeta `b8e0bf43…`）。
- 唯一因果变量 / 其余组件是否哈希相同：仅新增/更新宿主机仓库取证脚本，未改动内核源码、未构建镜像、未刷写设备。
- 原厂/实验镜像 SHA-256 与大小：本轮无新镜像产物；脚本产物：`scripts/e084_platform_diag_selfheal.sh` 4087 B（sha256 `7d0031a835f719366233cf82f188b1ceb69131f76a9f59a6cc468405da18fe9e`）、`scripts/capture-after-reboot-pstore.sh` 4154 B（sha256 `da3e09b47aa2e621e3d227ff103a4e3d8a8650083cd49819f230626b5d5c30f3`）。
- 构建环境、命令、退出码：离线静态校验 `bash -n scripts/e084_platform_diag_selfheal.sh`（RC=0）、`bash -n scripts/capture-after-reboot-pstore.sh`（RC=0）、`python tests/test_e083_parse_pm_pstore.py`（RC=0，Ran 9 tests in 0.001s OK）。
- 操作与真实设备身份/分区（脱敏）：仅只读检查 `adb devices -l`（`qin2pro offline transport_id:1113`），未写设备、未重启、未发声。
- 预期结果：脚本通过语法校验且路径与本机内核 ConfigFS/UDC/SysRq 实现一致，避免在实机运行时因误读不存在的 `/sys/class/android_usb/android0/state` 导致误判或误触发 sysrq。
- 实际观察与完整日志链接：
  - 静态核查确认 TWRP recovery 使用 ConfigFS（`/config/usb_gadget/g1/UDC` = `musb-hdrc.0.auto`，`init.recovery.usb.rc:15-55`），无 `/sys/class/android_usb/android0`（`dmesg_boot2_e056.txt:1987,1994`）；UDC sysfs `/sys/class/udc/*/state` 的 `USB_STATE_CONFIGURED` 字符串为小写 `configured`（`drivers/usb/common/common.c:91`、`udc-core.c:646-654`）；`write_sysrq_trigger()` 调用 `__handle_sysrq(c, false)`（`drivers/tty/sysrq.c:1097`）且 `CONFIG_MAGIC_SYSRQ=y`。
  - 修正初版脚本中的 `android_usb` 误读后，改用 `/sys/class/udc/musb-hdrc.0.auto/state` + `/config/usb_gadget/g1/UDC` + `getprop sys.usb.*` + `pidof adbd`，并在 `capture-after-reboot-pstore.sh` 补齐 `recovery` 状态自动发现与 E-084 文件抓取。
  - 完整证据：`research/evidence/2026-12-24/e084_platform_diag_selfheal_prep.txt`（4445 B，sha256 `fa2a5f012646cb110f23f44530c062942b0aa01f4c8fe0495c57d5664954ac73`）。
- 结论：NOT_RUN（离线静态核查与脚本校验 PASS，未上机运行）
- 替代解释 / 局限：未在真机运行，不能验证 `echo mem` 后是否返回或 `sysrq-b` 实际重启行为；若挂死发生在 noirq 回调内部，`AUTO_REBOOT_SYSRQ=1` 不会到达，仍需人工长按电源键约 10 s。
- 回退结果：无设备改动，无需回退；`AUTO_REBOOT_SYSRQ` 默认为 `0`（不自动重启）。
- 下一步：等待用户长按电源键约 10 s 强制重启并回复“已重启”；恢复后先运行 `scripts/capture-after-reboot-pstore.sh` + `scripts/e083_parse_pm_pstore.py` 采旧现场，再在 clean E-056 TWRP 上运行 `e084_platform_diag_selfheal.sh`（默认 `AUTO_REBOOT_SYSRQ=0` 或按需开启）完成 platform/noirq A/B，必要时对照 E-059 stock #2 或 E-080 诊断 recovery。
