# AUDIT.md — 独立审计入口（Qin 2 Pro 内核重建）

- 更新：2026-12-19（E-003：实机只读取证 + P1 基线匹配）
- 仓库：https://github.com/buddydong2008/qin2pro-kernel
- 当前 HEAD：见 `git log -1`（E-003 文档提交；此前 2609efa E-002 结论）。
- 当前阶段：**P0 进行中（实机只读证据已取得，恢复链未确认）+ P1 条件性通过（候选 A 固定，需适配）**；P2 未开始；**无构建产物、无实机刷写、无设备写操作**。

## 1. 本轮新事实（E-003，细节见 research/NOTES-003.md）
1. 实机经 Pi 10.144.144.2 USB `adb -d` 在线：Qin 2 Pro s9863a1h10，4.4.147 build #2（Sat Nov 7 11:19:39 CST 2020，GCC 4.9.x），GSI Android 11 + Magisk 22，bootloader 真值 unlocked/orange（cmdline）。
2. 设备当前 boot 分区是 recovery+Magisk 修改版（raw/small/boot sha `e0a0a46c...`），非原厂；`boot-active.img`/`boot-trim.img` 为 adb exec-out 文本膨胀损坏，已弃用。
3. /proc/config.gz 可读（3296 键，enabled 1192，sha `d5cd8a5c...`）：与 Hadenix A1_EU defconfig enabled 对称差 3/26（公共值零不一致），与 sharkl3 差 11/42。
4. 设备运行内核符号（kallsyms，KALLSYMS_ALL=n）与 Hadenix 源码重叠：dsi 188/206、disp adf core 86/217、panel-if 27/54、fan54015 26/42、focaltech_touch_V2_2 75/239、v3 69/256、adaptive-ts 0/125。
5. 触摸实际为 fts_ts（i2c 3-0038，input0 fts_ts）；设备 config 符号是 TOUCHSCREEN_ADAPTIVE/VENDOR_FOCALTECH，但 Hadenix 该符号构建 ats_* 而非 fts_ts ⇒ 符号映射冲突。
6. 面板：设备 DTB lcd67191@67191 为 RM67191 576×1440 定制参数（init-data 10 字节、无 oled-backlight）；Hadenix 同名 dtsi 为 1080×1920 ⇒ 不可复用。
7. 运行时 FDT 281377 B = dev FDT 150305 B + 131072 B 扩容 + DTBO 5933 B（entry 5869 B）合并；overlay 提供 focaltech-touchscreen@38、fan54015_chg、aw87339@59/receiver@58、sprd_backlight、gpio-keys 等。
8. Hadenix 树缺 aw87339 音频 PA 驱动（0 命中）；设备 kallsyms 有 50 条 aw87339_* 符号与 DT overlay 节点；silead 指纹驱动在设备未加载（模块为 microarray_fp）。
9. PAC v1.1.8 by Sillage 为第三方打包、不可整包刷（NAND XML vs eMMC、system 大小不符、NV 不同号段）；仅部分组件（vbmeta、DTBO、boot header 形式）可参考。
10. U-Boot 日志与 pstore 仅历史残留（rm67191 read id failed、calc DPI_CLK_SRC failed、Internal error 96000010）；当前 dmesg 从 t≈13161 s 开始，无冷启动 probe。

## 2. 请审计方重点核对
1. **基线判定**：以 E-003 证据把 Hadenix 4.4.147 固定为工作基线（P1 条件性通过）是否成立？是否有更接近 Qin 原厂的公开 4.4.147 树（DuoQin/Unisoc/ODM）被遗漏？
2. **触摸符号矛盾**：设备 config 的 TOUCHSCREEN_ADAPTIVE/_VENDOR_FOCALTECH 与运行内核实际 fts_ts 驱动不一致；P2 应优先改 Kconfig 映射（启用 Hadenix FTS_V2_2/V3）还是寻找 Qin 原厂 adaptive 驱动实现？V2_2 与 V3 如何用最少实验区分？
3. **aw87339 驱动**：有哪些公开 SPRD 4.4/4.9 树可移植 aw87339（awinic,aw87339_pa）？P4 前是否可后置？
4. **DTS 输入**：以设备 DTB 反编译文本 + DTBO overlay 作为 P2 板级输入是否恰当？设备 config 与 DTS 中未出现但 Hadenix 需要的节点如何最小化补齐？
5. **P0 缺口**：原厂 Android 9 固件（原厂 PAC/OTA/boot/recovery）如何取得与核验？在只有第三方 PAC + 实机 Magisk recovery boot 的情况下，最小启动实验（P3）前提是否足够？
6. **kallsyms 比对局限**：KALLSYMS_ALL=n 下 symcmp 命中率解释是否合理？是否需要反汇编/`__ksymtab` 级证据区分 V2_2/V3 与 BSP 版本？

## 3. 未决主张
见 [research/CLAIMS.md](research/CLAIMS.md)：C-001..C-022（C-012..C-021 为本轮实机/物证 CONFIRMED/OBSERVED；C-022 为 HYPOTHESIS；H-007/H-009/H-010/H-011 OPEN）。

## 4. 已否证 / 降级
- C-006：nos1609/qin2pro_devicetree_recovery 实为 Realme RMX3231/RMX3235。
- KevinXu07 BoardConfig GPU mali-g8mp2 与 PowerVR GE8322 冲突，不采用。
- PAC v1.1.8 可整包刷 → 否证（C-014）。
- Hadenix adaptive-ts = Qin 触摸 → 否证（C-016）。
- Hadenix rm67191 面板 dtsi 可直接用于 Qin → 否证（C-018）。
- boot-active/boot-trim/dtb-active/dtb-trim 作为设备备份 → 否证（exec-out 文本膨胀损坏，C-013）。

## 5. 最小材料包（本轮）
- 本仓库 HEAD + research/NOTES-003.md、research/DEVICE.md、research/CLAIMS.md、research/MANIFEST.md、research/HYPOTHESES.md、research/LANDMINES.md、kernel/configs/qin2pro-device-4.4.147.config、research/evidence/2026-12-19/（含 SHA256SUMS：dev_dtb/dev_dtbo/dev_runtime/pac_dtb/pac_dtbo.dts、uboot_log、pstore、sizes、modules、input_devices）。
- 私有原件位置与哈希见 MANIFEST.md §4（不入公库，含 IMEI/MAC/serial）。
- 无镜像产物、无构建日志（P2 未开始）。

## 6. 需要用户做什么
- 提供原厂 Android 9 固件（原厂 PAC/OTA/boot/recovery/dtb/vbmeta 任一组）。
- 如需要冷启动 dmesg/串口日志：授权一次只读冷重启采集（默认只读规则下不擅自重启）。
- 恢复链确认前不刷写任何分区（本机无任何写授权；AGENTS 默认只读）。