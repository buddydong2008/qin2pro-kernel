# NOTES-016 — E-016 设备 built-in 符号覆盖与候选缺口分类（离线静态）

## 实验 ID / 日期 / 当前 commit
- 实验 ID：E-016；日期：2026-12-19。
- 当前 commit：项目仓库 HEAD `f133765dcf37ec722eb4bd5f670b3225ca2c061f`（E-015 收尾）；本次新增 `scripts/symbol_coverage.py`、`research/evidence/2026-12-19/e016_symbol_coverage.txt`、本记录及文档更新随 E-016 提交。
- 阶段：P2/P4 离线符号审计（无构建、无实机操作、未刷写/未重启/未启动）。

## 主假设及可证伪条件
- H-027：设备运行内核的 built-in `kallsyms` 文本符号集合可与原厂 12117 `vmlinux.nm` 文本符号集合直接对照（若两者完全相等，则其可作为设备 built-in 符号 oracle）；候选 E-010 `vmlinux.nm` 相对设备 built-in 的缺口可被确定性统计并按 clone 后缀/名字前缀分类。
- 可证伪条件：stock 12117 文本符号集合与设备 built-in 不相等；或脚本重跑得到不同计数/集合；或缺失符号不能按声明的规则被分成可复核的类别。

## 对照组及已知状态
- 设备 built-in oracle：`C:/Users/drq-b/dsh/qin2pro-local/logs/device/kallsyms`（此前实机只读采集；本次仅本地读取）。只取类型 `T/t/W/w` 且无 `[module]` 符号。
- 候选：`C:/Users/drq-b/dsh/qin2pro-local/E-010/E-010/vmlinux.nm`（E-010 构建产物；源树为 Hadenix 4.4.147 `02656cbf` + 0001/0002/0003 规范化等价树）。
- stock oracle：`C:/Users/drq-b/dsh/qin2pro-local/work/e010_cmp/stock_12117_vmlinux.nm`（q2p 国际版 build 12117 内核符号恢复结果）。
- 已知状态：E-007/E-013 已证明设备原厂配置与候选构建配置同源（设备 `/proc/config.gz` 与两版原厂 boot 内嵌 IKCONFIG 一致，C-034）；但静态配置一致不保证驱动源码/符号/运行时等价。

## 唯一因果变量 / 其余组件是否哈希相同
- 本次不构建、不修改设备、不修改输入树；唯一操作是固定输入文件上的确定性集合比较，属于观察性静态审计，不是运行实验。
- 输入文件大小与 SHA-256 均记录在证据报告头部；脚本与证据哈希见下。

## 构建环境、命令、退出码
- 无构建。本地 Python 脚本（`scripts/symbol_coverage.py`，`python -m py_compile` 通过）：
```bash
python scripts/symbol_coverage.py \
  --device-kallsyms C:/Users/drq-b/dsh/qin2pro-local/logs/device/kallsyms \
  --candidate-nm C:/Users/drq-b/dsh/qin2pro-local/E-010/E-010/vmlinux.nm \
  --stock-nm C:/Users/drq-b/dsh/qin2pro-local/work/e010_cmp/stock_12117_vmlinux.nm \
  > research/evidence/2026-12-19/e016_symbol_coverage.txt
```
- 退出码 0；报告 411 行。

## 产物哈希与输入参数
- `scripts/symbol_coverage.py`：sha256 `6f5d38cd95e6b0f11826b47a09ad6b4b15ece3b58d9b5d548092155c1a2c7427`。
- `research/evidence/2026-12-19/e016_symbol_coverage.txt`：sha256 `696e2513523e8fe6c01affdee106150cafc1020699c9b5c13d4ff61b9a5dabec`。
- 输入：device kallsyms 1,906,498 B sha256 `e5a5bd998a954c5364d76348422ad1ddf8c779c41ed7a8589b10e38f37ad77a7`；candidate nm 4,051,766 B sha256 `8524c8e7277efa5f81b194f1ebab5eb0f6af01b62ca0b58c9d4a65dc00cf0d60`；stock nm 1,486,094 B sha256 `468eec660518a4925be2f99380ea66cf556d925d50241b87d077ecc621d608f2`。

## 操作与真实设备身份/分区（脱敏）
- 无实机操作；未连接设备、未读写分区、未重启；仅使用已落盘的 kallsyms/nm 文本文件。

