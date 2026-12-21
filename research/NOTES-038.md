# NOTES-038 — SPRD MIR3DA 加速度计移植与隔离构建（E-038）

- 实验 ID：E-038 / 日期：2026-12-21（UTC 构建日期 2026-12-22 00:00:00）/ 当前基线：Hadenix 4.4.147 @02656cbf2b9dfde4bbfc8fe584a02e25943d2144 + 补丁 0001..0013
- 主假设（H-049）：把 E-037 定位的 SPRD SC9832E `mir3da_core.c` / `mir3da_cust.c`（保留 GPL-2.0 头）适配进 Hadenix 4.4.147 基线并启用 `CONFIG_INPUT_MIR3DA_I2C=y`，可以在 clean 基线上编译通过、补齐 stock/设备的 MIR3DA/NSA 内置文本符号并恢复 `NSALEVEL` 等 `nsa_*` 族，而不破坏既有 FTS/AW87339/SPIDEV 配置与产物流程。
- 可证伪条件：若补丁 0013 不能在 clean baseline 应用/构建；或 `vmlinux.nm` 没有出现 `mir3da_*`/`NSA_*` 符号；或 resolved config 引入除 `CONFIG_INPUT_MIR3DA_I2C` 外的差异；或镜像/模块生成失败，则假设降级/拆分。

## 对照组及已知状态
- 对照候选：E-036 产物（clean-e036 @02656cbf + 0001..0012，GCC 4.9）：`Image` 17,269,472 B sha `17e6bf01e29c174e3dc5907d37ce888ea4c22a8da62e95a3c23e1ddff115c946`、`vmlinux.nm` sha `17aad888…`、`resolved.config` 109,160 B sha `9ac7f0b2…`；候选相对设备 built-in `missing=171`（clone-only 21 + base-absent 150），其中 MIR3DA 56 / NSA 4 / STK 65 等缺口。
- 符号 oracle：stock 12117 nm（私有 `qin2pro-local/work/e010_cmp/stock_12117_vmlinux.nm` sha `468eec66…`）与设备 kallsyms（sha `e5a5bd99…`）的文本符号集相等，均含 56 个 `mir3da_*` 与 4 个 `NSA_*`。
- 候选源（私有，不入库）：`qin2pro-local/work/e037/cand/` 下 SPRD SC9832E @0575b83b 的 `sprd_mir3da_core.c`（55,590 B sha `65a3fd7f…`，1,894 行）、`sprd_mir3da_cust.c`（39,617 B sha `719596f8…`，1,530 行）、`sprd_mir3da_core.h`（9,712 B，295 行）、`sprd_mir3da_cust.h`（2,035 B，46 行）。

## 唯一因果变量
- 只新增补丁 `kernel/patches/0013-input-misc-add-sprd-mir3da-accelerometer.patch`（113,458 B / sha256 `1e4c85228104249b99fa45ac5e7519e1150895c2219e823389461326b5b2bafe` / LF-only 0 CRLF / 3,837 行）。
- 补丁改动：in-tree `arch/arm64/configs/qin2pro_aw87339_defconfig` 追加 `CONFIG_INPUT_MIR3DA_I2C=y`；`drivers/input/misc/Kconfig` 新增 `INPUT_MIR3DA_I2C`（tristate, depends on I2C, default n）；`drivers/input/misc/Makefile` 增加 `obj-$(CONFIG_INPUT_MIR3DA_I2C) += mir3da/`；新增 `drivers/input/misc/mir3da/{Makefile,mir3da_core.c,mir3da_core.h,mir3da_cust.c,mir3da_cust.h}`。
- 相对 SPRD 原始源的适配修改（均为编译/基线 API 适配，不改变核心算法）：删除基线不存在的 `<soc/sprd/board.h>` include；保持 `#define CONFIG_ZYT_GSENSOR_COMPATIBLE` 关闭（基线无 `CDC_Gsensor_Device_Id`/`zyt_info_s2` provider；并给 `exit_check_chip_failed:` label 加 `#ifdef CONFIG_ZYT_GSENSOR_COMPATIBLE` 包裹以消除 `-Werror=unused-label`）；把 zyt_info_s2 调用替换为 `pr_info` 打印。保留 GPL-2.0/spdx 头。
- 其余组件是否哈希相同：本项目 `kernel/configs/qin2pro_fts_v22_defconfig` 不动（仍是 E-022 快照）；clean 副本内由 post-0011 aw87339 defconfig 复制后再 `sed` 设置 `FTS_V2_2=y`/`FTS_V3=n`，因此实际构建配置由 resolved config 核对。

