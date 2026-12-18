# CLAIMS.md — 可追踪主张

状态：OBSERVED（直接观测）/ INFERRED（推断）/ HYPOTHESIS（假设）/ CONFIRMED / REFUTED / UNKNOWN。
CONFIRMED 仅用于与主张匹配的直接证据（本轮无任何 Qin 实机/原厂镜像证据）。

## C-001 [OBSERVED] 工程规范已完整读取
- 主张：项目规范 v1.0 = 用户附件 AGENTS.md，218 行，sha256 `f5568fa2c9a406f66f4b407435996813f6888279e45ac8528d0c9b9fb0a2e5f2`，已原样复制为项目 AGENTS.md。
- 证据：`sha256sum AGENTS.md`（本轮）。
- 反证/替代：无。影响：全部工作流程。

## C-002 [OBSERVED] 候选 A：Hadenix 4.4.147 树内容
- 仓库 https://github.com/Hadenix/android_kernel_zte_sc9863a ，唯一分支 `4.4.147`，HEAD `02656cbf2b9dfde4bbfc8fe584a02e25943d2144`（2026-01-03），非 fork（GitHub API `fork=false, parent=null`），仓库大小 1,028,238 KB。
- Makefile:1-3 `VERSION=4 / PATCHLEVEL=4 / SUBLEVEL=147`（evidence `hx_Makefile`，sha256 `665e25d6…`）。
- 描述：「Clang: Android (5484270 based on r353983c) clang version 9.0.3 / ZTE Blade V10 Vita | A1 Alpha - sprd_BY_A1_EU_Alpha_sharkl3_defconfig」。
- 递归 tree（API，truncated=false）59,936 项；arm64 defconfig 9 个中含 `sprd_BY_A1_Alpha_sharkl3_defconfig`、`sprd_BY_A1_EU_Alpha_sharkl3_defconfig`、`sprd_RU_D_V10_VITA_V1.1_sharkl3_defconfig`、`sprd_RU_D_V10_VITA_V1.3_sharkl3_defconfig`、`sprd_sharkl3_defconfig`。
- DTS 存在 `arch/arm64/boot/dts/sprd/sc9863a.dtsi`、`sharkl3.dtsi`、`sc9863a-wcn.dtsi`、`sc9863a-modem.dtsi`、`sc9863a-w12v1.dts`；触摸驱动含 `drivers/input/touchscreen/adaptive-ts/`（ats_core/ats_i2c/ats_loader/vendors/ats_focaltech.c / ats_mstar.c）。
- 结论：同 SoC 代际（SharkL3/SC9863A）+ 同内核版本 4.4.147 的完整可编译树，**非 Qin 专属**。

## C-003 [OBSERVED] KevinXu07 Qin 2 Pro 内核树（4.14.199 移植，非原厂）
- https://github.com/KevinXu07/android_kernel_qin_qin2pro ，分支 `qin2pro-bringup`，HEAD `55ba83c0ea43925b2b2421f24c59b80565cdfb90`（2026-10-12），18 个提交，最早 `9af8165a9dfce36783bf691ea847ae52c856a61b`（2020-09-24）。
- Makefile:2-4 `4.14.199`（evidence `kx_Makefile` sha256 `f47cacd7…`）。README.qin2pro.md：ported from Motorola `kernel-sprd` 分支 `R-11-release-RONS`；WIP（boots, not daily-usable）。
- 树内 Qin 专属：`qin2pro-dtb/merged-qin414.dts`、`qin2pro-dtb/merged-sp9863a-1h10.dts`、`qin2pro-dtb/make_dtb*.py`、`arch/arm64/configs/lineage_qin2pro_defconfig`、`arch/arm64/kernel/qin2pro_embedded_dtb.S`。
- README 声明：stock uboot merges dtb/dtbo at boot；此移植内核使用内嵌 DTB；原厂 4.4.147 `recovery44` 保留作 recovery 通道；Android 9 原厂（对照 AGENTS.md §7）。

## C-004 [OBSERVED] 第三方 Qin 设备树（Kscope，2022）
- https://github.com/Kscope-Devices/android_device_duoqin_qin2pro 分支 `sunflowerleaf`（2022-07-23）。
- BoardConfig.mk:28 `TARGET_BOOTLOADER_BOARD_NAME := sp9863a_1h10`；:32 `TARGET_NO_KERNEL := true`（沿用 prebuilt 内核）；:35 `TARGET_BOARD_PLATFORM := sp9863a`；:44 tap-to-wake 节点 `.../70800000.i2c/i2c-3/3-0038/fts_gesture_mode`。
- 推断（INFERRED）：触摸为 FocalTech fts 系列在 i2c-3 @0x38 的上游节点形态；待实机 `/sys/bus/i2c/devices` 与 `/proc/bus/input/devices` 验证。

