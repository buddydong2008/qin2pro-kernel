# NOTES-033 — E-033: 缺失 built-in 符号的源码/配置对账（静态）

## 实验 ID / 日期 / 当前 commit
- 实验 ID：E-033（静态对账，无新构建、无实机操作）。
- 日期：2026-12-21。
- 当前仓库 HEAD：`dc60c78cb4c63526bf1ae7526efe4a8a1401b268`（E-032 收尾）；基线源码树：`C:/Users/drq-b/dsh/qin2pro-kernel-tree` HEAD `02656cbf2b9dfde4bbfc8fe584a02e25943d2144`。
- 关联：E-032 候选（patch 0001..0010，`qin2pro_fts_v22_defconfig`，GCC 4.9）对设备 built-in 符号仍缺 190 个文本符号；本实验对账这些符号在基线源码/配置中的来源。

## 主假设及可证伪条件
- H-044（新增，静态）：E-032 缺失的 190 个 built-in 文本符号中，至少一部分可归因于基线源码存在但被配置关闭、编译器内联/clone-suffix 命名差异，而非全部是缺失的厂商代码。
- 可证伪条件：若某组符号在基线相应路径无源码、无配置开关可解释，却表现出与 stock 地址邻接的独立驱动簇，则「仅配置/内联差异」不成立，应记为厂商源码缺失（上下文推断）；若某符号能在基线与候选的源码/配置层面完全对应，则不算缺失。
- 预测：SPIDEV 组全部源码存在于 `drivers/spi/spidev.c`，仅 `CONFIG_SPI_SPIDEV` 未启用；可通过单变量配置构建验证（见 E-034）。

## 对照组及已知状态
- 设备 built-in 文本符号唯一数：36,869（来自 `/proc/kallsyms` 快照，设备私有副本 `qin2pro-local/logs/device/kallsyms`，sha256 `e5a5bd998a954c5364d76348422ad1ddf8c779c41ed7a8589b10e38f37ad77a7`）。
- stock 12117 vmlinux nm 文本符号与设备 built-in 双向差集 0（`stock_12117_vmlinux.nm` sha256 `468eec660518a4925be2f99380ea66cf556d925d50241b87d077ecc621d608f2`）。
- E-032 候选 `logs/E-032/vmlinux.nm`（sha256 `a4976ac29a6c0c0f0ea69564758c426cacc868cb08e864c7d803c3dbc0241cb8`）文本唯一数 39,730；相对设备 built-in 缺 190（clone-suffix-only 19 + base-absent 171）。
- E-032 resolved config（`logs/E-032/resolved.config`，109,171 B，sha256 `281b6eabcd9acd4137d1b42531204bb48f13f251354f1e0b8da89921958be73e`）与 stock/设备配置差异见 E-010/E-024/E-026。

## 唯一因果变量 / 其余组件是否哈希相同
- 本实验为纯静态对账：无构建变量、无镜像产物。
- 输入文件逐一记录哈希（设备 kallsyms、候选 nm、stock nm、resolved config、基线树 HEAD）；输出 `research/evidence/2026-12-21/e033_missing_source_reconcile.txt`。

## 原厂/实验镜像 SHA-256 与大小
- 原厂参考：stock 12117 boot/recovery 等见 E-005、E-003；stock 12117 `vmlinux` 私有对照 ELF sha256 `57468574644541896b15fcc73a68d62dd04a4ff62a4ac2160eb44cc393a6b2e3`（19,019,574 B，E-031 使用）。
- E-032 参照候选（非本实验产物）：Image 17,269,088 B sha256 `7c0c822235d1b2992052982e7540fd9520611c076a2de33195fa436b50ccf992`；本实验未生成新镜像。

## 构建环境、命令、退出码
- 无构建。使用本地 Python 脚本 `scripts/missing_source_reconcile.py`（10,039 B，sha256 `b7c8cd44aecf513f9acd6999ed4c5f55330d16d0a2d6f79b4f1af2a9557e5594`）运行：
  `PYTHONIOENCODING=utf-8 python scripts/missing_source_reconcile.py --candidate-nm logs/E-032/vmlinux.nm --device-kallsyms <device kallsyms> --stock-nm <stock nm> --baseline-tree C:/Users/drq-b/dsh/qin2pro-kernel-tree --resolved-config logs/E-032/resolved.config`