## 构建环境、命令、退出码
- VM：los-b1（johnsmith gcloud 账号 / project cloud-engine-4999），经 `cloud-idle/project-build.sh --project qin2pro` 执行；项目根 `/home/drq-b/projects/qin2pro`（`PROJECT_ROOT`/`PROJECT_SRC`/`PROJECT_OUT`）。
- 树：clean-e038 = Hadenix `02656cbf2b9dfde4bbfc8fe584a02e25943d2144` + 0001..0003（patches-e013）+ 0004（E-017）+ 0005..0007（E-025）+ 0008（E-028）+ 0009（E-029）+ 0010（E-032）+ 0011（E-034）+ 0012（E-036）+ 0013（E-038），全部 APPLIED。
- 工具链：`$PROJECT_ROOT/toolchain/aarch64-linux-android-4.9`（GCC 4.9.x 20150123 prerelease）；`ARCH=arm64`、`CROSS_COMPILE=$TOOLCHAIN/bin/aarch64-linux-android-`、`LOCALVERSION=`、`KBUILD_BUILD_TIMESTAMP='2026-12-22 00:00:00 UTC'`、`KBUILD_BUILD_USER=builder`、`KBUILD_BUILD_HOST=qin2pro-build`、`KBUILD_BUILD_VERSION=1`、`O=$PROJECT_OUT/e038-mir3da`。
- 命令：`make O=... qin2pro_fts_v22_defconfig`、`make O=... olddefconfig`、`make O=... -j$(nproc) Image modules`；脚本 `logs/E-038/e038_build.sh`（sha `47edae0a…`）。
- 结果：`BUILD_RC=0 WARNINGS=0 ERRORS=0`；`make kernelrelease` = `4.4.147`；第二次上传/构建成功（第一次因 `-Werror=unused-label` 失败，已在补丁中修复后重新上传，最终 sha 如上）。

## 产物与哈希（大产物留 VM，文本证据入库）
| 产物 | 大小 (B) | SHA-256 |
|---|---|---|
| Image | 17,286,880 | `a8d2b533dd0082d9476927702ecdf347c4f32589d407221c7fd32b44eadd950b` |
| Image.gz | 6,995,860 | `e5b98c984d756158bfbc6f4cf56f192ff09605ebf7dd4c17757aee4f1d544a5b` |
| vmlinux | 192,874,248 | `6045bde3de469c45ac97424406b3e3b7a2c82e8ab1b66427c06d1e255fd58e14` |
| vmlinux.nm | 4,052,216 | `8bc4a31174ffc997da6acaea36144a6c4d60e2926f1b007828ca1a951e6be8b5` |
| leds-sprd-bltc-rgb.ko | 266,352 | `9a8eb7fc916a4672c97f01ba5e9f086f868e6a33d7d1d101e7af3fd1cd17d5b0` |
| sprd_vibrator.ko | 234,280 | `5501efd29a351e06212b3736a01a8467cf808d6da77120d4ee3d06eccaf5f87b` |

- 两个模块 vermagic 均 `4.4.147 SMP preempt mod_unload modversions aarch64`。
- `logs/E-038/` 含 build.log、resolved.config、vmlinux.nm、mir3da-symbols.txt、symbols_added/removed_vs_e036.txt、modules-info/list、source-diff-stat、config_vs_e036.diff、README 与 SHA256SUMS（20 项全过）；`Image`/`Image.gz`/`vmlinux`/`.ko` 不入公库，保留 VM `/home/drq-b/projects/qin2pro/out/E-038/` 与 `out/e038-mir3da/`。

## 静态结果（配置 / 符号 / 缺失对账 / 绑定）
- 配置：`resolved.config` 109,186 B sha `b3fcdd9e0cb7e1a6e3e70f91090d5ee08500b268c0a5404fe0cc6fd05ae30395`；相对 E-036 仅多第 1618 行 `CONFIG_INPUT_MIR3DA_I2C=y`（diff 见 `research/evidence/2026-12-21/e038_config_vs_e036.diff`）；符号总增量 `symbols added=113, removed=0`。
- `mir3da_*` 文本符号（T/t/W/w）：stock 12117 与设备均 56 个且集合相等；E-038 候选 50 个名字、覆盖 stock/设备 41/56；缺 15 个：`mir3da_clear_step_data`, `mir3da_get_sm_enable`, `mir3da_get_step_data`, `mir3da_get_step_enable`, `mir3da_get_tilt_enable`, `mir3da_irq_init`, `mir3da_pm_resume`, `mir3da_pm_suspend`, `mir3da_set_sm_enable`, `mir3da_set_step_enable`, `mir3da_set_tilt_enable`, `mir3da_step_clean_show`, `mir3da_step_clean_store`, `mir3da_step_show`, `mir3da_step_work_func`；候选额外（不在 stock 56 名字中）9 个：`mir3da_chip_id_show`, `mir3da_delay_show`, `mir3da_delay_store`, `mir3da_exit`, `mir3da_resume`, `mir3da_soft_reset`, `mir3da_suspend`, `mir3da_temp_calibrate`, `mir3da_temp_calibrate_detect_static`。
- 相关 helper：stock 8 项 `cycle_read_xyz,get_address,i2c_smbus_read,i2c_smbus_read_block,i2c_smbus_write,msdelay,register_step_count_input,squareRoot`，E-038 覆盖 7/8，缺 `register_step_count_input`。
- `NSA_*`：stock/device/E-038 均 4/4（`NSA_NTO_auto_calibrate`, `NSA_NTO_calibrate`, `NSA_get_reg_data`, `NSA_interrupt_ops`），E-036 的 NSA 缺失组消失。
- 设备 built-in 缺失符号（`scripts/symbol_coverage.py` + `scripts/missing_source_reconcile.py` 重跑）：E-036 `171` → E-038 `119`；clone-only 21 不变；base-absent 150→98：F2FS-heuristic=6、HEADSET=4、I2C=1、MIR3DA=15、STK=65、UNCLASSIFIED=5、VMA=2。候选 text unique 39,814；`vmlinux.nm` 95,840 行。
- 设备树/绑定：`mir3da_cust.c` 使用 `DEVICE_CREATE_MODE=DEVICE_CREATE_BYPLATFORM`、`of_match` 表 `mir,mir3da`、`normal_i2c[]={0x27,0x26,I2C_CLIENT_END}`、`mir3da_driver.detect=mir3da_detect` 与 `.address_list=normal_i2c`；但 `research/evidence/2026-12-19/dev_runtime.dts` 中 `mir3da`/`mir,mir3da` 出现 0 次、i2c 地址 @26/@27 节点 0 个，说明未看到 DT 显式节点；真实 probe 路径（i2c detect/平台补充）UNKNOWN，runtime NOT_TESTED。