## 预期结果 / 实际观察
- 预期：若 stock oracle 成立，则 stock 12117 文本符号集合与设备 built-in 完全相等，否则报告差集；候选缺口按确定性规则分类。
- 实际计数：
  - device all text unique 39,131（T=16,313、W=150、t=32,496）；built-in text unique 36,869；module text unique 2,262（模块行 11,281；计数前列 pvrsrvkm 9088、sprdwl_ng 1179、sprd_fm 464、sprdbt_tty 157、tcs3430 137、microarray_fp 123、leds_sprd_bltc_rgb 104、sprd_vibrator 29）。
  - candidate text unique 39,705（all nm names 93,580）；stock 12117 text unique 36,869（all nm 36,870）。
  - **stock_12117 == device_builtin：True；双向差集均 0**。
  - candidate vs device built-in：missing 220，candidate_only 3,056。
- missing 220 分解：
  - clone-suffix-only 20（base 存在于候选，仅 `.part/.isra/.constprop` 编号或无后缀不同）：`__get_node_page.part.36`、`__split_vma.isra.46`、`add_fsync_inode.isra.18`、`binder_update_page_range.part.11`、`can_vma_merge_before.part.42`、`dpu_epf_set.constprop.11`、`f2fs_grab_read_bio.isra.50`、`f2fs_mpage_readpages.isra.52`、`f2fs_ra_node_page.part.35`、`f2fs_write_failed.isra.46`、`gray.constprop.63`、`hook_gpio_pulse_control.constprop.1`、`punch_hole.part.34`、`shex_to_int.constprop.0`、`sprd_dcamint_ebd_done.part.1`、`sprd_headset_power_get.part.20`、`vbc_eq_enable.isra.56`、`vbc_mixer_mux_sel_put.isra.53`、`vbc_mixer_out_sel_put.isra.52`、`vma_wants_writenotify.part.49`（完整映射见证据报告）。
  - 其余 base-absent 200 的前缀/已知名启发式分组（非源码级证明）：FTS 26、MIR3DA 56、STK 65、SPIDEV 12、IR-heuristic 9、F2FS-heuristic 6、NSA 4、HEADSET 4、I2C 4、AW87339 3、VMA 2、UNCLASSIFIED 9。
- FTS 细项：device 82，candidate 155，common 56，missing 26，candidate_extra 99。
  - missing 26：`fts_create_gesture_sysfs`、`fts_fwupg_auto_upgrade`、`fts_fwupg_check_state`、`fts_fwupg_get_vendorid`、`fts_fwupg_reset_to_boot`、`fts_fwupg_reset_to_romboot`、`fts_gesture_buf_show`、`fts_gesture_buf_store`、`fts_gesture_exit`、`fts_gesture_init`、`fts_gesture_readdata`、`fts_gesture_recovery`、`fts_gesture_resume`、`fts_gesture_show`、`fts_gesture_store`、`fts_gesture_suspend`、`fts_i2c_exit`、`fts_i2c_hid2std`、`fts_i2c_init`、`fts_i2c_read`、`fts_i2c_read_reg`、`fts_i2c_write`、`fts_i2c_write_reg`、`fts_lic_upgrade`、`fts_pram_write_init`、`fts_ts_interrupt`。
  - 源码定位：bringup 配置 `kernel/configs/qin2pro_bringup_defconfig:1517-1521` 为 `ZTE_TOUCHSCREEN=y`、`TS_FIRMWARE="firmware_default"`、`TOUCHSCREEN_FTS_V2_2=n`、`TOUCHSCREEN_FTS_V3=y`；V3 default `firmware_config/firmware_default/focaltech_config.h:144/150/156` 为 `FTS_GESTURE_EN 0`、`FTS_ESDCHECK_EN 0`、`FTS_TEST_EN 1`。V3 的 `fts_irq_handler`（`focaltech_core.c:684`）、`fts_gesture_init`（`focaltech_gesture.c:421`）、`fts_fwupg_auto_upgrade/check_state/get_vendorid`（`focaltech_flash.c:1665/579/1692`）与设备符号名/集合并不一致；而 V2_2 有 `fts_ts_interrupt`（`focaltech_core.c:1225`）、`fts_i2c_read`（`focaltech_i2c.c:71`）、`fts_i2c_init`（`focaltech_i2c.c:219`），其 default 配置 `FTS_GESTURE_EN 1`（`firmware_config/firmware_default/focaltech_config.h:131`）。
  - device `fts_crc16_calc_host`、`fts_ft8006p_get_hlic_ver`、`fts_ft8006p_upgrade_mode` 等 V3-only 特征仍存在（C-039/H-018 的子集事实不变）；但完整 FTS 符号集既不等于当前 V3 default 构建，也不等于 V2_2 符号集 ⇒ stock 使用的是包含 FT8006P 升级代码但 API/符号布局不同的厂商实现，不能仅靠当前 Hadenix V3 配置视为等价。
