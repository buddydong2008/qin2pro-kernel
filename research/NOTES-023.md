# NOTES-023 — E-023：V2_2 缺失 8 个 FTS 符号的静态来源定位

- 实验 ID / 日期 / 当前 commit：E-023 / 2026-12-21 / 起点 `9ce7fafed3b20beaefd5fa7bf5455ded65304ac5`（E-022 文档收尾）
- 主假设及可证伪条件：V2_2 构建相对设备/stock 12117 缺少的 8 个 `fts_*` 符号有可定位的源码/配置根因，而非任意缺失：`fts_lic_upgrade` 由配置关闭，5 个 `fts_ft8006p_*` 来自 V2_2 不含的 FT8006P IC 支持，`fts_crc16_calc_host` 与 ECC helper 相关，`fts_resume_work` 是 stock 的另一种 resume 实现。若 8 个符号中任一个在 V2_2 源码中无对应机制，或 ft8006p 与 V2_2 ft8006 不同族，则本分类被否证。
- 对照组及已知状态：① 设备 built-in kallsyms 与 stock 12117 nm 的 82 个 `fts_*` 文本符号双向差集 0（E-016/E-022）；② E-022 V2_2 构建（Hadenix 02656cbf + 0001..0004，`qin2pro_fts_v22_defconfig`，GCC 4.9）149 个 `fts_*`，缺 8、多 75，`fts_i2c_read_reg` 54/54 助记符一致（C-069/C-070）。
- 唯一因果变量 / 其余组件是否哈希相同：本轮为纯静态/只读分析，无构建、无新镜像、未加载模块、未操作设备；输入哈希固定如下。
- 原厂/实验镜像 SHA-256 与大小：
  - `C:/Users/drq-b/dsh/qin2pro-local/work/stock_12117_vmlinux.elf`：sha256 `57468574644541896b15fcc73a68d62dd04a4ff62a4ac2160eb44cc393a6b2e3`
  - stock nm `.../work/e010_cmp/stock_12117_vmlinux.nm`：sha256 `468eec660518a4925be2f99380ea66cf556d925d50241b87d077ecc621d608f2`
  - E-022 V2_2 Image：`C:/Users/drq-b/dsh/qin2pro-local/E-022/E-022/Image` 17,298,272 B sha256 `ce2765919eeecbf25d25ce7107f9bd434764834a042da55b8a47f3b57514a91a`；对应 `vmlinux.nm` sha256 `1910733fb131daadc00f2442ae9ffd34158ea86403bc15a73c2f10513b9171d1`
  - V2_2 `focaltech_flash/focaltech_upgrade_ft8006.c` sha256 `928c177a54c5998e5f1c0b018a1da59ca1020a5a36c088120e9e920641cc0c68`；V3 `focaltech_flash/focaltech_upgrade_ft8006p.c` sha256 `8f2891f1da2b550c5abe9c5fd85de847450e38adbe5c94750363325e3774cfb2`