- 退出码 0；输出 `research/evidence/2026-12-21/e033_missing_source_reconcile.txt`（13,054 B，123 行，sha256 `837e5d4298fabdadc07c314abb260c7e893d48bf388fcdc1563f1cf755c46158`）。
- 无编译、无刷写、无设备连接/重启。

## 操作与真实设备身份/分区（脱敏）
- 无实机操作；仅使用既有设备符号表与 stock/候选构建产物。

## 预期结果
- 190 个 missing 拆分为：19 个 clone-suffix-only 与 171 个 base-absent；base-absent 按前缀/路径启发式分组，至少 SPIDEV 组应能在基线找到源码并定位到配置开关。
- 其余组应分为「源码存在但可能未编译/内联」「源码路径/版本不一致」「基线无源码、疑似厂商私有」三类，并对后者仅作上下文推断。

## 实际观察
- 总计：missing 190 = clone-suffix-only 19 + base-absent 171；base-absent 分组：F2FS-heuristic 6、HEADSET 4、I2C 4、IR-heuristic 9、MIR3DA 56、NSA 4、SPIDEV 12、STK 65、UNCLASSIFIED 9、VMA 2。
- 候选 clone-suffix 匹配发现：`__submit_merged_write_cond` ↔ `__submit_merged_write_cond.part.41`；说明 E-016 的 clone-suffix 规则曾遗漏部分情况。
- SPIDEV（12 symbols / 11 base names）：11 个 base 全部在基线 `drivers/spi/spidev.c` 命中（`spidev_open:583`、`spidev_probe:705`、`spidev_init:805/831` 等）；`drivers/spi/Makefile:10` 为 `obj-$(CONFIG_SPI_SPIDEV) += spidev.o`；但 `kernel/configs/qin2pro_stock_defconfig:1750`、`kernel/configs/qin2pro_fts_v22_defconfig:1755`、`logs/E-032/resolved.config:1762` 均为 `# CONFIG_SPI_SPIDEV is not set`。stock/device built-in 却有 13 个 `spidev_*`（含 `spi.c` 的 `spidev_release`）且设备模块列表无 `spidev.ko`；stock 二进制含 `spidev_init` 等与 IKCONFIG 标 n 矛盾，机制 UNKNOWN。
- HEADSET（4）：`sprd-headset-sc2721.c` 文本中 `headset_button_irq_threshold`（定义 `:655`，调用 `:1391/:1590/:1673`）与 `headset_irq_detect_mic_enable`（`:728/:1894`）命中，但候选同名符号缺失，可能内联（未反汇编确认）；`headset_detect_work_func` 在 sc2721 仅出现在日志字符串（`:1412/:1500/:1611`），真正定义位于 `sc2731/sprd-headset-sc2731.c:1165` 且对应 codec 配置未启用；`headset_detect_mic_work_func` 在基线完全没有。stock 同时存在 `headset_detect_work_func` / `headset_detect_mic_work_func` / `headset_detect_all_work_func`（地址 `0xffffff80087d2174` 邻接），说明存在厂商驱动差异。
- F2FS（6）：`__submit_merged_write_cond`（`fs/f2fs/data.c:416`）与 `f2fs_ioc_flush_device`（`fs/f2fs/file.c:2541`，调用 `:2781`）源码存在于基线；前者候选为 `.part.41`，后者候选 nm 无同名（可能内联）；`__f2fs_submit_read_bio`、`f2fs_dio_end_io`、`f2fs_dio_submit_bio`、`get_data_block_dio_write` 在基线源缺失（stock 邻接 `0xffffff8008332fe4`、`0xffffff8008333988`、`0xffffff80083339fc`、`0xffffff8008338d78`），归因于厂商 F2FS/DIO 版本差异。
- VMA（2）：stock `__vma_adjust`（`0xffffff80081bd908`）/`__vma_rb_erase`（`0xffffff80081bd168`），基线是 `vma_adjust`/`vma_rb_erase`（`mm/mmap.c:538/:759`），属源实现/命名差异。
- UNCLASSIFIED（9）：`ion_system_heap_create_pools` 源在 `drivers/staging/android/ion/ion_system_heap.c:494`，配置 `ION=y`/`ION_SPRD=y`，候选无同名但存在 `ion_system_heap_create`/`destroy_pools`（可能内联）；`sprd_camdrv_compat_get_set_statis_buf` 源在 `drivers/misc/sprd_camera/dcam_if_r5p0_isp_r6p12/src/cam_drv_compat.c:16`（调用 `:207`），配置 `SPRD_CAMERA_DCAM_IF_R5P0_ISP_R6P12=y`，候选有 `sprd_cam_drv_compat_ioctl`/`sprd_cam_queue_deinit`（可能内联）；其余 7 个（`cycle_read_xyz`、`get_address`、`msdelay`、`register_step_count_input`、`sprdchg_psc5415a_cur2reg`、`sprdchg_psc5415a_reg2cur`、`squareRoot`）基线源缺失，stock 邻接 MIR3DA/充电器函数簇。
- IR（9）：基线相关源码 0 命中；stock 地址 `0xffffff8008571e10..0xffffff80085737dc` 与 SPIDEV 符号交错（`spidev_open` ↔ `ir_show`、`spidev_read` ↔ `get_ir_dts_info`、`spidev_sync` ↔ `test_ir`、`spidev_message` ↔ `ir_resume` 等），上下文推断为厂商 SPI IR 驱动源码缺失，而非简单 config 开关。
- MIR3DA（56）、STK（65）、NSA（4）、I2C（4）：基线对应路径 0 命中；stock 地址簇与 `mir3da_*`/`stk3x3x_*` 邻接（如 `i2c_smbus_read @0xffffff800862016c` 紧邻 `mir3da_misc_release`；`NSA_*` 与 `mir3da_register_mask_write`/`mir3da_direction_remap` 邻接）；I2C 组另含 `i2c_write_reg @0xffffff800854e920` 紧邻 `aw87339_get_update`/`aw87339_i2c_remove`，可能为厂商 wrapper/内联差异但未证实。
- 结论边界：源码 presence 为基线 HEAD 文本 token 匹配，不等于编译验证；stock 邻接为地址/符号排序上下文推断；runtime NOT_TESTED。

