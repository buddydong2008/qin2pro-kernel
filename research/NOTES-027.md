# NOTES-027 — E-027：stock 12117 芯片检测硬编码 FT8006P、upgrade_func 与 pramboot 数据对齐（静态）

- 实验 ID：E-027
- 日期：2026-12-21（UTC+8 会话日期）
- 当前 commit：`fa6a4e11b575667317c4776e57f322ca61adab0c`（E-026 文档提交；本实验不改源码、不构建）
- 结论：**PASS（静态）**。E-026 候选（82/82 个 `fts_*` 符号）仍缺少使真实 FT8006P 被识别和选中升级函数的芯片配置/映射；当前 E-025 使用的 V3 3682 B pramboot 与 stock 12117 的 3576 B 数据不一致。

## 主假设与可证伪条件
- 主假设：E-025/E-026 补的是符号/函数实现，但 stock 12117 的触摸 probe 与升级选择依赖硬编码 FT8006P 配置（芯片 ID `0x86 0x22`、type `0x11`），而 V2_2 基线的配置/mapping 没有 type 0x11；因此 E-026 候选在真实 0x8622 硬件上会在芯片识别阶段失败，FT8006P 升级函数不可达；stock pramboot 数据也与 V3 公开表不同。
- 可证伪条件：若 stock `fts_ts_probe` 经通用 mapping 接受 `0x86/0x22` 且选中非 0x11 类型；或 V2_2 源码已有 `_FT8006P` 定义/type 0x11 mapping；或 stock 3576 B pramboot 与某份源码 `.i` 表逐字节一致，则主假设不成立。
- 对照组及已知状态：stock 12117 `vmlinux.elf`（sha256 `57468574644541896b15fcc73a68d62dd04a4ff62a4ac2160eb44cc393a6b2e3`，19,019,574 B，Pi `/home/pi/qin-re/stock_12117_vmlinux.elf`，本地只读副本 `qin2pro-local/work/e027/stock_12117_vmlinux.elf`）；Hadenix `02656cbf` 下 `focaltech_touch_V2_2` 与 `focaltech_touch_v3` 源码；E-026 构建/n m 结果（未重新构建）。
- 唯一因果变量：本轮仅做静态对照，无构建变量、无设备变量；未修改内核树。
- 原厂/实验镜像 SHA-256 与大小：无新镜像；stock ELF 如上；参考 E-026 Image `e0a0bbbc…` 本次未重测。
- 构建环境、命令、退出码：**NOT_RUN**（本轮无构建）。
- 操作与真实设备身份/分区：**无设备操作**；未连接、未写、未重启、未刷写。

## 预期结果
- 若主假设成立，应观察到：(a) stock probe 对 `0x86/0x22`、type `0x11` 的硬编码分支及 boot-id 掩码分支；(b) V2_2 配置/mapping 缺少 `_FT8006P`/0x11；(c) stock `upgrade_func_ft8006p` 的字段/函数指针可由 ELF 读出且 `pb_length=3576`；(d) 3576 B pramboot 与 V2_2/V3 的公开表不一致。

## 实际观察与证据

### 1. stock probe 硬编码 FT8006P（正常与 boot-id 路径）
- 正常路径 `0xffffff8008613d48..0xffffff8008613da4`：`cmp w0,#0x86`、`cmp w0,#0x22`，命中后 `mov x2,#0x11`，写 type=0x11 与 `ids={0x86,0x22,0x86,0x22,0x86,0xA2,0,0}`（ts_data offsets 32/40..47）。未命中直接跳到错误清理路径。
- invalid-fw boot-id 路径 `0xffffff8008613f78..0xffffff800861400c`：要求 `id_h==0x86`、`(id_l & 0x7f)==0x22`（`and w1,w1,#0x7f`），命中后同样写 type=0x11 与上述 ids。
- probe 前置 `0xffffff8008613cf4..0xffffff8008613d0c` 写入 `is_incell=1`（`[x19,#24]`）、`hid_supported=0`（`[x19,#25]`），与 `_FT8006P=0x86220811`（bit11 IDC=1、bit10 HID=0）一致。
- 证据：`research/evidence/2026-12-21/e027_stock_probe_chipid.txt`（sha256 `c226628ed5782421d1de69208b861167716f0077404fedaa67d42883cad90f9f`，含 stock ELF sha 与三段 aarch64 objdump）。

