# NOTES-036 — E-036：在 spidev 中复原 stock Silead SPI IR 扩展并隔离构建（2026-12-21）

实验 ID / 日期 / 当前 commit：E-036 / 2026-12-21 / 4fa2cfc27201b81279146badc424bd11f4243c63（E-035 文档提交）。

## 主假设及可证伪条件
- 主假设（H-047）：stock 12117 的 9 个 `get_ir_dts_info`/`ir_*`/`test_ir` 文本符号来自 `drivers/spi/spidev.c` 的厂商扩展（新增 `Silead,silead_fp` of_match、IR `test`/`ir` sysfs、GPIO/regulator/wakelock、`silead_fp_dev` 设备名、`sileadfp` chrdev），而非独立源文件；在基线 `spidev.c` 复现该扩展并在 `CONFIG_SPI_SPIDEV=y` 下 clean 构建，可补齐 IR 缺失组并使 spidev 文本符号规范化集合与 stock 一致。
- 可证伪条件：E-036 构建后 9 个 IR 符号仍缺失、IR base-absent 组仍存在、spidev 规范化符号集与 stock 不一致，或 clean 补丁/构建失败。E-036 的 9 符号/规范化集合成立，故仅否证运行时可用的推论不作静态等价声明。

## 输入与基线
| 输入 | 路径/commit | SHA-256 |
|---|---|---|
| 基线树 | Hadenix `android_kernel_zte_sc9863a` 4.4.147 @ `02656cbf2b9dfde4bbfc8fe584a02e25943d2144` | — |
| 基线 spidev.c（git index LF） | `qin2pro-kernel-tree/drivers/spi/spidev.c`（工作树 CRLF 766c8dc5…；patch 基于归一化 LF） | — |
| stock 12117 vmlinux ELF | 私有 `qin2pro-local/work/e027/stock_12117_vmlinux.elf`（19,019,574 B） | `57468574644541896b15fcc73a68d62dd04a4ff62a4ac2160eb44cc393a6b2e3` |
| stock 12117 nm | 私有 `qin2pro-local/work/e010_cmp/stock_12117_vmlinux.nm` | `468eec660518a4925be2f99380ea66cf556d925d50241b87d077ecc621d608f2` |
| 设备 kallsyms | 私有 `qin2pro-local/logs/device/kallsyms` | `e5a5bd998a954c5364d76348422ad1ddf8c779c41ed7a8589b10e38f37ad77a7` |
| E-034 nm | `logs/E-034/vmlinux.nm` | `39afd67e4f0b28cac8da5ac302819084ab412de8e2a763d9e4e61048f22643cd` |

## 对照 / 唯一因果变量 / 构建
- 对照组：stock 12117 ELF（反汇编/字符串/数据布局）、设备 kallsyms、E-034 候选（SPIDEV=y，无 Silead 扩展）。
- 唯一因果变量：补丁 `kernel/patches/0012-spi-spidev-add-silead-ir-extension.patch`（LF-only，0 CRLF，246 行，6,412 B，sha256 `1f42734a61e7283c93f5167b9d49ac96f1c43b1d04b581568f5a3a010f219f91`）修改 `drivers/spi/spidev.c`；clean-e036 = 基线 `02656cbf` + 补丁 0001..0012，配置 `qin2pro_fts_v22_defconfig`（与 E-034 相同，含 `FTS_V2_2=y/V3=n`、`CONFIG_SPI_SPIDEV=y`），其余工具链/环境同 E-034。
- 构建环境：VM los-b1（johnsmith gcloud，`cloud-idle/project-build.sh --project qin2pro`），LineageOS AOSP GCC 4.9 aarch64-linux-android-4.9，`ARCH=arm64`，`LOCALVERSION=`，`KBUILD_BUILD_TIMESTAMP="2026-12-22 00:00:00 UTC"`，`KBUILD_BUILD_USER=builder`，`KBUILD_BUILD_HOST=qin2pro-build`，`KBUILD_BUILD_VERSION=1`；命令 `make O=$OUT LOCALVERSION= qin2pro_fts_v22_defconfig; make O=$OUT LOCALVERSION= olddefconfig; make O=$OUT LOCALVERSION= -j$(nproc) Image modules`。
- 退出码/日志：`BUILD_RC=0 WARNINGS=0 ERRORS=0`，defconfig warning 0，kernel release 4.4.147；`logs/E-036/build.log` 完整保存。

