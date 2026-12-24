# E-079 — BT/FM 自建模块运行时加载测试脚本与 probe 路径静态核查（准备，NOT_RUN）

实验 ID / 日期 / 当前 commit: E-079 / 2026-12-24 UTC+0800 / qin2pro-kernel main `e6a991a`

## 主假设及可证伪条件
- H-084（续 E-078）：E-078 自建的 `sprdbt_tty.ko`/`sprd_fm.ko` 在恢复后的 E-056 TWRP 上 `insmod` 成功，平台设备 `wcn_bt`/`wcn_fm` 完成 probe 并暴露对应接口（rfkill/ttyBT、`/dev/fm`）。
- 可证伪条件：`insmod` 返回错误（unknown symbol、Invalid module format、probe 失败等）；`/sys/bus/platform/devices/wcn_bt|wcn_fm/driver` 未绑定；dmesg 无 probe 成功日志；无 rfkill/ttyBT/misc fm 节点。

## 对照组及已知状态
- E-078：两模块对 E-056 `Module.symvers` 0 missing/0 mismatch，vermagic 相同，导入符号集与 vendor 模块一致（C-146）。
- 设备仍 `qin2pro offline transport_id:1`；本轮未加载模块、未刷写、未重启。

## 静态核查（源码：sprd_wcn_sipc @`9e96d958`；DT：dev_runtime.dts；config：E-056 resolved.config）
- BT `bluetooth/driver/tty-sipc/tty.c`：`late_initcall(stty_init)` 仅 `platform_driver_register(&stty_driver)`；of_match 为 `sprd,wcn_internal_chip`，`.name = "ttyBT"`。`stty_probe`（L540-610）先 `stty_parse_dt`（必需 `sprd,name`、`sprd,dst`、`sprd,channel`、`sprd,tx_bufid`、`sprd,rx_bufid`），随后 `stty_driver_init`（`tty_register_driver`）、`sbuf_register_notifier(dst, channel, rx_bufid, stty_handler, stty)`、`sysfs_create_group`、`rfkill_bluetooth_init(pdev)`。
- DT `wcn_bt`（dev_runtime.dts:5878-5885）具备全部必需属性：name=`ttyBT`、dst=3、channel=4、tx_bufid=0x0b、rx_bufid=0x0a；`wcn_fm`（L5887-5895）name=`fm`、dst=3、tx_channel=4、rx_channel=4、tx_bufid=0x0e、rx_bufid=0x0d。
- BT `rfkill.c:39-48`：`rfkill_bluetooth_init` 仅 `rfkill_alloc/rfkill_init_sw_state(false)/rfkill_register`；只有 rfkill 的 `set_block` 才调用 `start_marlin(WCN_MARLIN_BLUETOOTH)` 或 `stop_marlin(...)`。因此单纯 `insmod` 不应触发 WCN 固件启动。
- FM `fm/driver/fm_sipc/fmdrv_ops.c:295-390`：`late_initcall(init_fm_driver)` → `platform_driver_register(&fm_driver)`；`fm_probe` 解析 DT 必需字段（name/dst/tx_channel/rx_channel/tx_bufid/rx_bufid），然后 `sbuf_register_notifier(...)` 与 `misc_register(&fm_misc_device)`（`FM_DEV_NAME="fm"`，`fmdrv.h:26`）。`sprd,lna_gpio`/`sprd,ana_inner` 在 DT 中缺失，但 `of_property_read_u32` 返回值被忽略，`devm_kzalloc` 结构体字段保持 0。单纯 `insmod` 不调用 `start_marlin`；FM open/ioctl 才可能触发。
- E-056 配置：`CONFIG_SC23XX=y`、`CONFIG_SC2342_INTEG=y`、`CONFIG_WCN_PLATFORM=y`、`CONFIG_WCN_SIPC=y`、`CONFIG_SPRD_SIPC_SWCNBLK=y`、`CONFIG_WCN_BOOT is not set`；`start_marlin`/`stop_marlin`/`wcn_get_aon_chip_id` 均在 E-056 `vmlinux.nm` 与 symvers 中。`start_marlin` 实现位于 `drivers/misc/sprdwcn_bsp/sc23xx/boot/wcn_integrate_boot.c:1025`，经 `start_integrate_wcn` 触发 WCN 上电/固件；其运行时可用性需在 E-073 同一 WCN 环境验证。
- 清理注意：`stty_remove`（tty.c:612-633）未调用 `rfkill_bluetooth_remove`，成功加载后避免仅 `rmmod sprdbt_tty` 造成残留 rfkill 对象；恢复 clean 状态应重启。