## C-005 [OBSERVED] KevinXu07 Qin 设备树（2026，LineageOS 19.1）
- https://github.com/KevinXu07/android_device_qin_qin2pro 分支 `lineage-19.1`；BoardConfig.mk:10 `s9863a1h10`，:15 `sp9863a`，:38-39 内核源+defconfig=`lineage_qin2pro_defconfig`，:50 cmdline `console=ttyS1,115200n8 buildvariant=$(TARGET_BUILD_VARIANT) androidboot.selinux=enforcing`，:51-56 base 0x0/kernel_offset 0x8000/ramdisk_offset 0x05400000/pagesize 2048，:62 header_version 1，:76-77 boot 36700160 B / recovery 41943040 B，:131-132 `TARGET_SCREEN_WIDTH := 1440` / `HEIGHT := 576`。
- 该仓库 BoardConfig.mk:16 `TARGET_BOARD_PLATFORM_GPU := mali-g8mp2` 与 Unisoc PowerVR GE8322 冲突 ⇒ 该行不采用，记为第三方错误。
- docs/display-validation.md（sha256 `69ac5ca3…`）：称 2026-10-09 实测 4.14.199 启动 LineageOS 19.1，system 3145728000 B，boot 36700160 B，Panel RM67191 576×1440 LINEAR AB24 pitch 2304。
- docs/CONNECTIVITY_AUDIT_20261009.md（sha256 `3ee7a6a3…`）：wifi 模块 sprdwl_ng.ko（Marlin2 SIPC），原厂 4.4 模块反汇编对照等。
- 以上为第三方自述，未独立复核。

## C-006 [OBSERVED→REFUTED as Qin-specific] nos1609/qin2pro_devicetree_recovery
- 分支 `android-11`，默认分支名 `android-11`；BoardConfig.mk:17 `DEVICE_PATH := device/realme/RMX3235`；:40 `TARGET_BOOTLOADER_BOARD_NAME := RMX3235`；:66-67 `TARGET_PREBUILT_KERNEL/DTB`；README：「TWRP / PBRP / OFOX device tree for Realme RMX3231/ RMX3235 (C11 2021 / Narzo 50i)」。
- 结论：不是 Qin 2 Pro 设备树，附录 §7 的怀疑成立。含 `init.recovery.s9863a1h10*.rc` 与 prebuilt kernel/dtb.img（s9863a1h10 平台通用参考，未验证）。

## C-007 [OBSERVED] 本机当前无 Qin 实机，历史痕迹存在
- 本轮 `adb devices -l`（2026-12-19）：仅 `10.144.144.7:5555 device product:PLK110 model:PLK110`。
- `.dbg/qin*`（2026-11-22/28）：qin2pro-1418 @10.144.144.9（EasyTier），GSI「Phh-Treble vanilla」Android 11 / SDK 30，arm64-v8a，user 构建，shell 非 root，Magisk 22.0，`/sbin/su -> ./magisk`。
- 这些文件由其他会话产生，未纳入 CONFIRMED；仅证明曾有一台标识为 qin2pro 的设备经网络 adb 接入。

## C-008 [HYPOTHESIS] 原厂 PAC 可公开获取
- 线索：fatcattech.cn「多亲2pro专属帖子」（官包 by Sillage 与国际版 by FatCat，ResearchDownload + pac，称不解锁 BL 也可刷入/救砖）；listed.to 教程提到 `Qin2Pro_s9863a1h10_v1.1.0.zip`；romleyuan 商品页称「Android 9.0」。
- 反证条件：下载后无法解包出 s9863a1h10 合法镜像、或指纹与实机不符。下一验证：获取镜像并 SHA-256 入 MANIFEST；核对 build.fingerprint。

## C-009 [INFERRED] 工作基线候选选择
- 选择 Hadenix 4.4.147 为**工作基线候选**：同 SoC（SharkL3/SC9863A）、同内核版本（4.4.147）、完整树、含 ZTE sharkl3 defconfig 与 sc9863a DTS、adaptive-ts focaltech 驱动结构与第三方 Qin 触摸事实一致。
- 未证实：与原厂 Qin 内核的 ABI、config、DTS、驱动补丁是否匹配。P1 门槛未过。

## C-011 [OBSERVED] 候选 A 工作树已克隆并解析 defconfig；与 4.14 移植配置差异
- 克隆 `02656cbf2b9dfde4bbfc8fe584a02e25943d2144` 到 `../qin2pro-kernel-tree`（--depth 1），56050 entries，工作树 942 MB。
- 解析（scripts/diff_configs.py，exit 0）：hx_defconfig_sharkl3 1291 项，hx_defconfig_A1_EU 1280 项，kx_defconfig（KevinXu07 4.14.199）1480 项；kx 相对 hx 多 333 项少 144 项。
- kx-only 触摸：`CONFIG_TOUCHSCREEN_FOCALTECH_TS`、`CHIPONE`、`ILITEK_TDDI`、`NVT_SPI`；hx-only 触摸：`CONFIG_TOUCHSCREEN_ADAPTIVE`、`_VENDOR_FOCALTECH`、`_PROPERTIES`（kx defconfig 也保留 ADAPTIVE 两项，见 NOTES-002 注）。
- 显示：kx 有 `DRM_SPRD`/`DRM_SPRD_GSP`/`DRM_MIPI_DSI`/`DRM_PANEL`；hx 仅 `DRM`/`DRM_BRIDGE`/`FB`/`FB_CMDLINE`。
- DTS（kx 4.14 对照）：`dsi@63100000`（sprd,dsi-host），`panel { compatible = "sprd,generic-mipi-panel" }`，触摸 `controller = "focaltech,FT5436"`。
- 结论：两树不同 BSP 代际，不能互用配置；对 H-001 仍为 INCONCLUSIVE。详见 research/NOTES-002.md。

## C-010 [UNKNOWN] 设备当前状态
- bootloader 锁/解锁、AVB、槽位、当前系统（GSI 或原厂）、是否存在 Magisk：全部 UNKNOWN，需实机只读采集。