## stock 静态来源与实现要点（私有 ELF，反汇编证据 `logs/E-036/stock_ir_disassembly.txt`）
- `spidev_dt_ids` @ `0xffffff8008a22b00` 含三项 `rohm,dh2228fv`、`lineartechnology,ltc2488`、`Silead,silead_fp`；`spidev_spi_driver` 使用该表并通过 `driver.pm` 指向 `spidev_pm_ops`（suspend=`ir_suspend`，resume=`ir_resume`）。
- 9 个 IR 文本符号位于 stock `0xffffff8008571e10..0xffffff80085737dc` 一带：`test_ir`、`ir_thread_func`、`test_store`、`test_show`、`ir_store`、`ir_show`、`ir_resume`、`ir_suspend`、`get_ir_dts_info`；均为本机逆向所得（公开搜索不再找到同源码）。
- `spidev_probe` 调用 `get_ir_dts_info(spi)`（读取 `en_gpio`、`ir_power`，设置 GPIO 输出高、regulator 2,800,000 uV 并使能），以固定名 `silead_fp_dev` 调 `device_create`，创建 `test`/`ir`（0640）两个 sysfs 属性，并初始化 `ir_wakelock`。`spidev_init` 以 `register_chrdev(SPIDEV_MAJOR, "sileadfp", ...)` 注册，stock 无 `spidev_exit` 符号。
- 候选实现（补丁 0012）：`spidev_dt_ids` 增加 `Silead,silead_fp`；新增全局 `ir_dev`/`ir_led_test_count`/`ir_thread`/`ir_wakelock`/`ir_en_gpio`/`ir_power` 及 9 个函数和 `spidev_pm_ops`；`test_ir` 向 SPI 发送 8 字节 `0xff`（`spi->max_speed_hz=30400`）；`ir_thread_func` 每 500 ms 调 `test_ir` 并递增计数；删除 `spidev_exit`/`module_exit` 以对齐 stock；`spidev_init` 的 chrdev 名改为 `sileadfp`。

## 实际观察（全部来自本轮实测/脚本）
- 构建：clean-e036 应用 0001..0012 成功；`BUILD_RC=0 WARNINGS=0 ERRORS=0`；release 4.4.147；`resolved.config` 109,160 B sha `9ac7f0b2e1ee745d9d0209154bc9e0fe0944d11c6d810020ab3bf65008f89751` 与 E-034/E-032 完全相同（diff 仅 `CONFIG_SPI_SPIDEV=y` 对 E-032）。
- 产物：`Image` 17,269,472 B sha `17e6bf01e29c174e3dc5907d37ce888ea4c22a8da62e95a3c23e1ddff115c946`；`Image.gz` 6,986,989 B sha `e962729e2fdbe60d2e72dae5cc86d2731ce02435f80f952b629c781b711123a4`；`vmlinux` 192,743,648 B sha `a4a9ab2c3d38842e11459f77b513fd793adeaa66e47d07998cd74a85eb4de853`；`vmlinux.nm` 4,048,059 B sha `17aad888ba66772089e1e7f7fcded0d04b8eb92823026ccb64953ca5d052ef0c`；`leds-sprd-bltc-rgb.ko` 266,344 B sha `1b8cbf13…`、`sprd_vibrator.ko` 234,272 B sha `c8368e11…`，vermagic 均 `4.4.147 SMP preempt mod_unload modversions aarch64`。大产物留 VM `out/E-036/` 与 `out/e036-ir/`。
- 9 个 IR 文本符号全部出现（候选地址）：`get_ir_dts_info` `ffffff8008578ab8 T`；`ir_resume` `ffffff8008577e28 t`；`ir_show` `ffffff80085777f0 t`；`ir_store` `ffffff80085774f0 t`；`ir_suspend` `ffffff8008577e8c t`；`ir_thread_func` `ffffff8008577750 t`；`test_ir` `ffffff8008577628 t`；`test_show` `ffffff80085777d8 t`；`test_store` `ffffff80085777b8 t`。stock/设备同名 9 个符号亦存在；E-034 无这些符号。
- spidev 文本符号：E-036 14 行/13 唯一名/12 规范化名，与 stock/设备规范化集合相等（missing/extra 均 []）；仅 `spidev_get_ioc_message.part.6`、`spidev_ioctl.part.7` 的 part 后缀对 stock `.part.7`、`.part.8` 不同。相对 E-034：新增 23、移除 5（含 `spidev_exit` 移除）。
- 字符串：`ir-strings.txt` 11 条全部命中（`Unable to get ir en gpio`、`failed to create thread,err %ld`、`kmalloc err!`、`ir_en_gpio`、`ir_led_test_count`、`ir_led_test_count=%lld`、`ir_power`、`ir_red_test`、`ir_wakelock`、`silead_fp_dev`、`sileadfp`）。
- 缺失符号对齐：`scripts/missing_source_reconcile.py` 对 E-036 重跑：candidate text unique 39,752；设备 built-in missing total 171 = clone-suffix-only 21 + base-absent 150；剩余分组 F2FS 6、HEADSET 4、I2C 4、MIR3DA 56、NSA 4、STK 65、UNCLASSIFIED 9、VMA 2；`IR` 组和 `SPIDEV` 组消失（E-034 missing 180→E-036 171）。
- 静态核对脚本 `scripts/ir_extension_static.py`：输入 stock nm/设备 kallsyms/E-034 nm/E-036 nm/补丁 0012/基线 spidev.c，输出上述符号、patch markers、strings 与 delta；`py_compile` 通过，输出 `research/evidence/2026-12-21/e036_ir_extension_static.txt`。证据：`e036_build_summary.txt`、`e036_symbol_diff.txt`、`e036_ir_extension_static.txt`、`e036_missing_reconcile.txt`。

