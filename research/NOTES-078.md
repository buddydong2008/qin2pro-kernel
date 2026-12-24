# E-078 — BT/FM SIPC 驱动源寻访与针对 E-056 的 out-of-tree 构建（静态 ABI 对齐；运行时 NOT_RUN）

实验 ID / 日期 / 当前 commit: E-078 / 2026-12-24 UTC+0800 / qin2pro-kernel main `6449c98`（无内核树写入）

## 主假设及可证伪条件
- H-084：`KGVHub/sprd_wcn_sipc` @`9e96d9581881e6bcdbffc27f3076c83b58274ca6` 的 marlin2 BT/FM SIPC 驱动源，针对我们的 E-056 配置与 GCC 4.9 工具链构建后，模块 vermagic/导入符号集与 CRC 均与 E-056 内核 ABI 一致；在恢复设备后可加载并触发平台驱动 probe。
- 可证伪条件：构建失败；模块 vermagic 非 `4.4.147 SMP preempt mod_unload modversions aarch64`；对 E-056 `Module.symvers` 任一 `__versions` CRC 缺失/不匹配；导入符号集合与 vendor 模块不一致；运行时 insmod 失败或未注册设备。

## 对照组及已知状态
- 原厂/既有状态：E-056（自研内核 + TWRP recovery）缺少 `CONFIG_BT`，无 `sprdbt_tty.ko`/`sprd_fm.ko`；vendor 模块（E-070 本地私有）vermagic 相同但相对 E-056 `Module.symvers` 有 CRC mismatch：`sprdbt_tty` 40/70、`sprd_fm` 24/55（E-070 C-138）。
- 设备当前 `qin2pro offline transport_id:1`，本轮未上机、未 insmod。

## 唯一因果变量 / 其余组件是否哈希相同
- 变量：仅把 BT/FM 驱动源码替换为公开同代 marlin2 SIPC 源并针对同一 E-056 构建环境 out-of-tree 编译。
- 内核 Image/配置/ramdisk/DTB 均未改；设备分区未写。

## 源与构建环境
- 源：https://github.com/KGVHub/sprd_wcn_sipc main HEAD `9e96d9581881e6bcdbffc27f3076c83b58274ca6`（2026-10-22，自述从 `kanadenadi/android_kernel_sprd_sc9832e` 的 `drivers/misc/sprdwcn_bsp/sipc_modules` 导入）。本地 clone `C:/Users/drq-b/dsh/qin2pro-local/work/sprd_wcn_sipc`。
- 源文件：`bluetooth/driver/tty-sipc/{tty.c,rfkill.c,lpm.c,dump.c,alignment/sitm.c}`；`fm/driver/fm_sipc/{fmdrv_main.c,fmdrv_ops.c,fmdrv_rds_parser.c}`。BT `tty.c:476` `tty_register_driver`、`tty.c:601` `rfkill_bluetooth_init`、`rfkill.c:39` `start_marlin(WCN_MARLIN_BLUETOOTH)`、`tty.c:151` `wcn_get_aon_chip_id()`；FM `fmdrv_ops.c:357` `misc_register(&fm_misc_device)`，`of_match_table` 为 `sprd,wcn_internal_chip`。
- 构建：VM los-b1（`cloud-idle/project-build.sh --project qin2pro`），GCC 4.9.x 20150123，`ARCH=arm64`，E-056 配置/`build-gcc49`，源码在 `/home/drq-b/projects/qin2pro/out/e078/src`。命令：
  - BT：`make -C /home/drq-b/projects/qin2pro/src-e056 O=/home/drq-b/projects/qin2pro/out-e056/build-gcc49 ARCH=arm64 CROSS_COMPILE=/home/drq-b/projects/qin2pro/toolchain/aarch64-linux-android-4.9/bin/aarch64-linux-android- M=$E/src/bluetooth/driver BSP_BOARD_UNISOC_WCN_SOCKET=sipc LOCALVERSION= -j8 modules` → RC=0
  - FM：同上 `M=$E/src/fm/driver` → RC=0

## 原厂/实验镜像 SHA-256 与大小
- 无新内核镜像；仅模块与构建日志：
  - `qin2pro-local/E-078/sprdbt_tty.ko` 736,848 B sha256 `6fbae4f7ef0d3f599e4411ec85b20ce6469ced87182938c548de748c22c3f37a`
  - `qin2pro-local/E-078/sprd_fm.ko` 658,984 B sha256 `df84fb7a9c1b7189bc9c99902ae1339768e48ecc64f5a55cb3df2676ed73b0eb`
  - `E-078/logs/bt_build.log` 1,023 B sha256 `959fd0cae40336b6adb6cf829eef0abc1ea593e0aca0c70758f43042074f6ab7`
  - `E-078/logs/fm_build.log` 812 B sha256 `ae1f5441c65c79045c0c01b32ca5ff88988f0e75ea9db1622ac884f41e553fb0`