- 构建环境、命令、退出码：无构建。分析命令 `PYTHONIOENCODING=utf-8 python scripts/fts_gap_compare.py --stock-elf <stock elf> --v22-image <E-022 Image> --v22-nm <E-022 nm>`，RC=0；脚本 `scripts/fts_gap_compare.py` sha256 `440c92160443ee751c53154455a6ac608f94a219073cfb525cbab7384f5b3567`。完整输出在 `research/evidence/2026-12-21/e023_fts_gap_analysis.txt`（sha256 `b02acbcdad88d75134bc82babedc82d1b44a3d019cf5fbe4c7ca3022a93ba9da`）。
- 操作与真实设备身份/分区：无设备操作；仅读取本地私有 ELF/Image/nm 与公开内核树源码。
- 预期结果：8 个缺失符号可逐一归因，且 ft8006p 与 V2_2 ft8006 应共享 client 参数模型/helper，而 V3 无 client 版本只能作参考。
- 实际观察：
  1. **`fts_lic_upgrade`（stock 808 B / 202 ins）由配置关闭**：V2_2 源文件有 `focaltech_flash.c:1324 int fts_lic_upgrade(struct i2c_client *client, struct fts_upgrade *upg)`，但处于 `#if FTS_AUTO_LIC_UPGRADE_EN`（:1174–:1360）内；调用点在 :1635–:1636 同样受此开关保护。V2_2 `firmware_config/firmware_default/focaltech_config.h:204` 为 `FTS_AUTO_LIC_UPGRADE_EN 0`，`FTS_AUTO_UPGRADE_EN 1`（:199）。stock 的 `fts_fwupg_auto_upgrade` 直接调用 `fts_lic_upgrade`（e023 调用图），说明 stock 编入了 LIC 升级逻辑。因此打开开关是恢复此符号的直接候选，但会同时编入其他 IC 的 LIC 符号，需构建验证；尚未构建。
  2. **5 个 `fts_ft8006p_*` 缺在 V2_2 源码层**：V2_2 的 IC 列表（`focaltech_flash.c:71–86`）包含 `ft8006`、`ft8006u` 等 13 项，无 `ft8006p`；文件树只有 `focaltech_upgrade_ft8006.c`（1069 行），无 `focaltech_upgrade_ft8006p.c`。V3 树有 `focaltech_upgrade_ft8006p.c`（896 行），但函数无 `struct i2c_client *` 参数、直接调用全局 `fts_write/fts_fwupg_enter_into_boot()` 等 API；stock 的 `fts_ft8006p_upgrade_mode` 679 ins 在参数/调用上遵循 V2_2 的 client 模型（x0=client, w1=mode, x2=buf, x3=len；调用 `fts_i2c_write/read`、`fts_fwupg_enter_into_boot` 等），不能直接照搬 V3。
  3. **stock FT8006P 与 V2_2 FT8006 高度相似但非相同**：`fts_ft8006p_get_hlic_ver` 与 V2_2 `fts_ft8006_get_hlic_ver` 均 176 B / 44 ins；归一化（屏蔽地址/符号、保留十进制偏移）后 42/44 相同，仅指令 006/007 交换 `ldrb [x20,#2]` 与 `ldrb [x20,#3]`（stock 语义为 `(hlic_buf[3]<<8)+hlic_buf[2]`，V2_2 为 `(hlic_buf[2]<<8)+hlic_buf[3]`）。stock helper 集合 `cal_lcdinitcode_checksum` 472 B/118、`find_bank` 216 B/54、`print_data` 136 B/34、`cal_lcdinitcode_ecc` 1172 B/293，与 V2_2 的 `cal_lcdinitcode_checksum.part.0` 456 B/114、`print_data` 172 B/43、`cal_lcdinitcode_ecc` 1260 B/315 同族但大小不同（V2_2 nm 无独立 `find_bank`）；说明 stock 是私有变体/中间代际，不能仅靠改符号名复制 V2_2 ft8006。
  4. **`fts_crc16_calc_host`（stock 468 B / 117 ins）**：V2_2 无同名符号；V2_2 有 `static u16 fts_pram_ecc_calc_host(u8 *pbuf, u16 length)`（`focaltech_flash.c:91`，调用点 :267），算法循环与 V3 `fts_crc16_calc_host` 相同（AL2_FCS_COEF 16 次移位）。因 static 且被内联，E-022 nm 无该符号；将 helper 导出/改名并让 FT8006P 路径调用是候选，但尚未做指令级等价比较，目前仅 INFERRED。
  5. **`fts_resume_work`（stock 352 B / 88 ins）不是 V2_2 callback 的简单改名**：stock 直接调用 `irq_set_irq_type`、`gpio_to_desc`、`gpiod_direction_output_raw`、`msleep` 并两次操作 GPIO 后走 mutex/input_event/恢复路径；V2_2 `fts_tpd_resume_work_callback`（`focaltech_core.c:1592`，444 B/111 ins）调用 `fts_power_source_ctrl`、`pinctrl_select_state` 等，二者仅有共同的恢复/手势/IRQ 尾段。需按 stock 反汇编重建或保留为独立实验，不能声称行为等价。
  6. **公开源码检索**：GitHub code search（授权 API，不打印 token）查询 `fts_ft8006p_lic_upgrade`、`fts_ft8006p_upgrade_mode`、`fts_ft8006p_get_hlic_ver`、`fts_resume_work focaltech`、`fts_tpd_resume_work_callback`、`path:zte_touchscreen fts_ft8006p_get_hlic_ver`、`path:zte_touchscreen fts_resume_work`，未命中与本 stock client 参数版完全同源的公开 ZTE V2_2 变体（多为 V3/MTK 或其他机型）；Sourcegraph API 返回 403。记录的结论是“未找到同源公开实现”，不是“不存在”。
- 结论：**PASS（静态来源定位）**。8/8 缺失符号有明确根因分类：1 个配置关闭（`fts_lic_upgrade`）、5 个 FT8006P IC 支持缺失（V2_2 仅 ft8006）、1 个 helper 被 static/内联（`fts_crc16_calc_host`，推断）、1 个不同 resume 实现（`fts_resume_work`）。未完成构建/符号补齐/运行时等价验证。
- 替代解释 / 局限：① 仅按 stock ELF symtab 下一 STT_FUNC 边界推断函数大小，函数间可能存在对齐/padding，ins 计数为 capstone 线性字节数；② 静态指令相似不等于运行时等价；③ V2_2 源码和 stock 可能来自不同内部版本，除已比函数外有更多行为差异；④ 公开检索未发现同源，不代表确认私有性；⑤ 未比较 `fts_lic_upgrade` 开关打开后是否会额外产生无关符号。
- 回退结果：无写入/构建改动，无需回退。
- 下一步：
  1. E-024（最小单变量构建）：在 clean-e022 源树上只把 `FTS_AUTO_LIC_UPGRADE_EN` 改为 1，GCC 4.9 隔离构建，核对是否出现 `fts_lic_upgrade` 及额外符号；不宣称完整等价。
  2. E-025：以 V2_2 `focaltech_upgrade_ft8006.c` 为模板新增 client 风格 FT8006P 支持与 `upgrade_func_ft8006p` 表项，参照 V3 的 FT8006P 参数/流程和 stock 8 函数反汇编；先核对 `.ctype/.appoff/.paramcfgoff` 等数据，再做隔离构建/反汇编对照。
  3. E-026：按 stock 反汇编重建 `fts_resume_work` 与 CRC helper，或先确定它们在 bringup 阶段是否必需；不得仅凭 pass 静态就宣称触摸功能恢复。
  - P3 仍等待用户恢复链确认/操作窗口，未写/刷写/重启/进 fastboot。

证据：`research/evidence/2026-12-21/e023_fts_gap_analysis.txt`（100 行，sha256 `b02acbcdad88d75134bc82babedc82d1b44a3d019cf5fbe4c7ca3022a93ba9da`）、`scripts/fts_gap_compare.py`（sha256 `440c92160443ee751c53154455a6ac608f94a219073cfb525cbab7384f5b3567`）。
