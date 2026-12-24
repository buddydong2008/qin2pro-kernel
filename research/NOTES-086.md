# NOTES-086 — E-086 指纹/ALS 内核绑定与使能来源静态核查（Android 9 设备快照，离线）

- 实验 ID / 日期 / 当前 commit：E-086 / 2026-12-24（Round 70）/ 基线 `f34f209c8629ef991e7db15dd6e74b4c9d1f9c58`（提交后见 git log）
- 主假设及可证伪条件：承接 E-085（C-155），核查 `microarray_fp`/`tcs3430` 在运行时 DT 节点 `status=disabled` 情况下仍被原厂加载的绑定/使能来源；若能在本机 Android 9 快照（kallsyms/sysfs/interrupts/getprop/dmesg/pstore）找到绑定证据则给出驱动类型与使能路径，否则标 UNKNOWN 并给出设备恢复后的最小取证命令。
- 对照组及已知状态：设备仍 `qin2pro offline`（transport_id:2404 @13:14 UTC+0800），fastboot 空；分区未变（E-056 recovery `bd31e489…`、boot `e0a0a46c…`、vbmeta `b8e0bf43…`）。E-085 已知三模块本体不在本地、基线树无源码、E-056 无对应配置项。
- 唯一因果变量 / 其余组件是否哈希相同：纯只读分析本机 2026-12-19 采集的 Android 9 设备快照（`qin2pro-local/logs/device/`）与 DT 文本（`qin2pro-local/work/dts/`）；未改内核源码/未构建/未刷写/未加载模块/未重启/未发声。
- 原厂/实验镜像 SHA-256 与大小：本轮无镜像产物。
- 构建环境、命令、退出码：无构建；命令为 `grep`/`sed`/`sha256sum` 只读检查（fl_bash）。
- 操作与真实设备身份/分区（脱敏）：仅 `adb devices -l`（offline）与 `fastboot devices`（空）。
- 预期结果：明确指纹/ALS 驱动的总线类型、probe 符号、运行时是否实例化设备/驱动目录、以及是否存在 IRQ/输入设备证据。
- 实际观察与完整日志链接：`research/evidence/2026-12-24/e086_fp_als_binding_static.txt`（5,910 B，sha256 `bab08ffbfb0ba9892fe00c3e3a9b93aa8987e384097cb5d5d19477ad029b1dee`）第 1-10 节。
- 结论：INCONCLUSIVE（绑定类型 OBSERVED；使能来源 UNKNOWN）
- 替代解释 / 局限：
  - `microarray_fp` 符号显示为 SPI+platform 驱动（`mas_plat_probe`/`mas_plat_remove`、`mas_finger_set_spi`/`ma_spi_change`、`mas_ioctl`/`mas_mmap`、`mas_work`/`mas_interrupt`），但运行时 `/sys/bus/platform/drivers` 无对应驱动目录，DT `fingerprint@0` 为 disabled 且位于根节点（无父总线），输入子系统无指纹设备；
  - `tcs3430` 符号显示为 i2c_driver（`tcs3430_probe`/`remove`/`suspend`/`resume`/`irq_handler`、`tcs3430_i2c_read.isra.9`、`als_*` sysfs），但运行时 `/sys/bus/i2c/devices` 无 `4-0039`（DT `tcs3430@39` disabled 未实例化）；
  - 快照 sysfs 采集清单（`sys_class` 仅含 i2c/devices、platform/drivers、backlight、input、leds、thermal 六段）可能不完整，且快照为 Android 11 GSI + vendor 9 混合，不能排除驱动以其他名字注册；
  - dmesg 仅保留 13157s 之后、pstore console 仅 804 B 8 行、pmsg 0 命中，无早期 probe 日志。
- 回退结果：无设备改动，无需回退。
- 下一步：设备恢复后从 `/vendor/lib/modules` 只读拉取 `microarray_fp.ko`/`tcs3430.ko`（及 `pvrsrvkm.ko`）到本地私有目录，查模块内字符串 `microarray`/`afs121`/`tcs3430`/`als_name`/`spi` 与模块 init 逻辑，并只读查看 `/vendor/etc/init` 相关 rc；按 E-070 流程做 CRC/ABI 核对验证 H-087。