## 操作与真实设备身份/分区
- 无实机操作（设备 offline）。仅本地静态检查：`work/check_ko_crc.py` 对照 E-056 `Module.symvers`（8,272 entries，`module_layout` `0xe76c9f7d`）；`work/inspect_ko.py` 读 vermagic/依赖/导入符号。

## 预期结果
- 两模块构建成功；vermagic 为 `4.4.147 SMP preempt mod_unload modversions aarch64`；`__versions` 对 E-056 0 missing / 0 mismatch；导入符号集与 vendor 模块一致。

## 实际观察与完整日志链接
- 构建 RC：BT=0，FM=0（日志已收）。
- `check_ko_crc.py`：`sprdbt_tty.ko total 70 missing 0 mismatch 0`；`sprd_fm.ko total 55 missing 0 mismatch 0`。
- `inspect_ko.py`：BT `undef_total 69`、relevant `start_marlin stop_marlin wcn_get_aon_chip_id`、versions 70、depends= ；FM `undef_total 54`、relevant `start_marlin stop_marlin`、versions 55、depends=；二者类 EM_AARCH64、license GPL。
- DT 节点（`dev_runtime.dts`）：`wcn_bt` L5878-5885（compatible `sprd,wcn_internal_chip`，`sprd,name ttyBT`，dst3/channel4，tx_bufid 0xb/rx_bufid 0xa）；`wcn_fm` L5887-5895（同 compatible，`sprd,name fm`，tx/rx_channel 4，tx_bufid 0xe/rx_bufid 0xd）；`cpwcn_btwf` L5761-5792（`sprd,integrate_marlin`，`wcnmodem` 0x178000）；`spipe_cpwcn`/`sipc@88180000` 在 L5827-5843。
- 配置（E-056 resolved.config 与 stock device config 一致）：`# CONFIG_BT is not set`、`CONFIG_RFKILL=y`、`CONFIG_RFKILL_PM=y`、`# CONFIG_WCN_BOOT is not set`、`CONFIG_WCN_PLATFORM=y`、`CONFIG_WCN_SIPC=y`、`# CONFIG_RFKILL_GPIO is not set`。
- 证据：`research/evidence/2026-12-24/e078_bt_fm_build.txt`（6,412 B，sha256 见 SHA256SUMS）。

## 结论: PASS（仅静态构建与 ABI 对齐） / 运行时 NOT_RUN
- BT/FM 模块针对 E-056 可重复构建成功，导入符号与 CRC 对 E-056 内核 0 missing/0 mismatch，消除了 vendor 模块的 ABI mismatch 障碍（E-070 的 40/70、24/55）。
- 运行时是否可加载、rfkill/ttyBT/fm 设备与固件下载是否正常尚未验证；H-084 目前为 HYPOTHESIS（静态部分已满足）。

## 替代解释 / 局限
- 公开源可能来自同代但不同板型（sc9832e marlin2 SIPC 通用层）；probe 实际依赖 DT compatible/平台设备、WCN 固件与 `start_marlin` 状态，静态对齐不保证运行成功。
- `CONFIG_BT` 未启用意味着 `bluetooth` 内核子系统/HCI 栈不在 E-056 中；该 `sprdbt_tty` 为 TTY+rfkill 平台驱动，可能绕开 `CONFIG_BT`，但 Android 蓝牙 HAL 也需要配套 userspace。
- FM 模块使用 `misc_register` 与 `/dev/fm` 节点，未测试与 `sprd_fm` 用户态接口的兼容性。

## 回退结果
- 无设备/内核变更，无需回退；模块仅本地工作产物（未入库，vendor/私有镜像不入库）。

## 下一步
1. 设备恢复（用户长按电源 ~10 s）后先跑 `scripts/capture-after-reboot-pstore.sh` 只读采集，确认 pm_test=none 与三分区哈希，再做 clean E-056 platform A/B（H-083）。
2. 之后只读挂载 `/vendor`、`insmod` 新构建的 `sprdbt_tty.ko`、`sprd_fm.ko`，检查 dmesg、`/sys/class/rfkill`、`/dev/ttyBT*`、`/dev/fm`、`/proc/interrupts`；先不加载 vendor 模块以免 CRC 拒绝。
3. 若 probe 成功，再评估 WCN 固件/SIPC 通道与 Android HAL；若设备仍 offline，等待用户强制重启，窗口外不做发声测试。