### 2. V2_2 配置/mapping 与 E-026 候选的静态缺口
- V2_2 `focaltech_touch_V2_2/firmware_config/firmware_default/focaltech_config.h:36-49` 没有 `_FT8006P` 定义；`:104` `#define FTS_CHIP_TYPE _FT3427`（`0x34270402`：IDC=0、HID=1，与 FT8006P 相反）。
- V2_2 `focaltech_touch_V2_2/focaltech_common.h:57-76` 的 `FTS_CHIP_TYPE_MAPPING` 只有 type 0x01–0x10、0x81、0x82，无 type 0x11 / chip id `0x86,0x22`。
- V2_2 `focaltech_touch_V2_2/focaltech_core.c:286-315` `fts_get_chip_types()` 只在 mapping 中查找，未命中返回 `-ENODATA`；`:325-346` 正常 probe 调用 `VALID` 匹配，`:353-383` 固件无效时读 boot id 后调用 `INVALID` 匹配。
- V2_2 `focaltech_touch_V2_2/focaltech_flash.c:1858` 以 `ts_data->ic_info.ids.type` 作为 `ic_stype`；`:1886-1905` 只在 `upgrade_func_list` 中按 `func->ctype[j]==ic_stype` 选择升级函数；补丁 0006 注册的 `upgrade_func_ft8006p`（`focaltech_upgrade_ft8006p.c:880-897`）`.ctype={0x11}`。
- 推论（静态）：即使 E-026 候选包含全部 82 个 `fts_*` 符号，真实 FT8006P（0x86/0x22）会在 `fts_get_chip_types()` 失败，probe 不会完成初始化，且 `upgrade_func_ft8006p` 因 type 0x11 不可达。E-028 需补 `_FT8006P` 定义、`FTS_CHIP_TYPE _FT8006P` 与 mapping type 0x11 条目；同时复核 V2_2 `INVALID` 的精确匹配能否覆盖 stock 的 `id_l & 0x7f` 分支。
- V3 对照：`focaltech_touch_v3/firmware_config/firmware_default/focaltech_config.h:48` `#define _FT8006P 0x86220811`、`:117` `FTS_CHIP_TYPE _FT8006P`；V3 `focaltech_common.h:72` mapping 含 `{0x11,0x86,0x22,0x86,0x22,0x86,0xA2,0,0}`。
- 证据：`research/evidence/2026-12-21/e027_chip_mapping_source.txt`（sha256 `a6c345606199ba5a538b3c2e4aaf6e0201e9f4fe5b33d36c30599b80843ad71e`，含 V2_2/V3 上述文件带行号片段）。

### 3. stock `upgrade_func_ft8006p` 结构与 3576 B pramboot
- stock `fts_ft8006p_upgrade_mode` 反汇编引用 `0xffffff80090a7850` 处的 `upgrade_func_ft8006p`；读取该 struct 32d7725e…（sha256 `32d7725e79b8667ac5e96b3d6d42163e857a7246521caa6ae6782cc9f43e409f`）。
- 字段：`ctype={0x11,0,0,0}`、`newmode=1`、`fwveroff=0x210e`、`fwcfgoff=0x1f80`、`appoff=0x2000`、`licoff=0`、`paramcfgoff=0x12000`、`paramcfgveroff=0x12004`、`paramcfg2off=0`；函数指针：`init=0`、`upgrade=0xffffff800861b180`、`get_hlic_ver=0xffffff800861a048`、`lic_upgrade=0xffffff800861b250`、`param_upgrade=0xffffff800861b0b0`、`force_upgrade=0`。
- `pramboot_ptr=0xffffff80090a78d8`，`pb_length=3576`（0xdf8）；stock pramboot sha256 `c26b1a6748e65f07cf60ca6d9711aa10003d7b63581ac6a5a82d71435b7cbec2`，first32 `020b5b22ffffffffffffff020d6a6d117e189e061b1a107e189e0e0b1a304d33`，last32 `0002024e0000000102540b000102550000020256000000040258000000000000`。提取的私有二进制在 `qin2pro-local/work/e027/stock_pramboot_ft8006p.bin`（不入公共仓库）。
- 与公共源码表对比：V3 `FT8006P_Pramboot_V1.5_20181119.i` 3682 B（sha `291d585a…`；min 3576 B 中 2157 B 不同，common_prefix=2）；V2_2 `FT8006_Pramboot_v1.4_20180319.i` 4568 B（sha `078619a8…`；min 中 3529 B 不同，prefix=0）；V2_2 `FT8006U_Pramboot_V0.6_20171220.i` 2880 B（sha `600f4f93…`；min 中 2776 B 不同，prefix=1）。⇒ 现有三份 `.i` 均不是 stock 3576 B 数据。
- 结构边界：stock struct 的 bool 区域（offset 0x40..0x47）为 `0000000000000100`（byte 0x46=1），与 V2_2 `struct upgrade_func`（`focaltech_flash.h:112-132`，`hid_supported`@0x40、`pramboot_supported`@0x41）布局不同；numeric 偏移到 0x3c、指针@0x48、`pb_length`@0x50、回调@0x60..0x78 与 V2_2 结构兼容。解释/是否 OEM 多出 bool 字段：**UNKNOWN**，本轮不根据 bool 布局改结构。
- 证据：`research/evidence/2026-12-21/e027_stock_ft8006p_struct.txt`（sha256 `288b9b5aa405477f16c9a61441819e535adff35f0d2a9d0a1a3ea6ed8480b952`）；复现脚本 `scripts/stock_ft8006p_inspect.py`（4,410 B，sha256 `fe6b66c047333559536c1d8cfef81e8e116e2bf97b87feb59afe6122e2b90f1a`，仅解析 ELF PT_LOAD、验证字段、提取 pramboot 并比较源码表）。