## 结论
- **INCONCLUSIVE / PARTIAL（静态）**：190 个缺失并非全部同一原因。至少 SPIDEV 组由基线源码存在且 `CONFIG_SPI_SPIDEV` 关闭解释（已由 E-034 单变量构建验证）；F2FS/HEADSET/ION/CAM 存在源码/版本/内联混合；IR/STK/MIR3DA/NSA/部分 I2C/充电器 helper 在基线无源码，归因于缺失厂商驱动或实现差异（上下文推断，非构建证明）。
- E-033 本身未改变任何构建产物；H-044 部分支持，等待 E-034 结果补充。
- 既有 FTS/AW87339 缺口已由 E-017/E-024/E-026/E-028/E-032 处理；本实验不推翻 C-055、C-069..C-087。

## 替代解释 / 局限
- 启发式分组（前缀/路径过滤）可能误分或漏分；`source_present` 仅 token 命中，注释/日志字符串可能造成假阳性（如 HEADSET）。
- 设备/stock 配置文件中 `CONFIG_SPI_SPIDEV=n` 与二进制含 `spidev_*` 矛盾，可能源于厂商构建脚本强制 obj-y、IKCONFIG 与真实构建不同步或配置片段覆盖；机制未证实。
- 未反汇编核对候选内联猜测；未测试运行时行为，未重封 boot，未写设备。

## 回退结果
- 无设备/构建改动；E-033 仅新增脚本、证据和文档。

## 下一步
1. E-034（进行中）：在 E-032 树上仅启用 `CONFIG_SPI_SPIDEV=y`，clean 构建验证是否补齐 12 个 base-absent SPIDEV 符号与 0 warning。
2. 之后优先核查 F2FS DIO/HEADSET sc2721 等有基线源码但差异项；对 IR/STK/MIR3DA/NSA 等缺失厂商源码项，先查原厂固件/公开同 SoC 源码，再决定是否移植，避免无证据堆补丁。
3. P3 实机恢复链/方案 B 写入窗口仍需用户确认（m04849：写入前先完成 recovery→Android 重启循环确认）。
