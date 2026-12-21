# NOTES-030 — E-030：FT8006P 升级函数指令级对照、struct 布局与 boot-id 掩码静态核验

- 实验 ID：E-030
- 日期：2026-12-21
- 当前仓库 HEAD：`e1355d5139d80baa7c6f3f39298db39624ec86ba`（E-029 文档提交；实验提交随后）
- 主假设：E-029 候选（Hadenix 4.4.147 @`02656cbf` + patches 0001..0009，`qin2pro_fts_v22_defconfig`）的 FT8006P 升级函数可消除 E-029 遗留的三项静态疑问：(a) `fts_ft8006p_upgrade_mode` 与 stock 679 ins 是否一致；(b) `upgrade_func_ft8006p` bool 区布局差异是否已理解；(c) boot-id `0x7f` 掩码（0x86A2）与 V2_2 INVALID 精确匹配是否等价。
- 可证伪条件：任一函数指令数/归一化指令与 stock 不等；struct 除已知字段外出现未解释差异；candidate VALID/INVALID 接受集合与 stock 不相等。
- 对照组及已知状态：stock 12117 vmlinux ELF（`qin2pro-local/work/e027/stock_12117_vmlinux.elf`，sha `57468574…`，19,019,574 B）；候选 E-029 vmlinux（VM `/home/drq-b/projects/qin2pro/out/e029-pramboot/vmlinux`，sha `5fd6ac677b9cf39571d29dad40ba6bd31e390352e6e3c0d48d513ba6283f1fb3`）。
- 唯一因果变量：仅静态提取/对照（无新构建）；比较对象固定为 E-029 已知产物与 stock ELF。
- 原厂/实验镜像 SHA-256 与大小：stock 12117 vmlinux `57468574…`（19,019,574 B）；E-029 Image `f8634798d948103895a3f8c2cb2603c930513ee095b9ce9bf2e1507a10c934f9`（17,269,088 B）、vmlinux `5fd6ac67…`（192,649,048 B）。
- 工具/环境：VM los-b1 `/home/drq-b/projects/qin2pro/toolchain/aarch64-linux-android-4.9/bin/aarch64-linux-android-{nm,objdump}`（GCC 4.9）；`e030_extract.py` 以 `nm -S` 取大小、`objdump -d --start-address/--stop-address` 反汇编、`objdump -s` dump struct；本机 `python scripts/ft8006p_upgrade_compare.py` 对照。
- 操作与真实设备身份/分区：无设备操作；未连接、未写、未刷写、未重启。
- 预期结果：5 个 FT8006P 函数指令数相同、归一化后 679/52/52/145/44 全等；struct 差异仅在 ptr 高字节/地址与已知 bool 偏移（stock 0x46 vs candidate 0x41）；VALID/INVALID 集合相同。
- 实际观察与完整日志链接：
  * 函数指令数（nm -S）：stock/cand 均 `upgrade_mode 0xa9c/679`、`upgrade 0xd0/52`、`param_upgrade 0xd0/52`、`lic_upgrade 0x244/145`、`get_hlic_ver 0xb0/44`。
  * 归一化对照（`e030_ft8006p_static_compare.txt`）：`upgrade_mode` 679/679 全等；`upgrade` 52/52 mnemonic、addr_norm 51/52（#21 `ldr w3,[x2,#2172]` vs `[x2,#3532]`）、imm_norm 52/52；`param_upgrade` 52/52、addr_norm 51/52（#2180 vs #3540）、imm_norm 52/52；`lic_upgrade` 145/145、`get_hlic_ver` 44/44 全等。
  * struct 对照（基址 stock `0xffffff80090a7850`，cand `0xffffff8009091da0`，0x88 B）：0x20..0x3c 数值相同；hid@0x40=0；stock byte 0x46=1（0x41..0x45=0），cand byte 0x41=1；0x48 pramboot ptr、0x50 pb_length=0xdf8、0x58 init=0、0x60..0x78 回调、0x80 force=0 语义一致；差异 offsets `0x41,0x46,0x48..0x4a,0x60..0x62,0x68..0x6a,0x70..0x72,0x78..0x7a`（后三组为指针高字节/地址差）。
  * boot-id（源码 `focaltech_core.c:286-315`、`:325-390`；`focaltech_common.h:57-76`；stock probe 范围见 NOTES-027）：candidate VALID `{8622}` == stock；candidate INVALID `{8622,86a2}` == stock；`INVALID pair sets equal: True`。mapping type 0x11 `{0x11,0x86,0x22,0x86,0x22,0x86,0xA2,0,0}` 的 bl=0 被 `id_h==0||id_l==0` 早期排除；INVALID 分支匹配 rom `8622` 或 pb `86a2`。
  * 其它观察（未深究）：`fts_fwupg_enter_into_boot` stock 0x138/78 ins vs cand 0xe4/57 ins；可能为 FTS_DEBUG/配置差异，留待 E-031 或后续。
  * 日志文件：`logs/E-030/`（10 个 `.dis`、2 个 `.hex`、`e030_extract.py`、本 README、`SHA256SUMS`）、证据 `research/evidence/2026-12-21/e030_ft8006p_static_compare.txt`。
- 结论：**PASS（静态）**。E-029 候选 5 个 FT8006P 函数与 stock 在掩码地址/立即数后指令完全一致（679/52/52/145/44 ins）；boot-id 0x7f 掩码兼容性静态集合等价；struct 布局差异仍存在（stock pramboot_supported@0x46 vs V2_2@0x41，5 个额外全零字节语义 UNKNOWN），但候选自洽。
- 替代解释 / 局限：仅静态反汇编/二进制对照；未验证硬件 chip-id/boot-id 实际读值、未运行内核/加载模块/测触摸 probe/IRQ/坐标/LIC 升级/pramboot 进入；未重封 boot；runtime NOT_TESTED。E-029 旧报告中的“`upgrade_mode` 696 vs 679 ins”是未关 `FTS_DEBUG_EN` 前 E-025 旧候选读数，E-026（0007 关 DEBUG）后的 E-029 候选已是 679 ins，以本实验为准。
- 回退结果：不适用（无构建/设备写入）。
- 下一步：E-031 可调查 `fts_fwupg_enter_into_boot` 78 vs 57 ins 差异（是否 `FTS_DEBUG_EN`/日志宏残留），并评估是否需要运行时验证；P3 仍等待用户恢复链确认与操作窗口。
- 主张/假设：C-082、C-083、H-041。脚本：`scripts/ft8006p_upgrade_compare.py`（sha `04c19ecb…`）。
