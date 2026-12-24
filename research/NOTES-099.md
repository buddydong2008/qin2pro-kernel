# NOTES-099 — E-079 运行时：E-056 上加载自建 BT/FM 模块（Round 83 补充）

实验 ID / 日期 / 当前 commit: E-079（运行时部分）/ 2026-12-25 01:20–01:22 UTC+0800 / main f978b5a
主假设及可证伪条件: H-084——E-078 自建 `sprdbt_tty.ko`/`sprd_fm.ko` 能在 E-056 上 insmod 并经平台设备 probe 注册接口；若 insmod 或 probe 失败（rc≠0 / 无 /dev 节点）即为反证。
对照组及已知状态: E-070（stock vendor 模块在 E-056 有 82/40/24 CRC mismatch，不可直接加载）；E-078（对 E-056 Module.symvers 0 missing / 0 mismatch，静态可加载）。
唯一因果变量: 仅加载这两个自建模块；未改分区、未切 rfkill、未 open FM。
操作与真实设备: E-056 TWRP（`qin2pro recovery`，4.4.147 #1 2026-12-23 06:00 UTC）；脚本 `scripts/e079_bt_fm_insmod_test.sh`（设备端 /data/local/tmp）。
预期结果: 两模块 insmod rc=0；`/dev/ttyBT0`、`/dev/fm` 出现；rfkill0 bluetooth 注册；不触发 WCN 固件下载。
实际观察: BT_INSMOD_RC=0、FM_INSMOD_RC=0；`/dev/ttyBT0`、`/dev/fm`(10,22) 创建；`/sys/class/rfkill/rfkill0 name=bluetooth state=1 soft=0`；ttyBT 绑定 wcn_bt、sprd-fm 绑定 wcn_fm；无 start_marlin/download_done；详见 `research/evidence/2026-12-24/e079_bt_fm_runtime.txt`。
结论: PASS（load-only）；H-084 CONFIRMED（接口注册层），功能面仍 NOT_TESTED。
替代解释 / 局限: 仅 TWRP recovery，未在 Android 上加载；rfkill 切换与 FM open 未测；模块保持加载（`stty_remove` 无 rfkill cleanup，干净状态需重启）；设备端 grep 段 SIGSEGV 为工具问题。
回退结果: 未改任何分区；重启即清除模块状态。
下一步: 重启回 E-056 清态后做 platform/noirq A/B；BT/FM 功能面（rfkill block/unblock、FM open/ioctl）留待后续。