## 脚本（本轮新增，仅准备）
- `scripts/e079_bt_fm_insmod_test.sh`（3,110 B，sha256 `40eaeb511b962762876b3263507a8c76bc86962c09b13c5c069685bfa1fa9048`），`bash -n` 通过。
- 行为：先在 `/data/local/tmp/e079_run/result.txt` 记录 uname/cmdline/pm_test/已加载模块/rfkill/设备节点；要求 `/data/local/tmp/e078/{sprdbt_tty.ko,sprd_fm.ko}` 为 E-078 自建模块，不在则中止；依次 `insmod sprdbt_tty.ko`、`insmod sprd_fm.ko`，各 sleep 1；保存 dmesg 全量/过滤（stty/bluetooth/rfkill/marlin/wcn/sprd_fm/probe 等）、`/proc/modules`、`/sys/class/rfkill/rfkill*`（name/type/state/soft）、`wcn_bt`/`wcn_fm` driver 绑定、`/sys/class/tty/ttyBT*`、`/dev/fm`、`/sys/class/misc/fm/dev`、`/proc/misc` 与 `/proc/interrupts`；不做 rfkill/FM open 或功率切换。
- 预计执行命令（设备恢复且 clean E-056 platform A/B 完成后）：push 两个 E-078 `.ko` 到 `/data/local/tmp/e078/`、push 脚本到 `/data/local/tmp/`，再 `adb -s qin2pro shell 'sh /data/local/tmp/e079_bt_fm_insmod_test.sh /data/local/tmp/e079_run'`，pull 结果目录。

## 预期结果
- 两模块 `insmod` RC=0；`wcn_bt`/`wcn_fm` 的 driver 链接存在；dmesg 出现 `stty_probe`/`rfkill_bluetooth_init`、`marlin2 FM driver`/`fm: after parse device tree...`/`fm_init success`；出现 bluetooth rfkill 与 `/dev/fm`。

## 实际观察与完整日志链接
- 本轮仅静态核查与脚本编写；未实机执行（NOT_RUN）。

## 结论: NOT_RUN（静态准备 PASS）
- 静态上 DT 必需属性、SIPC/平台配置与符号依赖均具备；运行结果待设备恢复后验证。H-084 保持 HYPOTHESIS；静态补充可登记 C-147（OBSERVED，源码/DT 静态）。

## 替代解释 / 局限
- `sbuf_register_notifier` 依赖 WCN SIPC 已初始化；虽然 E-056 内置 `CONFIG_SPRD_SIPC_SWCNBLK=y`，但运行时通道状态尚未实际检查。
- 若 `insmod` 成功但 `rfkill` 初始状态或 `/dev/fm` 节点未出现，需区分是 `sbuf_register_notifier` 失败、probe 顺序问题还是 DT/驱动字段不匹配。
- 未切换 rfkill/FM open，因此不验证 `start_marlin` 固件加载、SIPC 数据面或 Android HAL。

## 回退结果
- 无设备变更；脚本与说明仅仓库文本。

## 下一步
1. 设备恢复后先完成 E-077/clean E-056 platform A/B 与 pstore 采集，避免模块/SIPC 混杂。
2. 在 clean E-056 上执行本脚本；若通过，再设计单变量 rfkill/FM 打开测试并观察 `start_marlin` 与 WCN 固件日志。