## 结论
- **PASS（构建/静态）**：H-047 成立——在基线 spidev.c 复原 Silead SPI IR 扩展后，clean 构建成功且 9 个 IR 缺失符号全部出现、IR base-absent 组消除、spidev 规范化符号集与 stock/设备相等；设备 built-in missing 180→171。
- **未证明**：`test_ir`/`ir_thread_func`/`ir_store`/`ir_show`/`ir_suspend`/`ir_resume`/`get_ir_dts_info` 与 stock 指令级等价、sysfs 行为、GPIO/regulator/wakelock 时序、SPI 传输/IR 硬件功能、probe 成功、IRQ/数据路径、bootloader 接受性全部 UNKNOWN（runtime NOT_TESTED）。

## 替代解释 / 局限与已知偏差
- stock `test_ir` 在 `kmalloc(8000)` 失败时继续执行（按反汇编会解引用空指针）；候选在 kmalloc 失败时安全提前返回 `-ENOMEM`，属于有意偏差，非 stock 精确复刻。
- 候选 `ir_suspend`/`ir_resume`/`get_ir_dts_info` 的 KERN 日志级别与 printk 文本按反汇编近似；stock 实际控制字节部分为 `0x03`/`0x06`，未逐条逐字节核对。
- spidev 符号 part 后缀 `.part.6/.part.7` vs stock `.part.7/.part.8` 反映内联/编译器差异；未做 spidev 全函数反汇编归一化对照，不能宣称逐指令等价。
- 仅构建/静态/反汇编：未加载模块、未运行/启动、未重封 boot、未连接/写/刷写/重启设备；runtime NOT_TESTED。
- 剩余 171 missing 仍包括 MIR3DA/STK/NSA 等厂商私有驱动，I2C 等源码缺失；E-036 只解决 spidev+IR 扩展组，不代表其它子系统已复原。

## 回退 / 下一步
- 回退：补丁 0012 为纯源码补丁，可在 clean 树 `git apply -R` 或丢弃 clean-e036 工作树；未触及设备或 boot 分区，无实机回退需求。
- 下一步：P2 可继续核对 stock `spidev_probe`/`spidev_init` 与 E-036 的静态差异（非关键路径）或转向其他私有驱动缺失（MIR3DA/STK/NSA）；P3 仍等待用户 m04849 要求的 recovery→Android 重启循环确认与方案 B（recovery+vbmeta）写入窗口授权。