## 结论
- **PASS（静态）**：主假设的四个预期全部被观测到；E-026 候选的 82/82 `fts_*` 符号覆盖不能消除芯片识别/升级选择的静态缺口。
- 已否证/降级：`E-026 符号 missing=0 即代表 FT8006P 触摸驱动可进入 probe/升级路径` → 不成立（缺少 `_FT8006P` 配置与 type 0x11 mapping）；`E-025 使用 V3 3682 B pramboot 可代表 stock 数据` → 不成立（3576 B 数据与三份源码表均不同）。

## 替代解释与局限
- stock probe 硬编码可能是 OEM 构建对通用 `fts_get_chip_types` 的定制/内联结果，而非 V2_2 的通用 mapping 形式；这解释了行为，但不改变 E-026 候选当前 mapping 无法匹配 0x8622 的结论。
- 仅静态读取 ELF/源码；未运行/加载/启动；未做实际 I2C 读取；0x8622/0x86A2 的实际硬件返回值、boot-id 是否带 bit7 尚无实机日志。
- `upgrade_func` 的 bool 区域差异原因未解；函数指针/`pramboot` 是否在运行时被 OTA/LIC 路径使用未验证；stock pramboot 3576 B 为原厂二进制数据，不能直接提交公共仓库，只能保存私有提取件/生成步骤。

## 回退结果
- 无代码改动，无需回退；stock pramboot 提取文件只写入本机私有目录 `qin2pro-local/work/e027/`。

## 下一步
1. E-028：在 V2_2 `firmware_default/focaltech_config.h` 增加 `_FT8006P` 定义并设 `FTS_CHIP_TYPE _FT8006P`，在 `focaltech_common.h` mapping 增加 type 0x11 条目（可参考 V3 字节序列 `{0x11,0x86,0x22,0x86,0x22,0x86,0xA2,0,0}`），执行云端隔离构建与静态符号/配置/反汇编核验；评估 `INVALID` boot-id 的 `0x7f` 掩码兼容性。
2. E-029：决定 pramboot 数据对齐策略（从用户提供的 stock 12117 ELF 私有提取 3576 B，或在公共仓库只提交提取脚本/占位声明；避免把原厂二进制数据提交公共仓库），并验证 struct 字段/指针布局。
3. P3 继续等待用户恢复链确认与写入窗口（m04849 方案 B：仅写 recovery+vbmeta，boot 不动；写前先完成 recovery→Android 重启循环）；当前无实机权限变更。

## 证据清单
- `research/evidence/2026-12-21/e027_stock_probe_chipid.txt`（sha256 `c226628ed5782421d1de69208b861167716f0077404fedaa67d42883cad90f9f`）
- `research/evidence/2026-12-21/e027_chip_mapping_source.txt`（sha256 `a6c345606199ba5a538b3c2e4aaf6e0201e9f4fe5b33d36c30599b80843ad71e`）
- `research/evidence/2026-12-21/e027_stock_ft8006p_struct.txt`（sha256 `288b9b5aa405477f16c9a61441819e535adff35f0d2a9d0a1a3ea6ed8480b952`）
- `scripts/stock_ft8006p_inspect.py`（sha256 `fe6b66c047333559536c1d8cfef81e8e116e2bf97b87feb59afe6122e2b90f1a`）
- 私有（不入公共仓库）：`C:/Users/drq-b/dsh/qin2pro-local/work/e027/stock_12117_vmlinux.elf`、`stock_pramboot_ft8006p.bin`