- AW87339 细项：missing 的 3 个符号为 `aw87339_abrcv_cfg_loaded`、`aw87339_drcv_cfg_loaded`、`aw87339_rcvspk_cfg_loaded`。`kernel/patches/0002-sound-soc-codecs-add-aw87339-driver.patch:4510/4565/4619` 原定义三回调；`kernel/patches/0003-e010-aw87339-receiver-and-board-hook.patch:425/492/575` 删除这三组回调及 firmware override 路径，改为 `aw87339_*_reg_val()` 直接取值；候选因此相对 stock 缺少 3 个 `*_cfg_loaded`。运行时是否影响音频、固件更新/模式切换行为 NOT_TESTED（H-021 OPEN）。
- SPIDEV 细项：设备 built-in 有 12 个 `spidev_*` 文本符号（open/read/write/ioctl/message/sync/probe/remove/init/compat_ioctl 及 clone），候选 0；设备 stock defconfig `qin2pro_stock_defconfig:1750` 却是 `# CONFIG_SPI_SPIDEV is not set`（E-010 resolved 同）。stock config 键与 Hadenix 树 Kconfig 语义不能机械对齐，配置语义映射仍 UNKNOWN。
- 其他：设备 built-in 缺失群中 MIR3DA 56、STK 65、IR-heuristic 9、NSA 4、HEADSET 4 等尚无当前树内对应源码/配置的逐项映射；指向对应符号的 Hadenix 源码 glob 未找到 `stk3x3*`/`mir3da*` 文件；这只是静态线索，不能断言股票源码中不存在或硬件未使用。

## 结论 / 替代解释 / 局限
- 结论：**PASS（静态审计可复现）**：stock 12117 文本符号集合与设备 built-in 完全相等（oracle 成立）；候选 E-010 的 missing 220 / candidate_only 3,056 与分组可由脚本确定性复现。**INCONCLUSIVE（功能等价）**：符号缺口多数可由配置/源码世代/clone 后缀解释，但 FTS 完整符号集不匹配与 AW87339 三回调删除是实质差异；SPIDEV 暴露 stock 配置语义与候选树不一致。
- 影响：H-010 从“CONFIRMED（V3）”**降级为 INCONCLUSIVE/PARTIAL**；H-018 的构建/子集符号事实保留，但“与设备符号一致”只能是部分；C-039 加 E-016 修订注；H-021 增加 AW87339 固件路径风险未测。**不改变 H-011/P3/P4 运行时状态**（仍 NOT_TESTED）。
- 局限：nm/kallsyms 只比较名字，不比较地址、大小、调用图或数据；nm 含局部/静态符号，kallsyms 收录受 KALLSYMS/KALLSYMS_ALL 影响；候选 E-010 产物不是 E-013 clean 重放产物（两者配置/源树等价、符号检查吻合，但未对 E-013 vmlinux 重新跑 nm）；候选多出 3,056 个名字不可直接当功能差异；启发式分组不是源码级证明；未做构建、未运行、未刷写、未启动。

## 证据链接
- `research/evidence/2026-12-19/e016_symbol_coverage.txt`（sha `696e2513…`）
- `scripts/symbol_coverage.py`（sha `6f5d38cd…`）
- 相关既有证据：`research/NOTES-013.md`、`research/NOTES-014.md`、`research/NOTES-008.md`、`kernel/configs/qin2pro_bringup_defconfig`、`kernel/configs/qin2pro_stock_defconfig`、`kernel/patches/0002-…patch`、`kernel/patches/0003-…patch`。

## 回退结果 / 下一步
- 回退：本次只新增脚本/证据/文档，未改变任何构建产物或设备状态；回退即删除新增文件并还原文档提交。
- 下一步：
  1) 等待独立审计对 E-016 与 H-010 降级、AW87339 三回调风险、SPIDEV 配置语义的核对（AUDIT #20）；
  2) 对 AW87339 三回调，先在 stock 251/12117 反汇编中核对三 `*_cfg_loaded` 的调用点/可达性，再决定是否新增独立补丁恢复（P4 音频前置，不盲改）；
  3) 对 FTS，优先核对 stock 驱动固件/符号 API 与 V3/V2_2 的源码级差异；是否仅调整 `FTS_GESTURE_EN`/`FTS_TEST_EN` 需先证明不会解决 `fts_ts_interrupt`/`fts_i2c_*` 命名差异，当前不修改 bringup 配置；
  4) 对 MIR3DA/STK/IR/SPIDEV，逐项建立“设备符号→stock config/DT/源码”映射后再决定配置或源码恢复；
  5) P3 仍等待用户回复 `handoff/P3-REQUEST.md` 的 A/B/C 与恢复链确认，不写/不重启设备。