## 预期结果
- 构建/静态层面的预期（可在本轮验证）：补丁在 clean 基线可重放；GCC 4.9 构建 0 warning/0 error；resolved config 只多 `CONFIG_INPUT_MIR3DA_I2C=y`；`mir3da_*` 符号出现并较 E-036 减少缺失符号；NSA 4/4 补齐；既有 FTS/AW87339/SPIDEV 符号与配置不漂移。
- 运行时预期（本轮未测，须实机）：probe 绑定实际 I2C 地址、读取 chip id、IRQ/输入设备注册、xyz 数据/方向校准、suspend/resume 与计步功能。

## 实际观察与完整日志链接
- 构建日志：`logs/E-038/build.log`（120,060 B sha `8007699e…`）；defconfig/olddefconfig 日志；`research/evidence/2026-12-21/e038_build_summary.txt`（2,321 B sha `5afbe44c…`）。
- 符号/缺失证据：`e038_symbol_coverage.txt`（8,795 B sha `c68a902d…`，246 行）、`e038_missing_reconcile.txt`（7,768 B sha `6232f3e8…`，75 行）、`e038_mir3da_port_static.txt`（4,026 B sha `a0af6f58…`，55 行）；脚本 `scripts/mir3da_port_static.py`（sha `9cb13365…`，py_compile 通过）。
- 证据目录：`research/evidence/2026-12-21/SHA256SUMS` 46 项校验通过（最新大小/hash 见 MANIFEST §4ag）。

## 结论：PASS（构建/静态）；runtime NOT_TESTED
- 构建与静态层面：补丁 0013 在 clean baseline + 0001..0012 上成功应用，GCC 4.9 构建 0 warning/0 error；配置仅新增 `CONFIG_INPUT_MIR3DA_I2C=y`；`mir3da_*` 覆盖 41/56、NSA 4/4、整机 built-in 缺失从 171 降至 119；产物哈希、符号与缺失对账均有证据。
- 运行时层面：未加载模块、未运行/启动、未在设备上 probe/读数据/测中断或休眠唤醒；不得把符号补齐或编译成功当作传感器功能可用。

## 替代解释 / 局限
- `mir3da_*` 缺失 15 个与 helper 缺 1 个说明 SPRD SC9832E 源不是完整 stock 源；候选额外 9 个说明与 stock 64 个名字集不完全一致，可能是 BSP 版本/Android 定制差异，未做反汇编等价声明。
- DT 中无 MIR3DA 节点；驱动可能依赖 i2c detect 的 `normal_i2c` 地址列表，也可能需要后续板级 DTS 补充，实际 probe 路径 UNKNOWN。
- `CONFIG_ZYT_GSENSOR_COMPATIBLE`/`zyt_info_s2` 的关闭/替换是适配选择，与原厂商在完整 SPRD 平台上的行为可能不同；仅构建/静态证据，无运行时验证。
- E-038 只增加驱动源与配置，不修改项目 FTS v22 配置快照、不重封 boot.img、不写设备。

## 回退结果
- 回退 = 逆 apply `kernel/patches/0013-input-misc-add-sprd-mir3da-accelerometer.patch`（或在 clean-e038 树从 0012 状态重建）；不影响既有 0001..0012 补丁、构建流程或设备。未操作设备，无需设备回退。

## 下一步
1. 评估 MIR3DA 剩余 15 个符号与 `register_step_count_input` 的补全路径（继续寻源或按 stock 反汇编补齐），并在板级 DTS 层面核对是否存在 i2c 节点/别名。
2. E-039：按同样隔离流程移植 STK3x3x（STK 65 缺失组），随后继续处理 F2FS/HEADSET/I2C/UNCLASSIFIED/VMA 等剩余 base-absent。
3. P3 仍等待用户确认恢复链/操作窗口（m04849 要求先完成 recovery→Android 重启循环确认）；在此之前不写/不刷/不重启设备。
