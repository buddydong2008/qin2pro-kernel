# CLAIMS.md — 可追踪主张

状态：OBSERVED（直接观测）/ INFERRED（推断）/ HYPOTHESIS（假设）/ CONFIRMED / REFUTED / UNKNOWN。
CONFIRMED 仅用于与主张匹配的直接证据。2026-12-19 更新：已取得 Qin 实机只读证据、第三方 PAC 解包物证与设备 /proc/config.gz，见 C-012 起；E-005（q2p 国际版固件包）见 C-027 起。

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

## C-012 [CONFIRMED] Qin 2 Pro 实机在线并完成只读采集（经 Pi）
- 主张：设备为 DuoQin Qin 2 Pro，board `s9863a1h10`，SoC DT compatible `sprd,sp9863a`/`sprd,sc9863a`；运行 4.4.147（build #2 Sat Nov 7 11:19:39 CST 2020，GCC 4.9.x 20150123 prerelease），系统为 Phh Treble vanilla GSI Android 11 SDK30 userdebug + Magisk 22.0；bootloader 真值 unlocked/orange（cmdline `androidboot.verifiedbootstate=orange androidboot.flash.locked=0`）。
- 证据：Pi 10.144.144.2 上 `adb devices -l` 与 `adb -d` 只读采集（uname -a、/proc/version、/proc/cmdline（su）、getprop）；本地 `qin2pro-local/logs/device/{cmdline,getprop,cpuinfo,dmesg,partitions,interrupts,iomem,kallsyms,...}`；`research/NOTES-003.md` §1。
- 反证/替代：getprop 中 verifiedbootstate=green/flash.locked=1 与 cmdline 冲突，判为 Magisk 伪装的 system property（cmdline 为内核直接提供的 bootloader 证据）。影响：所有后续实机与对照。

## C-013 [CONFIRMED] 设备当前 boot 分区为 recovery+Magisk 修改版；单拉副本损坏
- 主张：设备 boot（raw/small/boot，36700160 B，sha256 `e0a0a46c...`）是 boot v1 + gzip ramdisk（7202610 B，含 .backup/.magisk、init.recovery.s9863a1h10.rc、magisk32/64.xz），内核 build #2；其 kernel sha256 `d8fd3603e968d222fa4d557b5f95a6a36a5c9ed8db5aa07e44b32ac96a53ab39`。`boot-active.img`/`boot-trim.img`（以及 dtb-active/dtb-trim）为 adb exec-out 文本模式膨胀损坏，不可用。
- 证据：scripts/bootimg_inspect.py 解析记录（NOTES-003 §1/§2）；文件哈希与 MANIFEST.md。
- 反证/替代：无。影响：不能用 boot-active/boot-trim 做任何二进制比对；以 raw/small/boot 与 PAC 对比。

## C-014 [REFUTED as stated / superseded by C-023] 旧判“PAC 为第三方打包固件、非原厂、只能按 NAND 处理”
- 旧主张（E-003 时）：PAC v1.1.8（by Sillage）为第三方打包/通用固件，不是原厂整包可刷镜像；理由为文件名 by_Sillage、XML FlashTypeID=1(NAND)、XML system 4096 MB / logo 20 MB vs 实机 3000 MiB / 3 MiB、prodvn 空 ext4 / persist 全零、NV/IMEI 为另一号段。
- 旧主张中仍成立的操作事实：PAC 头 CRC 0xf8bc MATCH（unpac 的 data_crc 不一致为其 32 位截断 bug，独立重算 0x5e0d MATCH）；现网 system 分区 3,145,728,000 B 小于 system.img 4,294,967,296 B（ext4 原长 4,227,117,056 B）；XML 声明 logo 20 MB / system 4096 MiB，与现网 3 MiB / 3000 MiB 不同；NV/IMEI 为另一号段；boot kernel #1（`2f176076...`）与设备 kernel #2（`d8fd3603...`）差 122 字节。
- 为何“内容为第三方/非原厂”被否证：E-004 静态分析见 NOTES-004；system/vendor/product 三层 build.prop 一致为 Qin 2 Pro Android 9 build 251 user/release-keys（2020-11-06），无 su/magisk/phh 文件名；镜像均有 AVB footer；vbmeta 与设备 vbmeta_bak 完全一致；DTB/DTBO 与设备同源。by_Sillage 在 XML 注释中仅为“organized by Sillage”的整理者。
- 仍未验证（不是“已否证原厂”的部分）：eMMC 整包写入行为、ResearchDownload 是否按 XML 重分区/自动选 eMMC 模式、NV backup 行为；现状禁止把“未验证”表述为“不能”。
- 证据：`research/NOTES-004.md`、`research/evidence/2026-12-19/pac_identity_static.txt`。
- 影响：之前的 PAC 定性需在 AUDIT/README/LANDMINES/HYPOTHESES 同步纠正；原厂内容可作 P0 固件参考，刷写仍需恢复链与用户授权。

## C-015 [CONFIRMED] 设备 /proc/config.gz 可读；与 Hadenix defconfig 的 enabled 集差异
- 主张：设备 config = 3296 CONFIG 键、enabled 1192（y 1190 / m 2）、4156 行、sha256 `d5cd8a5c0e3d24513a83f77650dd8690b38d6b047a0450482f700f8931bb0169`。相对 sprd_BY_A1_EU_Alpha_sharkl3_defconfig（enabled 1215）：设备独有 3 项（CPU_FREQ_TIMES、TOUCHSCREEN_ADAPTIVE、TOUCHSCREEN_ADAPTIVE_VENDOR_FOCALTECH），A1_EU 独有 26 项（ZTE 专属），公共 enabled 值不一致 0。相对 sprd_sharkl3_defconfig（enabled 1223）：设备独有 11、sharkl3 独有 42。
- 证据：`kernel/configs/qin2pro-device-4.4.147.config`；`scripts/config_diff.py` 输出；`research/evidence/2026-12-19/hx_defconfig_A1_EU`、`hx_defconfig_sharkl3`；NOTES-003 §4。
- 反证/替代：defconfig 是 savedefconfig 片段，仅列出偏离默认的项；"独有"不代表语义必然不兼容。影响：P2 构建配置必须以设备 config 为目标，不可直接用 Hadenix defconfig。

## C-016 [CONFIRMED] 设备触摸实际驱动是 focaltech fts_ts，而非 Hadenix adaptive-ts；配置符号映射冲突
- 主张：设备 i2c 3-0038 绑定驱动 `fts_ts`，input0 名称 `fts_ts`；kallsyms 含 fts_ts_probe/interrupt/init/remove、fts_wait_tp_to_valid 等；不含任何 ats_* 符号（adaptive-ts 源标识符命中 0/125）。设备 config 仅 `TOUCHSCREEN_ADAPTIVE=y` + `_VENDOR_FOCALTECH=y`，不含 FTS_V2_2/FTS_V3；Hadenix 树中 ADAPTIVE=y 构建 ats_*.o，FTS_V2_2/FTS_V3 另有独立 Kconfig 并默认 not set。
- 证据：`qin2pro-local/logs/device/kallsyms`、`.../input_devices`、sysfs `/sys/bus/i2c/devices/3-0038/driver`；Hadenix `drivers/input/touchscreen/adaptive-ts/{Kconfig:5,Makefile:2-5}`、`zte_touchscreen/{Kconfig:18,Makefile:6,9}`；`scripts/symcmp.py` 输出（V2_2 75/239、v3 69/256、adaptive 0/125）；NOTES-003 §5。
- 反证/替代：KALLSYMS_ALL=n 导致数据符号缺失，命中率偏低；V2_2 vs V3 单凭文本符号未能区分。影响：Hadenix 不能原样拿设备 config 编译；P2 需决定 touch 驱动映射并有实机/反汇编证据。

## C-017 [CONFIRMED] 显示/充电子系统与 Hadenix 候选 A 高度匹配（ADF/SPRD GSP 栈）
- 主张：设备 config 含 ADF=y、ADF_SPRD=y、SPRD_GSP=y、DRM=y、DRM_BRIDGE=y、BACKLIGHT_PWM=y，FB_SPRD=n，无 DRM_SPRD/DRM_MIPI_DSI；kallsyms 文本符号与 Hadenix 源码重叠：dsi 188/206、disp adf core 86/217、panel-if 27/54、fan54015 26/42；DT compatible `sprd,dsi-controller`、`fairchild,fan54015_chg`、`focaltech,fts` 在 Hadenix 树有对应驱动。
- 证据：NOTES-003 §4/§5/§6；`qin2pro-local/logs/config.txt`；Hadenix 树 `drivers/video/adf/sprd/`、`drivers/power/fan54015.c`。
- 反证/替代：未构建/未启动；未核对 ABI/结构体布局。影响：支持 H-001 与候选 A 作为工作基线。

## C-018 [CONFIRMED] 设备面板节点为 rm67191 576×1440 定制配置，不能套用 Hadenix 面板 dtsi
- 主张：设备 DTB `lcd67191@67191`：panel-name `edo_rm67191_mipi_fhd`，hactive 576、vactive 1440、clock 979800、hbp 25/hfp 45/vbp 50/vfp 180/hsync 14/vsync 6，4 lane 24bpp 60fps，width 68/height 121 mm；power-on-sequence 以 0x83 开头；init-data 仅 10 字节；sleep-in/out 带 0x41 0x5a 0x0e 等命令；无 oled-backlight。Hadenix `lcd_rm67191_mipi_fhd.dtsi` 为 1080×1920 与长 init 序列、有 oled-backlight。
- 证据：`research/evidence/2026-12-19/dev_dtb.dts:4728-4757`、`dev_runtime.dts:4845`；Hadenix 树 dtsi；NOTES-003 §6。
- 反证/替代：cmdline lcd_name=lcd_rm67191_edo_mipi_fhd、lcd_size=1440x576、pixel_clock=67000000 与之吻合（名字里的 mipi_fhd 与实际分辨率不符，以 DT 数值为准）。影响：板级 DTS 必须以设备 DTB 为源。

## C-019 [CONFIRMED] 运行时 FDT = 基础 DTB + DTBO overlay 合并；overlay 提供触摸/充电/音频 PA/背光/按键等板级节点
- 主张：/sys/firmware/fdt 281377 B（sha `629f055a...`）= dev FDT 150305 B（`4584d71b...`）+ 131072 B (0x20000) 余量；DTBO table 5933 B / entry 5869 B FDT（`3560bb2b...`）与 PAC 一致。合并后新增 sprd_backlight、aw3641 flash、gpio-keys、focaltech-touchscreen@38、fan54015_chg（i2c4@6a）、aw87339@59 / aw87339_receiver@58（i2c5）、Silead,silead_fp（spi1）、ddr_dfs 场景等。设备与 PAC 基础 DTB 仅两处差异（chg-end-cur 0x50 vs 0x78；PAC 有 trickle-timeout 0x1e0）。
- 证据：`research/evidence/2026-12-19/{dev_dtb.dts,dev_dtbo.dts,dev_runtime.dts,pac_dtb.dts,pac_dtbo.dts}`；`research/evidence/2026-12-19/device_sizes.txt` 之外的二进制存于 `qin2pro-local/work/dts/`（哈希见 MANIFEST.md）；NOTES-003 §6。
- 反证/替代：无。影响：P2/P3 的 DTS 与 DTBO 输入。

## C-020 [CONFIRMED] U-Boot 日志与 pstore 仅提供历史启动/崩溃尾部证据
- 主张：U-Boot 2015.07（Mar 24 2020）日志记录 `merge_dtbo : offset = 0x20 size=0x16ed`（5869）、`rm67191 read id failed!`、`calc DPI_CLK_SRC failed, use default`、`lcd start init time:1392ms`、`uboot consume time:1265ms, lcd init consume:302ms, backlight on time:1694ms`、fan54015 i2c4 init、RPMB 4194304；pstore console 804 B 尾部载有 `Internal error: : 96000010 [#1] PREEMPT SMP` @11786.031237 与 sysdump 开关记录。当前 dmesg 环缓冲仅 t≈13161 s 之后 2374 行（200623 B），无冷启动 probe 日志。
- 证据：`research/evidence/2026-12-19/{uboot_log.printable.txt,pstore-console-ramoops-0.txt}`；`qin2pro-local/logs/device/dmesg`；NOTES-003 §6。
- 反证/替代：历史残留（可能来自先前卡死/看门狗重启，cmdline androidboot.mode=apwdgreboot）不能直接解释当前状态。影响：冷启动 probe 证据需用户授权后另行采集（只读重启/串口），当前保持 UNKNOWN。

## C-021 [OBSERVED] 候选 A 缺 aw87339 音频 PA 驱动；指纹 silead 未在设备加载
- 主张：Hadenix 整树 `aw87339` 0 命中；设备 kallsyms 有 50 条 `aw87339_*` 符号（aw87339_get_hwen/set_reg/get_update、aw87339_audio_kspk、aw87339_hw_on 等，含 receiver 变体），DTB overlay 有 awinic,aw87339_pa / awinic,aw87339_pa_receiver 节点（i2c5 0x59/0x58，reset 0x09/0x21）。设备 kallsyms 无 silead 符号，fingerprint 模块为 microarray_fp；Hadenix 树仅有 silead binding 与 DTS 引用。
- 证据：`grep -c aw87339` kallsyms = 50；Hadenix 树 grep 0 命中；`dev_dtbo.dts`、`qin2pro-local/logs/device/modules`。
- 反证/替代：aw87339 可能是 out-of-tree vendor 模块（设备 /proc/modules 未列出 aw87339 模块名，但 kallsyms 有符号→可能内置在 kernel 或模块符号已导出）；需进一步确认符号类型与来源。影响：P4 音频任务；P2 可先不启用该驱动（启动阶段不阻塞）。

## C-022 [HYPOTHESIS] 设备运行内核与 Hadenix 候选 A 同代但含 Qin 板级/驱动补丁
- 主张：设备内核 4.4.147（build #2）很可能基于与 Hadenix 同一 Unisoc 4.4.147 BSP 代际，叠加 Qin/ODM 的 DTS、config 符号改名与驱动（aw87339 等）；Hadenix 树需要适配才能作为 Qin 构建基线。
- 反证条件：若设备符号/配置/结构体对比显示关键 BSP 接口不兼容，或构建出的内核无法复用原厂板级 DTS/驱动，则需更换基线。
- 下一验证：P2 编译后比对 __ksymtab/vermagic/驱动符号；aw87339 来源检索。

## C-023 [CONFIRMED] PAC v1.1.8 的内容是 Qin 2 Pro Android 9 原厂发布构建 251
- 主张：PAC 解出的 system.img（4,294,967,296 B，sha `8c717ec1…`）、vendor.img（419,430,400 B，sha `f343757f…`）、product.img（104,857,600 B，sha `5a68e8f1…`）均为 Qin/s9863a1h10_Natv/s9863a1h10:9/PPR1.180610.011/251:user/release-keys，Android 9 / SDK 28 / user / release-keys，构建日期 2020-11-06 13:48:52 CST（utc 1604641732）；同 iOS 指纹在三层 build.prop 一致；system 无 su/magisk/phh/daemonsu 文件名；镜像带 AVB footer，vbmeta.img sha `bd46dd13…` 与设备 vbmeta_bak 一致；DTB/DTBO 同源。
- 证据：`research/evidence/2026-12-19/pac_identity_static.txt`；`research/NOTES-004.md` §1-2；私有原件哈希见 MANIFEST。
- 反证/替代：build.prop 可伪造；综合 AVB/vbmeta/DTB/DTBO 与设备匹配提高可信度，但尚未做 AVB RSA 链校验。影响：P0 已有原厂内容样本；P2/P3/P4 可作原厂 Android 9 对照。
- E-005 注：用户另提供的 q2p 国际版包是不同构建线（SPRD 品牌 build 12117，2020-03-23，见 C-027），不改变本条对 v1.1.8 PAC=build 251 的结论，也不能把两套包当成同一构建。

## C-024 [CONFIRMED] 设备为 64GB eMMC，现网分区与 PAC XML 有 system/logo 两处尺寸差
- 主张：`/sys/block/mmcblk0/size`=120,832,000 扇区（61,865,984,000 B）；`/proc/partitions` 36 分区，p30 system=3072000 KiB（3,145,728,000 B）、p12 logo=3072 KiB（3,145,728 B）、p36 userdata=56467439 KiB（57,822,658,048 B）、p27 boot=35840 KiB、p28 dtb=8192 KiB、p29 dtbo=8192 KiB、p31 cache=153600 KiB、p32 vendor=409600 KiB、p33 product=102400 KiB、p34/35 vbmeta=1024 KiB。PAC XML 单位 MB：logo=20、system=0x1000（4096）、userdata=0xFFFFFFFF（自动）；其余分区同现网。
- 证据：`research/evidence/2026-12-19/pac_identity_static.txt` [current device: live eMMC sizes]；本轮经 Pi `adb -d shell su -c` 实测；device_sizes 旧表 userdata 值已过时。
- 反证/替代：未刷写；仅观测现网。影响：直接 dd/sideload 整块 system.img 到现网 p30 不成立；若用 ResearchDownload 按 XML 重分区则需另行验证。

## C-025 [OBSERVED/INFERRED] PAC XML 的 NAND 标签不足以判定 eMMC 不可用；工具层行为为 UNKNOWN
- 主张：XML 有 `FlashTypeID=1`（注释 0=Nor/1=Nand）、`NAND_FDL`、`YAFFS_IMG2` 及 `size unit is MBytes`；但 FDL2 二进制含 eMMC 代码路径字符串（`eMMC`、`eMMC >= 4.4 required for enhanced user data area`、`Find gpt header from user partition,emmc was used`、`The Emmc partition config was used`、`The Emmc rpmb partition was used`），FDL1 含 `vddemmccore`/`vddsdio`。XML 另有 `<NVBackup>`（IMEI BackupFlag use=0，部分校准 use=1）。
- 证据：`research/evidence/2026-12-19/pac_identity_static.txt` [PAC XML key lines]/[FDL2 storage markers]；`research/evidence/2026-12-19/Qin2Pro_Ver1.1.8.xml` 原件仅私有存放（sha `2bd0d675…`）。
- 反证/替代：FDL 含字符串 ≠ 本工具一定选 eMMC，也不证明会按 XML 重分区或备份 NV。下一验证：ResearchDownload 版本说明/离线配置/日志（无实机写入）。影响：恢复链评估不可沿用“NAND 所以不能”的断言。

## C-026 [UNKNOWN] PAC eMMC 整包刷写与 NV 保留行为未验证
- 主张：目前只能确认 PAC 内的 Android 9 镜像内容与现网硬件同源，不能确认整包在本机 eMMC 上可直接写入、是否自动重分区（当前 system 3GB→XML 4GB、logo 3MB→20MB）、是否擦除 userdata、是否保留/恢复 NV/IMEI。
- 反证条件：版本匹配的 ResearchDownload/PAC 日志证明 eMMC 模式可用且可回退；或离线/真机受控实验验证。影响：P0 恢复链未确认；任何写入保持未授权。

## C-027 [CONFIRMED（内容）；official provenance UNKNOWN] q2p 国际版包内容为完整自洽签名 Android 9 build 12117
- 主张：Pi `/home/pi/spd-tools/q2p国际版系统.zip`（1,473,412,138 B，sha `5390e279…`）内 PAC（3,551,458,525 B，sha `f3ad3d4e…`）解出的 system/vendor/product 均指向 `SPRD/s9863a1h10_Natv/s9863a1h10:9/PPR1.180610.011/12117:user/release-keys`，Android 9/SDK 28/user/release-keys，构建日期 Mon Mar 23 17:15:59 CST 2020（utc 1584954959），system locale en-US，product `ro.carrier=oversea`，vendor board `sp9863a_1h10`/platform `sp9863a`/first_api_level 28；boot/recovery 内核 banner 为 4.4.147 `#1 Mon Mar 23 17:35:29 CST 2020`（kernel sha `9b3e411b…`，boot ramdisk=0，recovery ramdisk=8,009,714 B gzip）；包内还有 ResearchDownload R23.19.3301 与 SPRD 驱动。现有扫描未见第三方 GSI/Magisk/su 文件名。
- AVB 自校验：boot/recovery/dtb/dtbo hash、system/vendor/product sha1 hashtree、l_gdsp/l_ldsp/pm_sys hash 均通过（内嵌公钥）；vbmeta 签名结构通过；l_modem 见 C-030；E-006：两包 11/11 chain 公钥与子镜像内嵌公钥匹配（C-032），但 avbtool full-chain 在 l_modem 处因 digest mismatch 中止（C-030），OEM 根未锚定（C-031）。
- 证据：`research/NOTES-005.md` §1–§3；`research/evidence/2026-12-19/q2p_intl_buildprops.txt`、`q2p_intl_avb_verify.txt`；私有原件在 Pi `/home/pi/spd-tools/q2p-intl/`。
- 反证/替代/局限：build.prop 可伪造；品牌是 SPRD 通用而非 Qin；无官方发布说明；未锚定 OEM 根公钥 ⇒ “DuoQin 官方国际版”来源身份 UNKNOWN/INFERRED。影响：作为 build 12117 的 P0 补充材料，不改变 build 251 的 C-023。

## C-028 [CONFIRMED] 设备当前 vendor/product 内容与 q2p 国际版 build 12117 一致；dtb/dtbo/vbmeta/l_modem 逐字节相同
- 主张：设备只读备份的 dtb sha `6367f216…`、dtbo sha `64387c31…`、vbmeta_bak sha `bd46dd13…`、l_modem sha `92ca9bd8…` 均与 q2p 国际版对应文件相同；当前 `/vendor/build.prop` 与 `/product/build.prop` 为 build 12117 SPRD 指纹（2020-03-23），与包内相同。debugfs 展树显示 product 内容一致（文件树 diff=0，各 1 个文件），vendor 内容仅设备侧用户改动不同：`/etc/fstab.s9863a1h10` 为 `encryptable=aes-256-xts`（包内 `fileencryption=aes-256-xts`，设备侧 mtime 2024-06），以及额外 `NO_去除Data加密挂载参数.zip`、`test.txt`、`v2rayNG_1.8.19_arm64-v8a.apk`；设备 vendor 931 文件 vs 包 928 文件。整分区哈希不同归因于 ext4 元数据/打包布局。
- 证据：`research/NOTES-005.md` §4；`q2p_intl_nv_summary.txt`；Pi `/home/pi/spd-tools/q2p-intl/device/{vendor_dev,product_dev}.img` 与 `/tmp/q2cmp` 展树结果。
- 反证/替代：仅证明当前设备上的 vendor/product 来自 12117 代际（且被用户改动），不能证明购买时来源，也不能推定设备未被刷过。影响：当前设备 vendor 层不是国内 build 251；国际版包在 vendor/product/dtb/dtbo/vbmeta/l_modem 上比国内 251 PAC 更贴合现机。

## C-029 [UNKNOWN] q2p 国际版包不包含设备唯一 IMEI/NV；整包刷写对 IMEI 的影响未验证
- 主张：两版 XML 均有 `<NVBackup backup="1">`，IMEI 项 `<BackupFlag use="0">`，校准项 use=1；国际包未含逐机 l_fixnv1/2、l_runtimenv1/2；只有通用 VSIM NV（nvitem blob 与国内同哈希 `f3dbb4c2…`，deltanv 不同：国际 `152bba…`、国内 `1c4e65…`）。设备唯一 NV 只存在于设备现有备份（q2small 等，哈希见证据文件）。
- 推断/风险：仅靠 PAC 不能恢复设备唯一 IMEI；若整包流程擦除/覆盖 l_fixnv/l_runtimenv 且工具未可靠备份-恢复，存在 IMEI 丢失风险，与用户听到的“IMEI 无法识别”方向一致。
- 反证条件：ResearchDownload 文档/日志/受控实验证明 BackupFlag use=0 不导致 NV 丢失，或备份-恢复实测有效。现状：未运行工具、未刷写、未复现 bug ⇒ 因果 UNKNOWN，不得当作已证实原因。影响：禁止无保全备份的整包写入。
- E-006 静态补充：包内 ResearchDownload.ini 保存 `Repartition=1`、`EraseAll=0`、`[NV] SaveToLocalFlag=0`；两版 XML 的 IMEI `BackupFlag use=0`、多项校准 `use=1`；ResearchDownload.exe 含“未选择备份 IMEI 则 IMEI 会被擦除并需重写”和 Erase All Flash 警告字串。构成需验证的风险（C-033），但仍未运行工具、未反汇编到调用路径、未刷写、未复现，因果保持 UNKNOWN，H-016 仍 OPEN。

## C-030 [OBSERVED] l_modem 的 AVB hash 描述符不匹配在 q2p 国际版、国内 PAC 与现机备份三处共有
- 主张：`avbtool verify_image` 对 q2p 国际版 l_modem 报 `sha256 digest ... does not match digest in descriptor`（descriptor image_size 14,156,208，期望 digest `550b17cd…`、salt `2c3755d7…`），但 vbmeta footer RSA 签名结构通过；同一失败也出现在国内 PAC 的 l_modem 与设备当前 l_modem 备份。设备与 q2p 国际版 l_modem sha 相同 `92ca9bd8…`（国内 `a44f0965…` 不同）。
- 证据：`q2p_intl_avb_verify.txt`、`q2p_intl_nv_summary.txt`、`research/NOTES-005.md` §3。
- 解释：不是国际版独有，不能据此判定被篡改或直接归因 IMEI bug；原因（AVB descriptor 与镜像不匹配的来源）UNKNOWN。影响：AVB 校验需把 l_modem 列为已知异常，并防止误报。
- E-006 完整 follow 复核：国际版与国内版 `avbtool verify_image --follow_chain_partitions` 均在 l_modem 处因 `sha256 digest of l_modem.img does not match digest in descriptor` 中止（此前 vbmeta/boot/system/vendor/product/dtbo/recovery 通过）。国内版剩余 l_ldsp/l_gdsp/pm_sys/dtb 单独 verify 通过，国际版对应四项 E-005 已单独通过。证据：`chain_intl_verify.log`、`chain_domestic_verify.log`、`chain_domestic_remaining_verify.log`、`avb_chain_*.json`、`research/NOTES-006.md` §1。

## C-031 [INCONCLUSIVE] vbmeta 顶层签名结构有效、链内公钥匹配，但完整链在 l_modem 失败且 OEM 根未锚定
- 主张：两包相同的顶层 `vbmeta-sign.img`（14,336 B，AVB0，SHA256_RSA4096，flags 0，rollback 0，release avbtool 1.1.0，pubkey sha1 `2597c218…`/sha256 `7728e30f…`，文件 sha `bd46dd13…`）含 11 个 chain descriptors：boot/system/vendor/product/dtbo/recovery/l_modem/l_ldsp/l_gdsp/pm_sys/dtb。顶层签名结构自校验通过；E-006 用 `avbtool verify_image --follow_chain_partitions`：vbmeta/boot/system/vendor/product/dtbo/recovery 通过，随后 l_modem 因 digest mismatch 中止；国内版剩余 l_ldsp/l_gdsp/pm_sys/dtb 单独 verify 通过，国际版对应四项 E-005 已单独通过。11 个 chain descriptors 公钥与各子镜像内嵌公钥逐字节一致（C-032）；但顶层公钥未锚定到已知 OEM 根 ⇒ 不能宣称 full-chain PASS，也不能证明“DuoQin 官方发行来源”。
- 证据：`research/NOTES-006.md` §1；`research/evidence/2026-12-19/avb_chain_intl.json`、`avb_chain_domestic.json`、`chain_intl_verify.log`、`chain_domestic_verify.log`、`chain_domestic_remaining_verify.log`；`q2p_intl_avb_verify.txt`。
- 影响：链内关系自洽是支持“包完整”的证据，但完整 AVB 链状态为 INCONCLUSIVE（l_modem 见 C-030；OEM 根 UNKNOWN）。
## C-032 [CONFIRMED] 两包 11/11 chain descriptors 公钥与子镜像内嵌公钥逐字节一致
- 主张：用 `scripts/avb_chain_check.py` 对国际版 build 12117 与国内 PAC build 251 的顶层 vbmeta 与全部 11 个 chain 分区子镜像比较：每个 descriptor.public_key 与子镜像 vbmeta 内嵌 public_key 逐字节相同（key_match=true）；两包 descriptor 集合、rollback_index_location 与公钥 sha256 完全一致：boot/dtbo/dtb `eb0619c347731386b26d1a116a5705a437e3268d840d892d7fa83400ea89466f`（loc 1/9/11）、system `754a54e3a8f4e8cc339cf7c55c708f9ae30bf3ee54e00bd7e935bda104ecdd6b`(3)、vendor `db43fce3407465af0dee506d2318108d636a756d00cae1e0be9b725b58784c78`(4)、product `31d44f8f7baf629fcc00bfc7f9fceea1fbdfc7fe6139e5c418efe2fe0690ab68`(10)、recovery `54b4e2a6902dddd7e128dab52127f4c34bd178c33ac66f2f61dca54cbf7e199d`(2)、l_modem/l_ldsp/l_gdsp/pm_sys `c1694a13baf4185f6dbc522c15393dffa23de9f1276ac1d7a0d42addcd5cc60f`(5/6/7/8)。子镜像 header rollback_index_location=0 是 chain 子镜像语义，不等于 descriptor 的 loc。
- 方法注：`avbtool --follow_chain_partitions` 对 chain descriptor 只打印 `Chained but ROLLBACK_SLOT (...) and KEY (...) not specified` 并用子镜像内嵌公钥递归自校验，**不比较**父 descriptor 与子镜像公钥；本脚本补足该字节比较。证据：`research/evidence/2026-12-19/avb_chain_intl.json`、`avb_chain_domestic.json`、`scripts/avb_inspect.py`（chain descriptor 原始 public_key）、`scripts/avb_chain_check.py`、`research/NOTES-006.md` §1。
- 反证/局限：公钥一致仅证明链描述与子镜像自洽，不证明公钥属于 DuoQin/SPRD 官方；需外部根锚定（C-031）。

## C-033 [OBSERVED/INFERRED，H-016 仍 OPEN] ResearchDownload R23.19.3301 静态配置与字串显示重分区/IMEI 备份风险组合
- 主张：国际版 ZIP 内 `q2p/ResearchDownload_R23.19.3301/ResearchDownload.ini`（22,619 B，sha `74223bff3b6531d651d59a67530337100ed6d518bc5f2b32b3f99a6cfe7103a5`，CRC32 0x5f5f8636，与解包文件字节一致）保存 `[Options] Repartition=1`、`EraseAll=0`、`Reset=1` 等；`[NV] SaveToLocalFlag=0`、`FileNameWithSN=1`；`[Download_Packet]` 指向国际版 PAC。两包 XML 均 `NVBackup backup="1"`、IMEI `BackupFlag use="0"`、多项校准 `use="1"`。ResearchDownload.exe（sha `c324325e72c36178995ddc08109a914b2b842912f3d4a7db949eb52df304fe39`）含 UTF-16LE 警告“未选备份 IMEI 则 IMEI 会被擦除并需重写”“Erase All Flash 会清校准/IMEI”，以及 `Selected repartition,but not any NV item to backup;` 等字串。BMAFrame9.dll 含 `NVBackup`/`BackupFlag`/`FlashTypeID`；BMPlatform9.dll 含 `Repartition`/`ForceRepartitionByID`/`RepartitionByID`/`EraseFlash`/`CheckEmmcPartition`/`NAND_FDL` 等字串，说明旧 NAND 标签之外存在 eMMC 路径代码。
- 证据：`research/evidence/2026-12-19/rd_ini_excerpt.txt`、`rd_xml_excerpt.txt`、`rd_static_strings.txt`；`research/NOTES-006.md` §2–§4。
- 反证/局限：纯静态读取；未运行 ResearchDownload、未反汇编到调用路径（SecBinPack9/SecBinPack9D/PortHoundd 未解码）；INI 保存状态是否自动应用/触发重分区、`BackupFlag use=0` 的精确运行时语义、eMMC 写入/救砖行为均 UNKNOWN。不得把风险线索写成已证实 IMEI 擦除；实机写入仍无授权。

## C-034 [CONFIRMED] 设备 /proc/config.gz 与两版原厂 boot 内嵌 IKCONFIG 完全一致
- 主张：国内 PAC build 251 内核（17,357,464 B，sha `2f176076…`）与 q2p 国际版 build 12117 内核（17,357,464 B，sha `9b3e411b…`）的 raw ARM64 Image 均在 `IKCFG_ST`=9,668,352、`IKCFG_ED`=9,692,875 处含 gzip 配置；解压文本 108,482 B、sha256 `d5cd8a5c0e3d24513a83f77650dd8690b38d6b047a0450482f700f8931bb0169`，gzip payload sha256 `aaec4b21c7b360d4f2eeaa32f8090a02151c21eae2b3fd58657d89f7778f10b4`；与设备 `/proc/config.gz` 解压文本完全相同。E-003 把 `/proc/config.gz` 记为仅设备运行内核自采配置的表述更正为：两版原厂 boot 与设备共用的 config。
- 证据：`research/evidence/2026-12-19/e007_kernel_image_check.txt`、`research/NOTES-007.md` §2、`scripts/kernel_image_check.py`。
- 反证/局限：IKCONFIG 一致只证明配置文本相同，不证明三份内核字节相同或构建来源同一（两者版本/哈希不同：build 251 #1 Nov 6 2020 vs build 12117 #1 Mar 23 2020 vs 设备 #2 Nov 7 2020）。

## C-035 [CONFIRMED（仅构建/静态）] 候选 A 在 GCC 4.9 下首次成功构建 arm64 Image 与 2 个模块
- 主张：Hadenix 4.4.147 @02656cbf 在 Ubuntu 22.04 云 VM（los-b1，经用户授权的 johnsmith gcloud 账号、`cloud-idle/project-build.sh --project qin2pro` 隔离目录）以 LineageOS AOSP GCC 4.9 预编译工具链（branch lineage-19.1，commit `5e030eafe024784a73cdf47e6936ac0dbfc763dc`，版本串 `gcc version 4.9.x 20150123 (prerelease) (GCC)` 与原厂一致）和原厂 config 拷贝构建：`make O=... qin2pro_stock_defconfig`、`olddefconfig`、`make O=... LOCALVERSION= -j$(nproc) Image`、`modules` 退出码 0、0 warning；release `4.4.147`；Image 17,080,928 B sha256 `0f83a8988a330546366088abfa7d8c9c8b62d10112b38eda955259277d1a7934`；`leds-sprd-bltc-rgb.ko` 266,240 B sha `7ee91716…`、`sprd_vibrator.ko` 234,168 B sha `df1900ff…`，vermagic 均 `4.4.147 SMP preempt mod_unload modversions aarch64`；Image 内嵌 config 文本 sha `c05ec54a…` 与构建 `.config` 逐字节相同。Ubuntu GCC 11.4.0 首次失败（退出码 2：`kernel/panic.o` `-Werror=array-bounds`、`kernel/fork.c:1594/1678/1690` `-Werror=stringop-overflow`、`mm/swap_state.c:62` `-Werror=array-bounds`），归因新编译器告警被 4.4 `-Werror` 放大，未采用其产物。
- 证据：`research/evidence/2026-12-19/e007_build_summary.txt`、`e007_kernel_image_check.txt`、`logs/E-007/`（12 个脱敏日志/差异/工具链记录）、`scripts/kernel_image_check.py`、`research/NOTES-007.md` §1–§4；私有产物 `C:/Users/drq-b/dsh/qin2pro-local/E-007/artifacts/`（不入库）。
- 反证/局限：只证明编译与静态格式/版本/配置自洽；未启动、未刷写、未验证 ABI/硬件；未编译设备 DTS/DTBO/boot.img，未解决触摸映射（H-010）与 aw87339（H-009）；Image 字节含构建时间戳/用户/主机，逐字节复现需固定 KBUILD_BUILD_TIMESTAMP/USER/HOST（未做）。

## C-036 [OBSERVED] olddefconfig 相对原厂 config 的唯一 enabled 增量为 CONFIG_SECURITY_SELINUX_POLICYPROC=y
- 主张：原厂 config（1,256 键、1,190 个 y、2 个 m）经 Hadenix 树 `make qin2pro_stock_defconfig && make olddefconfig` 后为 1,257 键、1,191 个 y、2 个 m；逐键比较 `onlyA=[]`、`onlyB=[CONFIG_SECURITY_SELINUX_POLICYPROC]`、`changed=[]`；67 行 diff（`logs/E-007/config-after-olddefconfig-gcc49.diff`）中其余为新增 disabled NFC/ZTE/CHARGER_SYV697/BATTERY_CAPACITY_LEARNING/USB_MAC/ZTE_LCD_* 符号与改名 disabled 符号（INPUT_N2DM_I2C→ZTE_SENSOR_COMMON、INPUT_STK8BAXX_I2C→INPUT_SX932X）。
- 证据：`logs/E-007/config-after-olddefconfig-gcc49.diff`、`logs/E-007/defconfig-gcc49.log`、`research/evidence/2026-12-19/e007_build_summary.txt`、`research/NOTES-007.md` §2。
- 反证/影响：本轮未做逐行编译级证明该符号不影响运行时，但其为唯一 enabled 配置差异，后续若出现 SELinux policy 相关异常需优先对照；构建采用原厂 config 拷贝（`kernel/configs/qin2pro_stock_defconfig`，与设备 config 同 sha `d5cd8a5c…`）。

## C-037 [CONFIRMED] Qin2Pro 板级 native DTS 重建设备原厂 base DTB（语义差分 0）
- 主张：在 Hadenix 4.4.147 树上新增 `arch/arm64/boot/dts/sprd/sp9863a-1h10-qin2pro-native.dts`（独立板级覆盖，不改用 Hadenix 设备值）并把 `sharkl3.dtsi` 的 `pwms` 标签修正到设备实际的 `/soc/aon/pwm@40260000` 后，编译出的 `qin_native.dtb`（150,305 B，sha256 `570e2add5cb3804ad09cbd3b8711e6b2f0a2b54d6d299b9361c66a0e556bb2d0`）与设备只读 `dev_dtb.fdt`（sha256 `4584d71b…`）经 `scripts/dts_diff.py` 语义比较：nodes 653/653、phandles 467/467、common 653、props_compared 3421、real_diffs=0、phandle_only_diffs=4（顶层符号/元数据节点跳过）。覆盖值均取自设备 `dev_dtb.dts`：battery 23 项、lcd67191 576×1440（时序/10B init-data/power sequences/完整 sleep-in/无 oled-backlight）、备用 lcd98814 差异、sensor_main2 dvdd-gpio、ams_tcs3430/flash_ic disabled、spi1 dmas、csi2 interrupts、sound widgets/routing/spk-ext-pa-*、sprd-headset jack-type/gpios/debounce/names。
- 证据：`research/evidence/2026-12-19/e008_dts_native_semantic_diff.txt`、`device/dts/sp9863a-1h10-qin2pro-native.dts`、`kernel/patches/0001-arm64-dts-sprd-qin2pro-board-and-touch-config.patch`、`research/NOTES-008.md` §1。
- 反证/局限：语义比较忽略 phandle 数值重编号（按节点路径映射后比较引用），顶层 `__symbols__`/`__fixups__` 等不参与；静态一致不等于运行时 camera/audio/headset 功能正常，P4 未测。

## C-038 [CONFIRMED] Qin2Pro overlay DTBO 重建设备原厂 DTBO（语义差分 0）；runtime 差异为 bootloader 动态数据
- 主张：新建 `arch/arm64/boot/dts/sprd/sp9863a-1h10-qin2pro-overlay.dts` 按设备 `dev_dtbo.dts` 重建（spi-ir 指纹、4 键 gpio-keys、aw3641、sprd_backlight、focaltech-touchscreen@38、fan54015_chg、aw87339@59/aw87339_receiver@58、ddr_dfs、spi1 与 Silead）、`cpp+dtc -@` 编译得 `qin_overlay.dtbo`（5,869 B，sha256 `6704c44d8025a902cc114d7b71b8a5933a05dfd1ed811f0cdab7e470d97b0ca2`），与设备 `dev_dtbo.fdt`（sha256 `3560bb2b…`）语义比较 nodes 32/32、phandles 5/5、common 32、props_compared 84、real_diffs=0。`fdtoverlay` 合并得 `qin_merged.dtb`（153,901 B，sha256 `7a82b573c0108436ffae79bb23dcc2beeedc3a28199cad30adff1f0736308334`）；与设备 runtime FDT（281,377 B）比较：nodes 674 vs 668、only_A 为 `/scproc@f000` 下 7 个 bootloader 动态子节点（cpcmdline/deltanv/fixnv/gdsp/ldsp/modem/runnv）、only_B 为 `/reserved-memory/iq-mem@98100000`、real_diffs=10（chosen bootargs/initrd、memory reg 0x7ffc0000 vs 0x80000000、scproc #cells/ranges/reg/sprd,iram-data/ira-dsize），均归因 bootloader 动态填充（证据文件 serialno 已脱敏）。
- 证据：`research/evidence/2026-12-19/e008_dts_overlay_semantic_diff.txt`、`e008_dts_merged_runtime_semantic_diff.txt`、`device/dts/sp9863a-1h10-qin2pro-overlay.dts`、`research/NOTES-008.md` §1；`logs/E-008/fdtoverlay.log`。
- 反证/局限：overlay DTBO 需 `dtc -@`；4.4 顶层 `dtbs` 不构建 dtbo（`sprd/Makefile` dtbo-y 仅 Android 顶层用），当前手动编译；runtime 动态节点/值不能仅靠静态 DTB 复现。

## C-039 [CONFIRMED（仅构建/静态；E-016 修订范围；E-022 后 V3 选型 SUPERSEDED）] Qin bringup 配置（FTS V3）成功构建 Image+2 模块并含 V3-only 符号
- **E-016 修订（2026-12-19）**：本条“构建成功 + V3-only 特征符号存在”仍成立；但候选完整 FTS 符号集与设备不匹配（缺 26/多 99，见 C-054），不得据此声称与设备 V3 实现完全一致；H-010 已降级为 INCONCLUSIVE/PARTIAL。
- **E-022 修订（2026-12-20）**：V3 作为 Qin 触摸 bringup 选型被 **REFUTED / SUPERSEDED**：设备/stock 的 82 个 `fts_*` 文本符号含 V2_2 核心命名（`fts_ts_interrupt`/`fts_i2c_*`/`fts_gesture_init`），V3 无这些符号；V2_2 配置构建已见 `fts_i2c_read_reg` 与 stock 逐助记符一致（C-069/C-070）。历史 E-008 V3 构建记录保留，不再作为当前触摸配置。
- 主张：`kernel/configs/qin2pro_bringup_defconfig`（stock config 仅改触摸 8 行：关闭 `TOUCHSCREEN_ADAPTIVE`/`ADAPTIVE_VENDOR_FOCALTECH`；新增 `ZTE_TOUCHSCREEN=y`、`TS_FIRMWARE="firmware_default"`、`TOUCHSCREEN_FTS_V2_2=n`、`TOUCHSCREEN_FTS_V3=y`、`TOUCHSCREEN_FTS_DIRECTORY="focaltech_touch"`）经 GCC 4.9 构建：`make Image modules` 退出码 0、`make Image.gz` 退出码 0、日志 0 warning/0 error；Image 17,287,520 B sha256 `04d688911968b8d242e6eeda06e4d5dcf02f0d2142e6f70be8ddf747c9026b74`，Image.gz 6,991,795 B sha256 `ca31058ffd8ccb0a2167799a81974afccf9e8a646403830649b98f9c2e63a5a0`；模块 `leds-sprd-bltc-rgb.ko` sha `f8b81dcd…`、`sprd_vibrator.ko` sha `4ff29dc7…`。vmlinux 符号检查：`fts_crc16_calc_host`、`fts_ft8006p_get_hlic_ver`、`fts_ft8006p_upgrade_mode` 存在（设备 V3-only 证据；V2_2 源码无这些符号），`ats_probe` 未命中。Image 静态核验：ARM64 magic、text_offset 524288、header_image_size 19,329,024、flags 10、version `4.4.147 ... gcc 4.9.x ... #1 SMP PREEMPT ...`，IKCONFIG 文本 109,105 B sha `2784187e…` 与 `.config` 相同。olddefconfig 后 3296→3313 键、1192→1193 enabled；唯一 value mismatch `TOUCHSCREEN_ADAPTIVE y→n`；新增 enabled 含 `SECURITY_SELINUX_POLICYPROC=y`（olddefconfig 引入，沿用 E-007 已知项）、ZTE_TOUCHSCREEN、FTS_V3。
- 证据：`kernel/configs/qin2pro_bringup_defconfig`、`logs/E-008/build-bringup.log`、`logs/E-008/build-imagegz.log`、`logs/E-008/qin2pro_bringup_resolved.config`、`research/evidence/2026-12-19/e008_config_diff.txt`、`e008_defconfig_change.txt`、`e008_image_sha256.txt`、`e008_modules_sha256.txt`、`e008_kernel_image_check.txt`、`research/NOTES-008.md` §2。
- 反证/局限：仅构建/静态，无 probe/IRQ/坐标/升级/休眠实测；设备原厂 config 中 ADAPTIVE=y 与运行时 fts_ts 的矛盾以 kallsyms+RUNTIME DT 为准（C-016 补充）；aw87339 仍未编入（Hadenix 无源码）；新配置引入 POLICYPROC 对 SELinux 运行时影响未测。

## C-040 [CONFIRMED（静态封装）] unsigned boot.img 按 stock v1 版图静态封装成功，未签名且 header id 约定 UNKNOWN
- 主张：用 `scripts/pack_bootimg_qin.py` 以 stock 国内 PAC `extracted/boot.img`（36,700,160 B，sha256 `ee2bd8c9…`，header v1/page 2048/header_size 1648，kernel raw ARM64 Image 17,357,464 B，ramdisk/second/recovery_dtbo=0，cmdline `console=ttyS1,115200n8 buildvariant=user`，尾部含 AVB footer）为模板，仅替换为 E-008 Image 并更新 header offset 8 的 kernel_size，输出 `boot-qin2pro-e008-unsigned.img`（36,700,160 B，sha256 `20a3b350aaf89cdcf347daff6c9e01dac3c6e7e0a876201a36b7350a07c62d3c`）。验证：header 前 1648 B 仅在 offset [8,9,10]（kernel_size 17,357,464→17,287,520）变化，其余字段（含 stock header id `6ac71db7…`）相同；kernel 载荷 sha 与 E-008 Image 相同；尾部 64 B 全零，avbtool 检测无 AVB footer（unsigned）。
- 证据：`research/evidence/2026-12-19/e008_boot_img_pack.txt`、`e008_boot_img_inspect.txt`、`e008_boot_img_avb_inspect.txt`、`scripts/pack_bootimg_qin.py`、`research/NOTES-008.md` §3；私有产物 `qin2pro-local/E-008/boot/boot-qin2pro-e008-unsigned.img`（不入库）。
- 反证/局限：stock header id 不等于试算的 sha1(kernel) 等常见约定，vendor 算法 UNKNOWN，打包器保留 stock id；输出无 AVB footer，不能通过 stock vbmeta 验证；bootloader 是否接受 unsigned header/固定 id、能否启动均未验证；未刷写/未重启实机。
- 反证/影响：本轮未做逐行编译级证明该符号不影响运行时，但其为唯一 enabled 配置差异，后续若出现 SELinux policy 相关异常需优先对照；构建采用原厂 config 拷贝（`kernel/configs/qin2pro_stock_defconfig`，与设备 config 同 sha `d5cd8a5c…`）。

## C-041 [CONFIRMED（仅构建/静态）] AW87339 v1.3.2 主驱动候选在 4.4.147 树上构建通过，配置仅新增 SND_SOC_AW87339=y
- 主张：将 MTK 4.14 公开源 AWINIC AW87339 v1.3.2 驱动（兼容 `awinic,aw87339_pa`）加入 Hadenix 4.4.147 树，以 `qin2pro_aw87339_defconfig`（bringup + `CONFIG_SND_SOC_AW87339=y`）构建：exit 0、0 warning/error；Image 17,288,160 B sha256 `5da4d8bcd42053009bbfb7587396ecb7129c766fa06719c21d21ead59b7957e1`、Image.gz 6,995,915 B sha256 `81f726a1662adbab533a905294527d4b3287dbfb4579e90bddc62438974c1fbb`；resolved 配置 3314 项/1194 enabled，比 E-008 bringup（3313/1193）仅新增 `CONFIG_SND_SOC_AW87339=y`；符号表含候选主驱动全部 `aw87339_*` 函数，不含 `*_receiver`。
- 证据：`kernel/patches/0002-sound-soc-codecs-add-aw87339-driver.patch`、`kernel/configs/qin2pro_aw87339_defconfig`、`logs/E-009/qin2pro_aw87339_resolved.config`、`logs/E-009/kernel-symbols.txt`、`research/evidence/2026-12-19/e009_build_summary.txt`、`e009_image_check.txt`、`e009_config_diff.txt`、`research/NOTES-009.md`。
- 反证/局限：仅构建/静态；未运行、未验证 probe/音频/固件加载；设备 /vendor/firmware 无 aw87339 文件，缺固件回退行为 NOT_TESTED；代码风格/ABI 依赖以及 MTK 固件路径在 SPRD 运行时兼容性 UNKNOWN。

## C-042 [OBSERVED] 设备 i2c 5-0059/5-0058 分别绑定 aw87339_pa 与 aw87339_pa_receiver，双驱动已 probe 且 sysfs 属性与候选一致
- 主张：设备只读 sysfs 显示 5-0059 驱动 `aw87339_pa`、5-0058 驱动 `aw87339_pa_receiver`；两者属性集 driver/hwen/modalias/mode/name/of_node/power/reg/subsystem/uevent/update；hwen=0，reg 0x00..0x0a 均 0xfb；`/sys/kernel/extpa/select_mode`=0；`/vendor/firmware` 无 aw87339 文件，dmesg grep aw87339 空。
- 证据：`research/evidence/2026-12-19/e009_device_aw87339_sysfs.txt`、`research/evidence/2026-12-19/e009_kernel_symbols.txt`（设备 kallsyms 摘录）、`research/NOTES-009.md` §2。
- 反证/局限：只读观测，不代表音频功能正常；设备当前内核为原厂 4.4.147（vendored build 12117）；无法从 sysfs 判断驱动二进制是内置还是模块，也不证明候选驱动可运行。

## C-043 [OBSERVED] 原厂 251/12117 内核含 SPRD board AW87339 hook/receiver 字符串；公开源精确检索未找到 receiver/board hook 实现
- 主张：国内 PAC `boot_pac/kernel`（sha `2f176076…`）与国际版 `intl-boot/kernel`（sha `9b3e411b…`）均含 52 条 AW87339/extpa 字符串，包括 `[ASoC:BOARD] select_mode=%d headset_status=%d left_pa_status=%d`、`aw87339_l/r spk on/off`、`aw87339 id=%d spk_on=%d`、`aw87339_l receiver on/off` 与 `aw87339_audio_*_receiver`；设备 kallsyms 有 `sprd_asoc_ext_hook_register/unregister`、`sprd_asoc_card_parse_ext_hook`、`hook_spk_aw87xx`、`board_ext_hook.part.5`。GitHub/Sourcegraph 对 `aw87339_pa_receiver`、`aw87339_audio_*_receiver`、`aw87339_l receiver on`、`left_pa_status` 等精确检索 0 命中；Hadenix 4.4.147 `sprd-asoc-card-utils-hook.c` 仅 GPIO 脉冲 `hook_spk_aw87xx`，不含直接 AW87339 调用。
- 证据：`research/evidence/2026-12-19/e009_stock_aw87339_strings.txt`、`research/NOTES-009.md` §3/§4、`research/LANDMINES.md` 第 44–48 条。
- 反证/局限：仅 strings 与公开检索，未反汇编 stock 函数调用点、未确认 stock 是否使用其他未公开源码；H-020/H-021 仍 OPEN，不写成已证实运行时缺陷。

## C-044 [CONFIRMED（仅构建/静态）] E-010 在 4.4.147 树上以与 E-009 完全相同的 resolved 配置构建主/副 AW87339 驱动与 board hook 还原实现
- 主张：按 stock 251 反汇编重写主驱动并新增 receiver 实例与 board hook 后，GCC 4.9 构建 `BUILD_RC=0`、`WARNINGS=0`、`ERRORS=0`、kernel-release=`4.4.147`；Image 17,304,800 B sha256 `a9e0c502ec498bd22e6a38dd216e1fc95cf93b3bd7a67416ac1debbf333e9c1d`、Image.gz 6,997,906 B sha256 `52bd46269ef9a60484dfa15c5cf6efcb2b819ba2dd39da19a797a4ecdbb64800`；`leds-sprd-bltc-rgb.ko` sha256 `8d60495a…`、`sprd_vibrator.ko` sha256 `f0bf5abe…`，vermagic `4.4.147 SMP preempt mod_unload modversions aarch64`；resolved config 3314 项/1194 enabled，与 E-009 完全一致（mismatch 0）；vmlinux 出现主驱动 5 个 audio 函数、receiver 5 个 `*_receiver`、`aw87339_pa_ready`/`aw87339_pa_receiver_ready`、`sprd_headset_get_status`、hook 符号与两个 `__initcall_aw87339_pa_init6`，无 `ats_probe`。
- 证据：`research/NOTES-010.md`、`logs/E-010/`（11 文件 + SHA256SUMS）、`research/evidence/2026-12-19/e010_build_summary.txt`、`e010_config_diff.txt`、`e010_image_check.txt`、`e010_kernel_symbols.txt`、`kernel/patches/0003-e010-aw87339-receiver-and-board-hook.patch`。
- 反证/局限：仅构建/静态；未运行、未启动、未刷写、未测音频；I2C 时序/GPIO/固件加载/headset 空指针时机均 NOT_TESTED。

## C-045 [CONFIRMED（静态反汇编；仅 stock 251）] stock board hook 与 AW87339 主/副驱动行为可由 251 内核符号化反汇编还原
- 主张：stock 251 存在独立 main/receiver AW87339 驱动实例（指针 raw `0x11439c8`/`0x11439f8`；ready flag raw `0x11439f4`/`0x1143a18`，不同），probe 不调用 MTK 候选的 `cfg_init`、不启动 delayed work；hook 全局 raw `0x1262da8` 含 `select_mode`(+0)、`left_pa_status`(+4)、`spk_on`(+8)、`spk_l_status`(+12)，headset_status 为 `sprd_hdst`（raw `0x1263060`）+856 的 `hdst_status`；`select_mode_store` 仅在 select_mode=0、main ready、headset_status=0、left_pa_status!=0 时调用 `aw87339_audio_kspk`；`hook_spk_aw87xx` id=0 走主驱动（日志 `aw87339_l`）、id=1 走 receiver（日志 `aw87339_r`）；`hook_rcv_switch_ctrl` id=2 走 receiver drcv/off，ready=0 时 GPIO 55 fallback；默认表 4 组 11 字节与 stock rodata 一致。
- 证据：`research/evidence/2026-12-19/e010_stock_hook_disasm.txt`、`research/NOTES-010.md`（stock 反汇编节）、`C:/Users/drq-b/dsh/qin2pro-local/work/stock_hook_functions.dis`（本地原件）；stock 251 kernel sha `2f176076…`；符号化 ELF 37,679 symbols。
- 反证/局限：反汇编仅基于 stock 251；12117 只做 strings 对照未函数级反汇编；运行时行为/缺固件/GPIO 极性 NOT_TESTED。

## C-046 [OBSERVED；SUPERSEDED by C-050（E-013）] E-010 补丁 0003 归档 E-009→E-010 的全部源码改动
- 历史注记（E-013）：本条记录的旧 0003（11,081 行/310,906 B/sha `f21202a3…`）由混合 CRLF 树生成，无法在 clean baseline 上应用；已由 LF-only 版 0003（2,111 行/57,878 B/sha `94c7e137…`）取代并见 C-050。旧哈希作为历史证据保留，不再作为当前归档哈希。
- 主张：`kernel/patches/0003-e010-aw87339-receiver-and-board-hook.patch` 11,081 行/310,906 B/sha256 `f21202a3e225744accd204c9bd307921fe5161e46cf03f00a468e996cedeb503`，含 7 文件（Kconfig、Makefile、aw87339_audio.c/.h、aw87339_audio_receiver.c、sprd-asoc-card-utils-hook.c、sc2721/sprd-headset-sc2721.c），在当前树上 `git apply --check --reverse` 通过；应用顺序 Hadenix → 0001 → 0002 → 0003。
- 反证/局限：补丁 0003 以 E-009 树状态为基准；defconfig 未改，沿用 `kernel/configs/qin2pro_aw87339_defconfig`；未在全新克隆上重放验证全部 0001–0003。

## C-047 [CONFIRMED（静态指令级；仅函数区间）] stock 12117 与 stock 251 的 AW87339 主/副驱动与 board hook 指令级语义等价（仅 rodata/data 重定位差异）
- 主张：对两版 stock 内核（251 sha `2f176076…`、12117 sha `9b3e411b…`）用同一 vmlinux-to-elf 1.4.0 恢复符号（37,679 symbols，base `0xffffff8008080000`，`kallsyms_names` 偏移 `0xa5c700`）并 `aarch64-linux-gnu-objdump -d` 反汇编：关键符号地址两版完全相同（aw87339_audio_kspk `0xffffff800854f8c8`、receiver kspk `0xffffff8008551300`、main probe `0xffffff800855026c`、receiver probe `0xffffff8008550f64`、select_mode_store `0xffffff80087b6b34`、hook_spk_aw87xx `0xffffff80087b6c4c`、hook_rcv_switch_ctrl `0xffffff80087b6e00`、sprd_asoc_card_parse_ext_hook `0xffffff80087b6f1c`）。屏蔽 adrp/add 数据指针立即数与绝对分支地址后逐指令比较，main 1773/1773、receiver 1757/1757、hook 699/699，归一化差异均为 0；未归一化差异仅为 rodata/data 指针偏移，调用目标一致。默认寄存器表 rodata VA `0xffffff8008a1f970..0xffffff8008a1fa50` 两版逐字节相同（sha256 `49e77ed8…`）。
- 证据：`research/NOTES-011.md`、`research/evidence/2026-12-19/e011_stock_12117_vs_251.txt`（sha256 `1f8219b9…`）、`scripts/norm_disasm_diff.py`（sha256 `7a8d99b1…`）；本地原始 dis 保留在 `qin2pro-local/work/e010_cmp/`。
- 反证/局限：仅所选函数区间（main `0x854e918..0x85504cc`、receiver `0x85504cc..0x8552040`、hook `0x87b6900..0x87b73ec`）的静态指令等价；不是整内核等价（其他区域 2933 个 4K 页不同），也不证明源码同一性；依赖 kallsyms 恢复的 ELF 符号；运行时/音频/GPIO/I2C/固件加载仍 NOT_TESTED（H-021 OPEN）。

## C-048 [OBSERVED] 设备当前 boot 分区只读备份有效（gzip ramdisk + recovery_dtbo + AVB footer），旧 boot-active/boot-trim 备份已损坏不可用
- 主张：2026-12-19 经 Pi ssh → 无线 adb → `su -c` 只读读取 `/dev/block/by-name/boot`（`blockdev --getsize64`=36,700,160；设备端 `sha256sum`=`e0a0a46cca7b5aab38b065f78e408ff9fd52cc643e49b2a3ff908e7dc7ee284a`；ramdisk 头 4 B base64=`H4sIAA==`），以 `adb exec-out su -c 'base64 /dev/block/by-name/boot'` 流式拉取并在本地解码为 `boot-current-readonly.img`（36,700,160 B，sha256 `e0a0a46c…`；与既有 raw/small/boot 哈希一致）。其 header v1/page 2048 含 kernel_size 17,357,464、ramdisk_size 7,202,610（sha `05a40aad…`，gzip，解压 14,300,620 B，含 Magisk 文件）、recovery_dtbo_size 5,933（sha `67523e7b…`），末尾 64 B 为 AVBf footer（original_image_size 24,569,856，vbmeta_offset 24,571,904，vbmeta_size 2,112）。旧备份 `boot-active.img`（36,781,224 B，sha `6f0f72b6…`）与 `boot-trim.img`（36,700,160 B，sha `6358568e…`）的 ramdisk 首字节均为 `ff00000000000000`（非 gzip），按 C-013 为损坏备份。
- 证据：`research/evidence/2026-12-19/e012_device_boot_readonly.txt`、`research/NOTES-012.md`；副本在 `C:/Users/drq-b/dsh/qin2pro-local/device-backup/boot-current-readonly.img` 与 Pi `/home/pi/spd-tools/qin2pro/device-backup/boot-current-readonly.img`（sha256 一致）。
- 反证/局限：仅当前状态的字节级观测；不证明该 boot 镜像能在其他设备启动，也不代表当前 GSI 系统镜像可恢复；Pi 上备份副本未在本次复核（仅本地哈希核对）。

## C-049 [CONFIRMED（静态封装）] E-012 P3 候选 boot.img：当前 boot 模板仅替换 E-010 Image，保留 ramdisk/recovery_dtbo，去除嵌入 vbmeta/AVB footer
- 主张：`scripts/pack_bootimg_qin_full.py` 以 `boot-current-readonly.img`（sha `e0a0a46c…`）为模板、`qin2pro-local/E-010/artifacts/Image`（17,304,800 B，sha `a9e0c502…`）为 kernel，输出 `boot-qin2pro-e012-e010kernel-unsigned.img`（36,700,160 B，sha256 `109eb4b1a476ac53430189279e7a488b88ec3685531d74e630342936edc51c00`）。验证：new_kernel_size 17,304,800、new_ramdisk_off 17,307,648、new_second_off/new_dtbo_off 24,510,464、new_end 24,516,608；ramdisk sha `05a40aad…` 与 recovery_dtbo sha `67523e7b…` 与模板一致（preserved=True）；avb_magic_after_end=False、avb_footer_present=False；header_diff_offsets=[8,9,1637]（kernel_size 低 2 字节与 recovery_dtbo_offset），其余 header 字段（含 stock header id、cmdline）逐字节不变；`bootimg_inspect.py` 解析一致。
- 证据：`research/evidence/2026-12-19/e012_boot_candidate_pack.txt`、`e012_boot_candidate_inspect.txt`、`e012_hashes.txt`、`scripts/pack_bootimg_qin_full.py`、`research/NOTES-012.md`；私有产物 `qin2pro-local/E-012/boot/boot-qin2pro-e012-e010kernel-unsigned.img`（不入库）。
- 反证/局限：仅静态封装自洽；未刷写、未重启、未启动；active vbmeta flags=2（verification disabled）与 bootloader unlocked/orange 为已有只读观测，unsigned boot（无 AVB footer、stock header id 未重算）是否被 bootloader 接受、能否启动均 UNKNOWN；未证明 P3 恢复链可用（见 `handoff/P3-REQUEST.md`）。

## C-050 [CONFIRMED（构建/静态）] E-013：0001–0003 补丁系列可从 clean baseline 干净重放并在固定 O 路径下逐字节复现构建产物（跨 O 路径仅 build-id 20 B 差异）
- 主张：`kernel/patches/0001`、`0002` 与 LF-only `0003`（`kernel/patches/0003-e010-aw87339-receiver-and-board-hook.patch`，2,111 行/57,878 B/sha `94c7e13761a374291ac50dd78352b17ab7230afab7d64f3f9dbbcba9b486ccdc`）在 clean worktree（Hadenix `02656cbf`）依次全部 CLEAN APPLY，结果树与规范化 LF E-010 树一致（T3=T2）；GCC 4.9 跨 O 与同 O 路径共四次构建均 exit 0、0 warning/0 error、release 4.4.147；resolved config 四次均为 3314 键/1194 enabled、sha `2758461ee250ad975e7adee847f8981fe2b7488dbd221e61fe01e415c9de8d5e`，与 E-010 一致（config-vs-e010.diff 为空）；关键符号 137 行检查含 10 个 aw87339_audio_*（5 main+5 receiver）、双 ready flag、双 initcall、hook/getter、fts_crc16_calc_host，`ats_probe` 计数 0。同 O 路径两次清洁构建逐字节一致：Image 17,304,800 B sha `d32d0096707fe97f7740c87c4081b04fcb5b0997175b8ea9fd487f14bfd86036`，vmlinux sha `5c22b4d6…`，Image.gz sha `e189e293…`，两模块哈希一致。跨 O 路径两版 Image 仅 20 B 不同（GNU build-id note；.text/.rodata/.data 分节 sha 相同，.notes 不同）；build1/build2 Image sha 分别为 `630de16e…`/`dbe206d6…`。
- 证据：`research/NOTES-013.md`；`research/evidence/2026-12-19/e013_patch_series_clean_apply.txt`、`e013_cross_dir_diff.txt`、`e013_same_path_repro.txt`、`e013_build_summary.txt`；`logs/E-013/`（27 文件 + SHA256SUMS）；`research/NOTES-010.md`（顶部历史更正）；`logs/E-013/key-symbols.txt`（sha `5a349374…`）。
- 反证/局限：跨 O 路径的逐字节一致性被否证（仅 20 B build-id 差异）；根因定位到 GNU build-id note 与分节对比，但具体哪个输出路径/调试输入未完全隔离；仅构建/静态/符号，未运行、未启动、未测音频/触摸/GPIO/固件，runtime NOT_TESTED。

## C-051 [CONFIRMED（构建/静态）] E-014：仅 LDFLAGS_BUILD_ID= 即可消除跨 O 目录 Image/Image.gz 的 20 B build-id 差异
- 主张：在 E-013 同一 clean-e013 源树/配置/工具链/固定构建环境（KBUILD_BUILD_TIMESTAMP/USER/HOST/VERSION、LOCALVERSION=、gzip -n -9）下，唯一向 make 命令行传 `LDFLAGS_BUILD_ID=`，两个全新 O 目录（out/e014-bid-1、out/e014-bid-2）均 defconfig/olddefconfig/build/gzip RC=0、0 warning/0 error；Image 17,304,800 B sha256 `46e4ddbde788b086481ffcc698b6acf3b74f8422a1364cd6d702ce7622982920` 与 Image.gz 6,998,063 B sha256 `4dd463a0c53fdc029997da179b5d16c8bbb53f51563931d48009919552d36b54` 两目录逐字节一致；readelf -n vmlinux 的 Build ID 行数两目录均为 0。vmlinux/模块跨 O 仍不同（vmlinux sha `4e26d862…` vs `6c2a2f2d…`；leds `858505b6…` vs `13ce2855…`；vibrator `62b3e097…` vs `64d3fe2c…`），差异来自 DWARF 调试信息中的 O 目录路径（vmlinux 19 次、模块各 1 次）；strip-debug 后 vmlinux 两版同 sha `6282ccb2b7b7ab7fedeaa7081954f36d8494e7bed7baae0d483212080c43193e`，leds 同 `62924259…`，vibrator 同 `e1b951be…`。`.text/.rodata/.data/.init.text/.comment` 分节哈希相同；`.debug_info/.debug_str` 不同。
- 证据：`research/NOTES-014.md`、`research/evidence/2026-12-19/e014_build_summary.txt`、`e014_detailed_compare.txt`、`e014_image_note_region.txt`、`logs/E-014/`（8 文件 + SHA256SUMS）；私有 `qin2pro-local/E-014/`、VM `/home/drq-b/projects/qin2pro/out/E-014/`、`out/e014-bid-1/2`。
- 反证/局限：仅一个编译器/内核树/两个 O 目录；未改源码/链接脚本；`detail.log` 的 `.notes` 行是 objcopy dump 失败后的 `.init.text` 残留，不能引用（有效证据为 readelf Build ID=0、strip-debug 一致、路径计数、分节对比、Image note 区探测）；runtime/启动/加载 NOT_TESTED。

## C-052 [CONFIRMED（静态封装/公式核验）] E-015：boot v1 header id 按 AOSP mkbootimg 公式重算，E-012 旧 id 为模板 stock id（stale）；当前 P3 候选 sha 6946c6ef…
- 主张：Android 9 AOSP mkbootimg 公式 id = SHA1(kernel||le32(kernel_size)、ramdisk||le32(ramdisk_size)、second||le32(second_size)、recovery_dtbo||le32(recovery_dtbo_size))（recovery_dtbo 仅 header_version>0），20 B digest 右侧补零至 32 B，位于 header offset 576。`scripts/bootimg_id_check.py` 对四个 stock/设备参考镜像（国内 PAC boot/recovery、q2p 国际版 boot、设备当前 boot）stored==calculated；E-012 候选 stored=stock `1d93e6c3…` 而 calculated=`641aa9fb…`（match=False）。`scripts/pack_bootimg_qin_full.py` 已重算 id 写入；E-015 候选 `C:/Users/drq-b/dsh/qin2pro-local/E-015/boot/boot-qin2pro-e015-e010kernel-unsigned.img` 36,700,160 B sha256 `6946c6ef1d80f814d95971fa5ccf8d8af46fe98096a4c6c6210218f12b1b857a`，stored=calculated=`641aa9fbe1ff76e9d64dff9516ad59b44bf32068000000000000000000000000`；模板 `e0a0a46c…`、kernel E-010 Image `a9e0c502…`、ramdisk `05a40aad…`、recovery_dtbo `67523e7b…` 保留；header 相对模板差异 [8,9,576..595,1637]，其余 header 字段相同；无 AVB footer/AVB0；同输入重封 sha 一致；E-012 与 E-015 `cmp` 仅 20 B 不同（1-based 577..596），即 id 前 20 B。E-015 为当前 P3 候选，E-012 为前身。
- 证据：`research/NOTES-015.md`、`research/evidence/2026-12-19/e015_boot_id_check.txt`、`e015_pack.txt`、`e015_inspect.txt`、`e015_cmp_e012_e015.txt`、`logs/E-015/`（7 文件 + SHA256SUMS）、`scripts/bootimg_id_check.py`；私有 `qin2pro-local/E-015/`。
- 反证/局限：公式仅 4 个参考镜像；header id 非签名，E-015 为 unsigned/无 AVB footer；bootloader 接受性/AVB 校验仍 UNKNOWN；未刷写/未重启/未启动，runtime NOT_TESTED；P3 仍需用户 A/B/C 与恢复链确认（`handoff/P3-REQUEST.md`）。

## C-053 [CONFIRMED（静态审计）] stock 12117 nm 文本符号集合与设备 built-in kallsyms 文本符号集合完全相等；候选 E-010 相对设备 built-in 缺 220、多 3,056
- 主张：`scripts/symbol_coverage.py` 对设备 built-in（kallsyms 类型 T/t/W/w 且无 [module]）36,869 个唯一文本符号、stock 12117 `vmlinux.nm` 36,869 个唯一文本符号、候选 E-010 `vmlinux.nm` 39,705 个唯一文本符号做集合比较：stock 12117 == device built-in（双向差集 0）；候选相对设备 built-in missing 220、candidate_only 3,056。220 中 20 个为 clone 后缀编号/有无后缀不同（base 在候选中存在，如 `__get_node_page.part.36`→`part.33`、`sprd_headset_power_get.part.20`→`part.21`）；其余 200 个 base-absent 按启发式分组（FTS 26、MIR3DA 56、STK 65、SPIDEV 12、IR-heuristic 9、F2FS-heuristic 6、NSA 4、HEADSET 4、I2C 4、AW87339 3、VMA 2、UNCLASSIFIED 9）。设备文本符号总数 39,131（T=16,313/W=150/t=32,496），模块文本唯一符号 2,262（行 11,281；pvrsrvkm 9088、sprdwl_ng 1179、sprd_fm 464、sprdbt_tty 157、tcs3430 137、microarray_fp 123、leds_sprd_bltc_rgb 104、sprd_vibrator 29）。
- 证据：`research/NOTES-016.md`、`research/evidence/2026-12-19/e016_symbol_coverage.txt`（sha256 `696e2513523e8fe6c01affdee106150cafc1020699c9b5c13d4ff61b9a5dabec`）、`scripts/symbol_coverage.py`（sha256 `6f5d38cd95e6b0f11826b47a09ad6b4b15ece3b58d9b5d548092155c1a2c7427`）；输入 device kallsyms sha `e5a5bd99…`、candidate nm sha `8524c8e7…`、stock nm sha `468eec66…`。
- 反证/局限：仅名字集合（不含地址/大小/调用图/数据）；nm 含静态/局部与编译器符号，candidate_only 3,056 不可当功能差异；分组为前缀/已知名启发式，非源码级证明；候选 E-010 不是 E-013 clean 重放产物（配置/源树等价但未重新 nm E-013 vmlinux）；未运行/未构建/未刷写。

## C-054 [OBSERVED（静态；否定完整符号集等价）] 设备/stock FTS 完整符号集既不等于当前 Hadenix V3 default 构建，也不等于 V2_2 符号集
- 主张：device built-in 有 82 个 `fts_*` 文本符号，候选 E-010 有 155 个，common 56、missing 26、candidate_extra 99。缺失 26 含 `fts_gesture_*`（10 个）与 `fts_i2c_*`、`fts_ts_interrupt`、`fts_fwupg_auto_upgrade`/`fts_fwupg_reset_to_romboot`、`fts_pram_write_init`、`fts_lic_upgrade` 等；候选多出 `fts_test_*`、多型号 `fts_ft54xx/ft62xx_upgrade` 等。源码证据：V3 default `firmware_config/firmware_default/focaltech_config.h:144/150/156` 为 `FTS_GESTURE_EN 0`/`FTS_ESDCHECK_EN 0`/`FTS_TEST_EN 1`；V3 用 `fts_irq_handler`（focaltech_core.c:684）、`fts_gesture_init`（focaltech_gesture.c:421）、静态 `fts_fwupg_auto_upgrade/check_state/get_vendorid/reset_to_romboot`（focaltech_flash.c:1665/579/1692/188）、`fts_pram_write_init`（focaltech_flash.c:497）。V2_2 有 `fts_ts_interrupt`（focaltech_core.c:1225）、`fts_i2c_read`（focaltech_i2c.c:71）、`fts_i2c_init`（focaltech_i2c.c:219），default `FTS_GESTURE_EN 1`（`.../focaltech_config.h:131`）。设备与候选共同存在 `fts_crc16_calc_host` 及 `fts_ft8006p_*`，说明 stock 含 FT8006P 升级代码但不与当前 V3 构建同符号布局；仅开 `FTS_GESTURE_EN` 不能解决 `fts_ts_interrupt`/`fts_i2c_*` 命名与 API 世代差异。
- 证据：`research/NOTES-016.md`、`research/evidence/2026-12-19/e016_symbol_coverage.txt`（FTS detail 段）、`kernel/configs/qin2pro_bringup_defconfig:1517-1521`、Hadenix 树对应源码路径（本地 `C:/Users/drq-b/dsh/qin2pro-kernel-tree/drivers/input/touchscreen/zte_touchscreen/`）。
- 反证/局限：符号差异可因配置裁减、编译器内联/静态化、实现世代不同；尚未做 stock 驱动函数级反汇编对照；运行时 probe/IRQ/坐标/固件升级 NOT_TESTED；不能据符号不等断言运行时一定失败。
- **E-022 补充（2026-12-20）**：V2_2 配置构建得到 149 个 `fts_*` 文本符号，相对设备 82 个缺 8（`fts_crc16_calc_host`、`fts_ft8006p_*` 五函数、`fts_lic_upgrade`、`fts_resume_work`）、多 75；但 V2_2 核心命名与 `fts_i2c_read_reg` 反汇编匹配，说明设备/stock 属 V2_2 legacy 血统并带 FT8006P/LIC/crc/resume 增补。详见 C-069/C-070/C-071。

## C-055 [OBSERVED（静态源码/符号）] E-010 补丁 0003 删除 AW87339 主驱动三个 firmware cfg_loaded 回调；stock 12117 中存在，候选缺失
- 主张：`kernel/patches/0002-sound-soc-codecs-add-aw87339-driver.patch:4510/4565/4619` 原定义 `aw87339_rcvspk_cfg_loaded`、`aw87339_abrcv_cfg_loaded`、`aw87339_drcv_cfg_loaded`；`kernel/patches/0003-e010-aw87339-receiver-and-board-hook.patch:425/492/575` 删除这三组回调及对应 firmware override 加载路径，改为 `aw87339_*_reg_val()` 直接取值（0003 仅保留/新增 `aw87339_kspk_cfg_loaded` 路径，行 650/860 等）。设备 built-in 与 stock 12117 文本符号均含这 3 个 `*_cfg_loaded`，候选 E-010 缺失。运行时是否影响音频/固件模式切换 NOT_TESTED。
- 证据：`research/NOTES-016.md`、`research/evidence/2026-12-19/e016_symbol_coverage.txt`（AW87339 行与 missing 列表）、`kernel/patches/0002-…patch`、`kernel/patches/0003-…patch`。
- 反证/局限：符号存在于 stock 不等于该路径在 Qin 硬件上被调用/必需；需反汇编核对调用点与固件文件；当前仅源码 diff + 符号集证据。
- E-017 修订（历史保留）：C-055 描述的是 E-010/E-013 候选；E-017 追加补丁 0004 后 main+receiver 的 `kspk/drcv/abrcv/rcvspk_cfg_loaded` 四回调已恢复并在 vmlinux 中出现（C-057/C-058）；但只完成构建/静态/符号，运行时音频/固件加载仍 NOT_TESTED，H-021 保持 OPEN。

## C-056 [OBSERVED（静态配置/符号矛盾）] 设备 built-in 含 12 个 spidev_* 文本符号，但 stock 设备 config 与候选 resolved config 均为 CONFIG_SPI_SPIDEV=n，候选符号为 0
- 主张：设备 `kallsyms` built-in 文本符号含 12 个 `spidev_*`（spidev_open/read/write/ioctl/ioctl.part.8/message/get_ioc_message.part.7/compat_ioctl/probe/remove/init/sync）；候选 E-010 `vmlinux.nm` 中 `spidev_*` 计数 0。设备原厂 config（`kernel/configs/qin2pro_stock_defconfig:1750`）为 `# CONFIG_SPI_SPIDEV is not set`，E-010 resolved config 相同。说明 stock 构建的 Kconfig/配置键与本树语义不一致，或 spidev 由树外方式编入；机制 UNKNOWN。E-016 不修改配置。
- 证据：`research/evidence/2026-12-19/e016_symbol_coverage.txt`、`kernel/configs/qin2pro_stock_defconfig`、`research/NOTES-016.md`。
- 反证/局限：未在 Hadenix 全树逐符号/逐 Kconfig 证明映射原因；不能仅凭 config 字符串推断 stock 构建选项；未运行/未刷写。

## C-057 [CONFIRMED（构建/静态）] E-017：补丁 0004 恢复 AW87339 main+receiver 四阶段固件回调链，clean replay 与 GCC 4.9 构建通过、配置与 E-013 相同
- 主张：在 Hadenix `02656cbf` clean worktree 上依次应用 0001→0002→0003（LF）→0004（`kernel/patches/0004-aw87339-restore-chained-firmware-loading.patch`，338 行/10,683 B/sha256 `e0a5a3ec9b7d791d71449859a5a587bf3bbb08e79d02e4b337d9774c92aadcd9`）全部 APPLIED；VM los-b1 GCC 4.9 工具链、固定环境（KBUILD_BUILD_TIMESTAMP=2026-12-19 00:00:00 UTC、USER=builder、HOST=qin2pro-build、VERSION=1、LOCALVERSION=、ARCH=arm64）构建 `qin2pro_aw87339_defconfig`→olddefconfig→`Image modules`，`BUILD_RC=0`、`WARNINGS=0`、`ERRORS=0`；resolved config 109,130 B sha256 `2758461ee250ad975e7adee847f8981fe2b7488dbd221e61fe01e415c9de8d5e` 与 E-013 相同（config diff 0 B）；vmlinux 有 main+receiver 共 8 个回调符号：`aw87339_abrcv_cfg_loaded` `ffffff80087cb78c`/`ffffff80087ccea4`、`drcv` `ffffff80087cba98`/`ffffff80087cd794`、`kspk` `ffffff80087cb978`/`ffffff80087cd674`、`rcvspk` `ffffff80087cb8ac`/`ffffff80087cd5a8`；含 4 个固件名 `aw87339_{abrcv,drcv,kspk,rcvspk}.bin`；Image 17,304,800 B sha `a0310ac0b680c3837c71b59f836645fa56bfc256aacae4aee0e5adbc141aab9f`、Image.gz 6,999,620 B sha `d228186140e20fc136d66e6635a68197f407b211d57aaa57d58b7df216cc63b4`、vmlinux 191,822,080 B sha `d416ab8bc1c78bca309ecbeabaafba7e5d27e5030b140d0dc64ac064afd59d13`；模块 leds `26bf7fe5cc39a62a6446c18a58eb2863d4884089c26a0b8a31d2bb87aeb78661`、vibrator `baca6d7e1fcbacfd0994518b63682c4a109ae257be2738eb5af1f08301e0884a`；kernel release 4.4.147、vermagic `4.4.147 SMP preempt mod_unload modversions aarch64`。
- 证据：`research/NOTES-017.md`、`research/evidence/2026-12-19/e017_build_summary.txt`、`logs/E-017/`（15 构建证据文件 + README + SHA256SUMS，`sha256sum -c` 16/16 OK）、`kernel/patches/0004-aw87339-restore-chained-firmware-loading.patch`；大产物保留在 VM `/home/drq-b/projects/qin2pro/out/E-017/` 与 `out/e017-clean`，本地证据 tar `qin2pro-local/work/e017-evidence.tgz` sha `1390b5c28e814b3cb3a280ed6e80f263d2cb63ae70f155dbf367ef6c797a044a`。
- 反证/局限：仅构建/静态/符号证据；未加载模块、未运行、未启动、未刷写/重启；未重封 P3 boot（当前 P3 候选仍为 E-015/E-010 kernel）；未证明固件文件在设备存在或运行时加载成功，runtime NOT_TESTED。

## C-058 [OBSERVED（静态反汇编）] stock 12117 AW87339 main/receiver 固件加载为 kspk→drcv→abrcv→rcvspk 链式回调；E-017 源码恢复但非指令等价
- 主张：stock 12117 `stock_12117_main.dis`（sha `8b9b865770e04711cc9ea04ce629d12cf2a3726ee1ac49ddd3b0381404c91269`）显示 main set_update `0xffffff800854eb9c` 清 struct aw87339 flag #14–#17 后请求 `aw87339_kspk.bin`（callback `0xffffff800854ec70`）；回调链为 kspk `0x854ec70`→drcv `0x854eec0`→abrcv `0x854f128`→rcvspk `0x854f428`。kspk/drcv/abrcv 的 NULL 固件路径打印 failed、`release_firmware(NULL)` 后继续请求下一阶段；分配失败释放并 return（不请求下一阶段）；request_firmware_nowait 失败清下一阶段 flag；成功则 kmalloc(size+4)/copy/release/置 flag/逐字节打印并请求下一阶段。rcvspk NULL 仅打印 failed、release(NULL) 后 return；rcvspk 成功置 flag #17 后在 `0x854f4d4-0x854f4d8` 写全局 int 1 到 `0xffffff80091c39f0`（基址 `0xffffff80091c39c8`+40；nm 无符号名映射，语义 UNKNOWN）。receiver 镜像符号：set_update `0x8550788`、kspk `0x855085c`、drcv `0x8550aa4`、abrcv `0x8550d04`、rcvspk `0x8551634`。
- 证据：`research/evidence/2026-12-19/e017_stock_callback_notes.txt`、`research/NOTES-017.md`；输入 stock_12117_main.dis（sha 见上）与 stock_12117_vmlinux.nm（sha `468eec660518a4925be2f99380ea66cf556d925d50241b87d077ecc621d608f2`）。
- 反证/局限：仅对所选反汇编区间静态观察；E-017 源码（helper `aw87339_fw_store` + 四回调，main/receiver）实现了上述主要分支，但未复刻全局 BSS int 写、逐字节 printk 格式近似、rcvspk NULL 在候选额外打印 `all fw update complete`（stock 只返回）；运行时/音频路径 NOT_TESTED。

## C-059 [CONFIRMED（静态）/ recovery-only 假设 REFUTED] sign.pem 为 AOSP AVB testkey_rsa4096；仅匹配顶层 vbmeta，不匹配 recovery chain 64ed81bb
- 主张：用户提供 sign.pem（3,243 B，sha256 `6a224754880a57ab9cbd308267cd157d94cf05a1c8cb851aec4090e045d24121`）是无口令 RSA-4096 私钥（e=65537），其 AVB RSA public key blob（1,032 B）SHA-256 为 `7728e30f50bfa5cea165f473175a08803f6a8346642b5aa10913e9d9e6defef6`，与 active vbmeta / 国内 PAC 顶层公钥相同；与 active vbmeta 中 boot/recovery chain descriptor 公钥 `64ed81bb5bb60c5bfe48bd941727d9d936f3513a3b56808ac875092af5a581be` 不同。该文件与 AOSP external/avb `test/data/testkey_rsa4096.pem` 逐字节相同（3,243 B，同 sha256），是公开测试私钥，不是 Qin 专属 OEM 私钥；不能单靠它为新的 recovery 镜像签名并保持 active vbmeta 不变。
- 证据：`research/evidence/2026-12-20/e018_key_disavb_inventory.txt`、`research/NOTES-018.md`；下载件 `qin2pro-local/work/avb_testkeys/testkey_rsa4096.pem`；active vbmeta 本地 `qin2pro-local/work/vbmeta-pull.img`（sha `2c4b45615599a39ed1a3a5bdac9c139e3514653e62baa7e86bc06719640c4aff`）。检查本地与 Pi 的 .pem/.pk8/.key 未发现 64ed81bb 私钥。
- 反证/局限：未找到 64ed81bb 私钥不等于其不存在；未尝试任何新签名镜像的实机验证；未写 recovery/vbmeta/trustos，未重启。本地私有副本 `qin2pro-local/keys/sign.pem` 不入库。
- 影响：recovery-only 并保持现有 vbmeta 的路径被阻塞；需 (a) 用户提供 64ed81bb 对应私钥，或 (b) 同时重签 vbmeta+recovery（需额外授权），或 (c) 走 trustos dis_avb（需额外授权，未实机验证）。

## C-060 [OBSERVED（静态）] 展讯 dis_avb 离线工具链与未刷入产物在 Pi 上可用；CVE 补丁未实机验证
- 主张：Pi `/usr/local/bin/spd_dump` 是 TomKing062 spreadtrum_flash fork（ELF aarch64，134,008 B，BuildID `430d33929fda41b37dc5e7493bec9edb920fef04`），支持 `dis_avb`（在线，通过 CVE）和 `dis_avb_ex sml_or_teecfg tos`（外部离线修补镜像）；源码 `/home/pi/spd-tools/spreadtrum_flash-main/spd_dump.c:1627/:1631`、`common.c:2702/:2810/:2883`。`dis_avb()` 在 TrustOS 中定位引用字符串 `### enter avb_slot_verify. ###` 的函数并在其 wrapper mov 处写入 `0x52800000`（mov w0,#0）；`bsp_cve_2img()` 将修补后的 tos 合并进带签名 sml/tee 镜像并调整头部，在线 `dis_avb_with_cve()` 最终写 `trustos`。
- 证据：Pi 只读源码检查；Pi 未刷入产物 `avb-active-test/tos-noavb-bsp-bypassed`（1,294,836 B sha `56b674856cdf8f5be2978663ca8bdf3440b70497dd1f90a85529bf1a27de22e4`）与 `offline-test/tos-noavb-bsp-bypassed`（1,294,836 B sha `af8215b640cb5b89555e3f6ee0a572c4292210b0f7a714e32dc113082d655800`）；详见 `research/evidence/2026-12-20/e018_key_disavb_inventory.txt`、`research/NOTES-018.md`。
- 反证/局限：仅只读源码/产物；未运行 `dis_avb`、未写 trustos、未重启；产物不是 OEM 正常签名，是否被本机 BootROM/TrustOS 接受 NOT_TESTED；Pi 上未找到 avbtool。`dis_avb_ex` 会原地调用 `bsp_chsize()` 截断输入 sml 到 `0xdf04`（57,092 B），绝不能在原始备份上运行。
- 影响：若选择 trustos 旁路，需额外写 trustos 授权、当前 trustos/sml 备份与恢复方案；不能声称已验证或已禁用 AVB。

## C-061 [OBSERVED（静态）] 当前 active vbmeta 顶层签名在 sign.pem 对应公钥（7728e30f…）下通过 avbtool 验证
- 主张：使用 AOSP external/avb avbtool.py（207,502 B，sha256 `e5a664a38db623da00f080219bc0ee60a640a9dc4a872803616fae4938ac749b`）对 Pi 上 active vbmeta 只读备份（`/home/pi/spd-tools/qin2pro/device-backup/raw/small/vbmeta`，1,048,576 B）执行 `verify_image`，输出 `vbmeta: Successfully verified SHA256_RSA4096 vbmeta struct`；内嵌顶层公钥哈希 `7728e30f…` 与 sign.pem 一致。进程 RC=1 来自随后未提供 `--expected_chain_partition boot` 的 descriptor 检查，未 follow 完整链。
- 证据：`research/evidence/2026-12-20/e018_vbmeta_signature_verify.txt`；见 `research/NOTES-018.md` C-059。
- 反证/局限：此结果只证明当前 active vbmeta 顶层签名与 sign.pem 公钥一致，未证明重新签名的 vbmeta 会被展讯 bootloader 接受，也未验证写入 vbmeta 的安全性；未改设备。

## C-062 [CONFIRMED（静态来源）] 公开 depesh1977/Xiaomi-Qin-2 的 Qin/qin2pro 设备树与当前 Qin 2 Pro TWRP recovery 匹配
- 主张：Pi 上 `/home/pi/spd-tools/qin2pro/device-backup/raw/small/recovery`（41,943,040 B，sha256 `44d3c87c245a04acf5528f095657b840ad9b10bb364be457ef2cb821d55f107e`）解包得到的 kernel（sha256 `d33c86fad5cb1f025fdbd3a120adc5abf1227aac5779666c068f6d8542b761d4`）与 recovery_dtbo（sha256 `67523e7baa3a6f5a1ccacb52f8844c3c339fd46d83b37909a28ddad19fb155af`）逐字节等于公开仓 `depesh1977/Xiaomi-Qin-2` 提交 `5365714a2194757ef29e0d7323f73803dab2deec` 的 `Qin/qin2pro/prebuilt/zImage` 与 `prebuilt/dtbo`；当前 ramdisk 的 `etc/recovery.fstab` 与该仓 `prebuilt/recovery.fstab` 仅 CRLF/空白差异；当前 ramdisk 含该仓 `recovery/root` 的 `ueventd.rc`、`vendor/manifest.xml`、`sbin/load_modules.sh`，build 日期/指纹与该次构建时段吻合。
- 证据：`research/NOTES-019.md`、`research/evidence/2026-12-20/e019_twrp_device_tree_sources.txt`、`logs/E-019/device_tree_sha256.txt`；项目 `device/twrp/Qin/qin2pro/` 为该仓文本/配置文件的 LF 化 overlay（22 个上游文件中不含专有二进制的部分）。
- 反证/局限：该仓只有 4 个提交且 README 描述的是另一款 Xiaomi Qin 2（SC9832E），硬件规格说明不采用；当前 ramdisk 的完整重建命令不可得，只能证明来源匹配而非逐字节重建成功；TWRP 实机可启动/触控/挂载来自用户报告，本次未采日志。

## C-063 [OBSERVED（静态根因）；候选静态 PASS，runtime NOT_TESTED] 当前 TWRP USB 不工作与 legacy android_usb init / ConfigFS-only 内核不匹配一致；ConfigFS ADB 候选已静态封装
- 主张：当前 TWRP ramdisk 的 `init.recovery.usb.rc`（5,646 B，sha256 `3a6299d5e72a9e79cd6bb749b048688fe5de9ebb24fe7d31b4c6765593d08ca5`）是 AOSP 9 legacy `init.usb.rc`，只写 `/sys/class/android_usb/android0` 并定义 `service adbd /system/bin/adbd`（ramdisk 只有 `/sbin/adbd`）。当前 TWRP 内核内嵌 config 与 stock 4.4.147 设备 config 相同（`d5cd8a5c…`）：`CONFIG_USB_CONFIGFS=y`，无 `CONFIG_USB_ANDROID`/`CONFIG_USB_G_ANDROID`；因此 legacy gadget 不会由内核创建。用户报告 TWRP 触控/分区挂载正常仅 USB 完全不工作，与该静态机制一致（因果仍不能替代实机验证）。
- 修复：项目新增 `device/twrp/Qin/qin2pro/recovery/root/init.recovery.usb.rc`（46 行，sha256 `4b0391ba0c794d6544c36852520402895f8ae23970c849ca37d47192676639f1`），`on init` 挂载 configfs、创建 `g1`/`b.1`/`strings`/`ffs.adb`，`on boot` 设置 `sys.usb.controller=musb-hdrc.0.auto`/`sys.usb.configfs=1`/`sys.usb.config=adb`，`sys.usb.ffs.ready=1` 后将 `ffs.adb` symlink 到 `b.1/f1` 并写 UDC，复用 `init.rc` 的 functionfs 挂载与 `/sbin/adbd`；`system.prop` 默认 `sys.usb.config=adb`。`scripts/pack_bootimg_qin_full.py --ramdisk` 用当前 TWRP 模板生成候选 `qin2pro-local/E-019/recovery/recovery-qin2pro-e019-twrpconfigfs-unsigned.img`（41,943,040 B，sha256 `dd55fa68632ec2914327a6a2612b9ef0c1d1fbb09c9ab6aecbd10516e76bbb09`）：kernel/dtbo 不变，ramdisk gzip 13,908,212 B，header diff `[16,17,576..595,1637]`，header id 重算为 `59a6d555…`；解包后 `init.recovery.usb.rc`（INIT_MATCH）与 `prop.default`（PROP_MATCH，sha `50cfcb…`，行 47/106 adb）校验通过。
- 证据：`research/NOTES-019.md`、`research/evidence/2026-12-20/e019_usb_root_cause.txt`、`e019_candidate_build.txt`、`logs/E-019/`（8 文件 + SHA256SUMS）、`device/twrp/README.md`。
- 反证/局限：未刷写、未重启、未采集 TWRP USB/ADB 运行日志；候选 unsigned 且无 AVB footer，当前 recovery chain 公钥 `64ed81bb…` 无对应私钥，不能在用户“不得使用无签名版本（除非 dis_avb）”约束下直接写入；设备 2026-12-19 18:57 UTC 经 Pi 查询不在线（lsusb 无 Qin、fastboot 空、ping 失败），需要用户重新连接才能做任何实机验证。

## C-064 [OBSERVED（机制）；具体部件 INCONCLUSIVE] Pi 4 VL805 xHCI 发生 Host System Error 并死亡；重启 Pi 恢复，但 USB 端口反复 over-current、设备重枚举
- 主张：2026-12-19 约 18:29:20 UTC（由 uptime 与 dmesg timestamp 推算），Pi 4（kernel `6.18.33+rpt-rpi-v8`，VL805/806 xHCI `0000:01:00.0`）dmesg 出现 `WARNING: Host System Error`，随后 `Abort failed to stop command ring: -110`、`xHCI host controller not responding, assume dead`、`HC died; cleaning up`，所有 USB 设备断开；此前的 `usb 1-1.2: usbfs: usb_submit_urb returned -19`（11 行）均晚于 HSE，是结果而非原因。2026-12-20 00:05:49 UTC 重启 Pi 后控制器恢复；但 88.678511 s 起 8 个端口反复 `over-current change`，截至 00:10:10 UTC 共 265 行，期间 Qin/Redmi 多次断开重枚举；00:10:10 UTC Qin 无线 ADB `192.168.1.147:5555` 恢复。`vcgencmd get_throttled` 重启前后均 `0x0`，该值不覆盖 USB VBUS 端口过流。
- 证据：`research/NOTES-020.md`、`research/evidence/2026-12-20/e020_pi_vl805_crash.txt`（已脱敏）、私有完整 dmesg `qin2pro-local/work/pi-xhci-2026-12-20/preboot-full.txt`（2012 行，不入库）。
- 反证/局限：over-current 日志支持供电/过流，但未做替换法（仅 Qin/换线/PSU/外供电 hub），不能区分具体是负载、线缆/接口、电源适配器、内部 hub 还是 VL805/硬件退化；未保存重启前完整 journal；未写/刷写/重启 Qin。
- 影响：USB 不稳定会威胁 fastboot/刷写的可靠性；刷写前必须在 Pi 上检查 `dmesg | grep -c 'over-current change'` 与 `lsusb -t`，出现过流或反复断开时停止刷写。E-020 只解释基础设施事故，不改变 P3 的 AVB/授权边界。
- 后续复查（2026-12-20 11:50:55 UTC，只读）：Pi uptime 11:45；VIA Labs 4 端口 hub 仍以 Bus001 Port001 Dev002 枚举，但无下游设备；`over-current change` 计数 1215，最后计数约 42085.95 s，`1-1-port2` 在 42104–42112 s 反复无法枚举；本次启动未出现新的 HSE/HC died 行；Qin USB 仍不在线，adb 仅见 Redmi 无线。hub 下游不能视为正常（补证 C-064）。
- 单 Redmi 复查（2026-12-20 12:13:57–12:15:16 UTC，只读）：仅连接 Redmi 时，端口2先经 43635–43640 s 多次 `Cannot enable`/power cycle/unable enumerate，43644.242 s 枚举为 Dev068（`18d1:4ee7`/usbfs/480M）；约 79 s 后仍为同一 Dev068，dmesg 无新增，当前可检索 over-current 计数 573（旧行环缓覆盖，最后时间戳仍 42085.952538），无 HSE/HC died；Redmi USB ADB online，Qin 无线 ADB 仍 online。单设备可达枚举成功但初期不稳，需更长观察与 Qin-only 对照（补证 C-064）。
- 单 Redmi 长时复查（2026-12-20 13:31:20 UTC，uptime 13:25）：同一 Dev068 已保持约 77.6 分钟（4656 s），无新 USB 断开/重枚举；dmesg 最后一行是无关 Wi-Fi 消息（44741.94 s）；over-current 可检索计数 572（旧行环缓覆盖），最后时间戳仍 42085.952538 s；HSE/HC died/Abort failed 计数 0。单 Redmi 长时稳定，弱化“Redmi 负载导致过流”的假设（补证 C-064）。
- 单 Qin 同口同线对照（2026-12-20 14:03:55–14:04:17 UTC）：拔 Redmi 只插 Qin 后，VIA Hub 下无下游设备，`lsusb` 不见 Qin；Pi dmesg 50235–50303 s 持续 `Cannot enable`/`attempt power cycle`/`unable to enumerate USB device`，50257.53 s 仅短暂出现 `new high-speed USB device number 28`；无新过流（最后时间戳仍 42085.952538 s），无 HSE/HC died；Qin 无线 ADB online，`sys.usb.config=adb`/`sys.usb.state=adb`/`ffs.ready=1`/`adbd=running`。故障跟随 Qin 设备/线缆/接口组合，下一步隔离直插 Pi、换线与 USB 模式（补证 C-064）。
- Qin 换线复查（2026-12-20 14:11:44 / 14:13:35 UTC）：换线后 Qin 在端口2枚举为 Dev004（`18d1:4ee7`，usbfs，480M，Product `Spreadtrum Phone`，bcdDevice 4.04），adb USB online；约 126 s（2.1 分钟）后仍为同一 Dev004，dmesg 无新 USB 错误；过流计数 163（最后时间戳仍 42085.952538 s），无 HSE/HC died。旧线缆/接头路径是之前单 Qin 失败的直接变量；仍需更长 soak（补证 C-064）。

## C-065 [CONFIRMED（运行时）] Windows adb 因 Qin USB gadget 序列号为空而丢弃 ADB interface；写入非空 serialnumber 后恢复
- 主张：Windows platform-tools adb 37.0.0-14910828 下，Qin USB 处于 `mtp,adb`，MTP 与 ADB interface PnP 均正常（ADB MI_01 `Android Composite ADB Interface`，provider OPLUS，oem54.inf，WinUSB 11.0.0.0，problem 0），但 `adb devices -l` 为空；trace 为 `usb_windows.cpp:571 adding a new device ...` → `usb_windows.cpp:603 cannot get serial number: 参数错误。 (87)` → `usb_windows.cpp:442 usb_cleanup_handle`。设备根因：`/config/usb_gadget/g1/strings/0x409/serialnumber` 实际内容长度 1 字节（仅换行），尽管 `ro.serialno`/`ro.boot.serialno` 有值且 vendor init `/vendor/etc/init/hw/init.s9863a1h10.usb.rc:9` 有写 `$ro.serialno` 的行。root 把 `ro.serialno` 写入该文件（首次 UDC 绑定 EBUSY，Android 框架自动重绑）后，Windows 弹出 USB 调试授权，adb 正常上线；复查 serialnumber 长度 20 字节、`sys.usb.config/state=mtp,adb`、`init.svc.adbd=running`；临时脚本 `/data/local/tmp/qin_fix_serial.sh` 已删除。
- 证据：`research/NOTES-021.md`、`research/evidence/2026-12-20/e021_windows_adb_serial_rootcause.txt`。
- 反证/局限：这是 adb 平台实现差异——Linux adb 容忍空 USB serial 并显示 `(no serial number)`，Windows adb 的 serial 查询失败即清理设备；与 USB 枚举/MTP 正常及 Pi 旧线枚举失败属独立层。只验证当前 Windows 主机与当前运行时；configfs 运行时写入在重启后是否保持未验证，持久化需在 vendor init 时序/权限或内核 gadget 路径修复。未写块设备、未重启、未刷写。

## C-066 [OBSERVED（静态）] E-019 TWRP ConfigFS init 已写入非空 serialnumber，不依赖运行时补写
- 主张：`device/twrp/Qin/qin2pro/recovery/root/init.recovery.usb.rc`（46 行，sha `4b0391ba…`）包含 `serialnumber qin2pro`、manufacturer `Qin`、product `Qin 2 Pro Recovery`，并创建 `g1`/`b.1`/`ffs.adb`、在 `ffs.ready=1` 后绑定 UDC `musb-hdrc.0.auto`；`system.prop` 有 `sys.usb.config=adb`、`ro.adb.secure=0`。
- 证据：`research/NOTES-019.md`、`research/NOTES-021.md`、`device/twrp/Qin/qin2pro/recovery/root/init.recovery.usb.rc`。
- 反证/局限：仅静态读取；TWRP 运行时 USB/ADB/授权行为 NOT_TESTED。

## C-067 [CONFIRMED（静态，AVB 格式/自洽签名）] scheme B 签名 recovery 与 vbmeta 候选通过 avbtool 验证；除 recovery chain 公钥外 10 个 descriptor 保持不变
- 主张：以 `sign.pem`（AVB 公钥 sha1 `2597c218…`/sha256 `7728e30f…`）为 E-019 unsigned recovery（41,943,040 B，payload 至 31,277,056 B，sha `dd55fa68…`）追加 SHA256_RSA4096 AVB footer，得到 `recovery-qin2pro-e021-signed.img`（41,943,040 B，sha `80a1367160ca92aa7530d756d1e886d7e5d340f51003aa3ada6fd9a98ab484f9`；footer pubkey `2597c218…`，rollback 0，flags 0，release `avbtool 1.1.0`，digest `eb3b4787…`）。以 avbtool 1.3.0 生成新 vbmeta struct（14,336 B，sha `77f9b70e…`），11 个 chain 顺序与 active vbmeta 相同；recovery(2) 公钥由 `29dc6574…` 换为 `2597c218…`，其余 10 个 chain 公钥/descriptor 逐字节相同；组装 struct + 零填充 + 重建的 DHTB trailer（hash `9f1bd24b…`）为 `vbmeta-qin2pro-e021.img`（1,048,576 B，sha `b8e0bf43a1dc5f10947d152088cd98b6c84e2427442c4256abb826d4d1e429a2`）。`verify_image` 对 vbmeta（含 11 个 `--expected_chain_partition`）与 signed recovery 全部成功，RC=0。
- 证据：`research/NOTES-021.md`、`research/evidence/2026-12-20/e021_scheme_b_signing.txt`、`logs/E-021/`（verify_summary.txt、structural_check.txt、recovery_footer_compare.txt、new_recovery_footer_info.txt、orig_twrp_footer_info.txt、SHA256SUMS）。
- 反证/局限：仅静态签名/格式自洽；私有候选 `qin2pro-local/E-021/{recovery,vbmeta}/` 不入库；展讯 bootloader 是否接受重签 vbmeta、DHTB 强制校验、flags=2 行为、写入失败/断电恢复、TWRP ConfigFS USB 运行时均 NOT_TESTED；未写/刷写/重启/进 fastboot；boot 镜像未改，但共享 vbmeta 的 boot descriptor 保持仅降低理论风险，不等于已验证 boot 一定不受影响。

## C-068 [OBSERVED（静态）；强制校验 UNKNOWN] vbmeta 分区尾部存在 DHTB trailer，hash 覆盖前 16,384 B
- 主张：当前 active vbmeta 分区（1,048,576 B）前 14,336 B 为 vbmeta struct，offset 1,048,064 起最后 512 B 为 trailer：magic `DHTB`、version 1、32 B SHA-256 = SHA-256(分区前 16,384 B)、offset 48 处 LE u32 `0x4000`，其余为 0。pulled active vbmeta 的 trailer hash 为 `9efa73b211598b6743361fa28ddf23985b6282d7864c0189ff7f409b5aee01bd`，按公式重建逐字节一致；PAC `extracted/vbmeta.img` 同样存在该 trailer（hash `7a68b2a1…`）。E-021 新 vbmeta 已重建该 trailer（hash `9f1bd24b…`）。
- 证据：`research/NOTES-021.md`、`research/evidence/2026-12-20/e021_scheme_b_signing.txt`、`logs/E-021/structural_check.txt`。
- 反证/局限：只由两处镜像观测到字段与公式；展讯 bootloader 是否校验 DHTB、是否还校验其他内容，UNKNOWN；未实机。

## C-069 [CONFIRMED（构建/静态血统判定）] 设备/stock 12117 的 FTS 核心属于 focaltech_touch_V2_2 legacy 命名/API 血统，而非当前 V3；E-008 V3 选型被取代
- 主张：设备 kallsyms 与 stock 12117 `vmlinux.nm` 的 82 个 `fts_*` 文本符号完全一致（双向差集 0），包含 V2_2 核心 `fts_ts_interrupt`（V2_2 `focaltech_core.c:1225`）、`fts_i2c_read_reg`（`focaltech_i2c.c:182`）、`fts_i2c_init`（`:219`）、`fts_gesture_init`（`focaltech_gesture.c:623`）、`fts_lic_upgrade`（`focaltech_flash.c:1324`）；不含 V3 的 `fts_irq_handler`/`fts_bus_*` 命名。V2_2 配置构建（E-022）得到 149 个 `fts_*` 文本符号，`fts_i2c_read_reg` stock 54 条 vs V2_2 54 条、`mnemonic_equal=54`（逐助记符一致）；`fts_ts_interrupt` 393/460 `mnemonic_equal=142`、`fts_gesture_init` 92/58 `mnemonic_equal=23`、`fts_ts_probe` 708/1235 `mnemonic_equal=65`、`fts_i2c_init` 2/19 `mnemonic_equal=0`。结论边界：支持 V2_2 核心血统与 `fts_i2c_read_reg` 同源，不支持逐指令全等；其余函数差异可能来自配置、编译/内联或 OEM 增补。
- 证据：`research/NOTES-022.md`、`research/evidence/2026-12-21/e022_symbol_diff.txt`、`e022_disasm_cmp_v22.txt`、`e022_build_summary.txt`、`logs/E-022/`（build.log、fts-symbols.txt、resolved.config、vmlinux.nm 等，SHA256SUMS 校验通过）；源码在 `C:/Users/drq-b/dsh/qin2pro-kernel-tree/drivers/input/touchscreen/zte_touchscreen/focaltech_touch_V2_2/`。
- 反证/局限：仅符号/助记符级静态对比；OEM 原厂源码不可得；未做操作数/控制流完整等价证明；触摸 probe/IRQ/坐标/固件升级运行时 NOT_TESTED；V3 同名 `fts_ft8006p_*` 存在但指令数/mnemonic 差异大（stock 44/679/52/52/145 vs V3 53/751/58/58/161，mnemonic_equal 6/89/8/8/20），不能直接挪用。

## C-070 [OBSERVED（构建/静态）] E-022 FTS V2_2 配置构建通过但设备 82 符号仍缺 8、多 75；resolved config 仅触摸三行变化
- 主张：`qin2pro_fts_v22_defconfig`（qin2pro_aw87339_defconfig 仅改 FTS_V2_2=y/FTS_V3=n）经 clean-e022（0001–0004）+ GCC 4.9 构建 `BUILD_RC=0 WARNINGS=0 ERRORS=0`、release 4.4.147。resolved.config 109,171 B sha `281b6eabcd9acd4137d1b42531204bb48f13f251354f1e0b8da89921958be73e`；相对 E-017 resolved.config 仅 `TOUCHSCREEN_FTS_V3 y→n`、`TOUCHSCREEN_FTS_V2_2 n→y` 与默认 `# CONFIG_TS_FTS_MTK_INTERFACE is not set` 三行变化。产物：Image 17,298,272 B sha `ce2765919eeecbf25d25ce7107f9bd434764834a042da55b8a47f3b57514a91a`；Image.gz 6,996,444 B sha `59db833fb40bd48356ebcb9262e175c40383d8f1bdcbabd474303fc8631d6c4f`；vmlinux sha `6bf552db56a51b996bca792802be076f5dcafee3a748341d30dc22050d2270f5`；模块 leds `f65339fa…`、vibrator `cc713f4d…`，vermagic 同前。符号：V2_2 149 vs device 82，missing 8 = `fts_crc16_calc_host`、`fts_ft8006p_{get_hlic_ver,lic_upgrade,param_upgrade,upgrade,upgrade_mode}`、`fts_lic_upgrade`、`fts_resume_work`；candidate_only 75。
- 证据：`kernel/configs/qin2pro_fts_v22_defconfig`（sha `8bd9d5cfb5df1baa77a62790114ae71881f2a2ac97a3f259c799597b408ca951`）、`logs/E-022/`、`research/evidence/2026-12-21/e022_build_summary.txt`、`e022_symbol_diff.txt`、`research/NOTES-022.md`。
- 反证/局限：仅构建/静态；缺少的 8 个符号不等于功能失败，多出的 75 个也可能是测试/多芯片代码被配置编入；Image/模块未加载、未启动、未刷写；不能把 E-022 Image 当作 P3/P4 可用镜像。

## C-071 [OBSERVED（静态矛盾；机制 UNKNOWN）] 设备/stock IKCONFIG 写 ADAPTIVE=y 但设备/stock 二进制是 fts_* 且无 ats_*，config 键不能直接映射本树触摸选项
- 主张：设备 `/proc/config.gz` 与两版原厂 boot IKCONFIG 文本（sha `d5cd8a5c…`）含 `CONFIG_TOUCHSCREEN_ADAPTIVE=y`、无 `CONFIG_TOUCHSCREEN_FTS_V2_2`/`FTS_V3`；但设备/stock 12117 二进制文本符号含 82 个 `fts_*`、无 `ats_*`/`focaltech_*` 符号，且命名/反汇编支持 V2_2 血统（C-069）。Hadenix `adaptive-ts` 目录编译的是 `ats_*`（ats_focaltech.c），`CONFIG_TOUCHSCREEN_ADAPTIVE=y` 不会产生 `fts_ts`。因此 OEM 构建里该配置键的 Kconfig/Makefile 语义与本树不同，或 OEM 有树外/改名驱动；具体机制 UNKNOWN。
- 证据：`research/evidence/2026-12-19/e016_symbol_coverage.txt`、`research/evidence/2026-12-21/e022_symbol_diff.txt`、`research/NOTES-022.md`、`kernel/configs/qin2pro-device-4.4.147.config`。
- 反证/局限：仅静态符号/配置对照；未取得 OEM 源码或 Kconfig 验证；不能仅凭 config 键选驱动，也不能据 `ADAPTIVE=y` 推断设备实际使用 adaptive-ts；后续需要以二进制符号/反汇编/运行时 probe 为准。

## C-072 [CONFIRMED（静态来源定位；等价性未证）] E-022 V2_2 缺失的 8 个 FTS 符号可根因分类：1 个配置关闭、5 个 FT8006P 缺失、1 个 ECC helper、1 个不同 resume 实现
- 主张：`fts_lic_upgrade` 在 V2_2 有源码（`focaltech_flash.c:1324`，signature 带 `struct i2c_client *`）但被 `FTS_AUTO_LIC_UPGRADE_EN=0`（`firmware_config/firmware_default/focaltech_config.h:204`）及 `#if` 区间（`focaltech_flash.c:1174-1360`、调用点 :1635-1636）编译掉；5 个 `fts_ft8006p_*` 因 V2_2 IC 列表（`focaltech_flash.c:71-86`：ft8006/ft8006u 等，无 ft8006p）和文件树（仅 `focaltech_upgrade_ft8006.c`，无 ft8006p 文件）不存在；`fts_crc16_calc_host` 与 V2_2 `static fts_pram_ecc_calc_host`（`focaltech_flash.c:91`，:267 调用）算法同族（INFERRED，未做指令级等价证明）；stock `fts_resume_work`（352 B/88 ins）直接调用 GPIO 复位（`irq_set_irq_type`/`gpio_to_desc`/`gpiod_direction_output_raw`/`msleep`）并走恢复/手势/IRQ 尾段，与 V2_2 `fts_tpd_resume_work_callback`（`focaltech_core.c:1592`，444 B/111 ins，使用 `fts_power_source_ctrl`/`pinctrl_select_state`）不是简单改名。
- 证据：`research/NOTES-023.md`、`scripts/fts_gap_compare.py`（sha `440c92160443ee751c53154455a6ac608f94a219073cfb525cbab7384f5b3567`）、`research/evidence/2026-12-21/e023_fts_gap_analysis.txt`（100 行，sha `b02acbcdad88d75134bc82babedc82d1b44a3d019cf5fbe4c7ca3022a93ba9da`，含 stock 8 函数的 symtab 边界/大小、V2_2 对应函数大小与调用图）；源码在 Hadenix `02656cbf` 的 `drivers/input/touchscreen/zte_touchscreen/focaltech_touch_V2_2/` 与 `focaltech_touch_v3/`。
- 反证/局限：仅静态来源定位，未改源码、未构建、未运行；函数大小为“下一 STT_FUNC 边界”推断（含对齐/padding），ins 数为 capstone 线性反汇编；stock 与 V2_2 的差异可能还含其他配置/版本差异；不能因分类 PASS 宣称可编译、可等价或触摸已恢复。

## C-073 [OBSERVED（静态）] stock 12117 FT8006P 与 V2_2 FT8006 为同族（client API；get_hlic_ver 42/44 归一化相同，仅 #2/#3 字节序差异），V3 无 client 版本不可直接照搬；未找到完全同源公开 ZTE 变体
- 主张：stock `fts_ft8006p_get_hlic_ver` 与 V2_2 `fts_ft8006_get_hlic_ver` 均 176 B/44 ins，屏蔽地址/符号并保留十进制偏移后 42/44 相同，仅指令 006/007 交换 `ldrb [x20,#2]` 与 `ldrb [x20,#3]`（stock 为 `(hlic_buf[3]<<8)+hlic_buf[2]`，V2_2 为 `(hlic_buf[2]<<8)+hlic_buf[3]`）。stock `fts_ft8006p_upgrade_mode` 679 ins 使用 `struct i2c_client *` + `fts_i2c_write/read` + `fts_fwupg_enter_into_boot` 模型；V3 `focaltech_upgrade_ft8006p.c` 同名函数 751 ins、无 client 参数/直接全局 API。stock helper `cal_lcdinitcode_checksum/find_bank/print_data/cal_lcdinitcode_ecc` 大小为 472/216/136/1172 B，V2_2 对应 456/内联/172/1260 B，同族但非相同。
- 证据：`research/evidence/2026-12-21/e023_fts_gap_analysis.txt` 的归一化 diff 与 calls 段；GitHub 授权 code search（不打印 token）查询 `fts_ft8006p_lic_upgrade`、`fts_ft8006p_upgrade_mode`、`fts_ft8006p_get_hlic_ver`、`fts_resume_work focaltech`、`fts_tpd_resume_work_callback`、`path:zte_touchscreen fts_ft8006p_get_hlic_ver`、`path:zte_touchscreen fts_resume_work`，未命中与本 stock 客户端参数版完全同源公开 ZTE V2_2 变体（多为 V3/MTK/其他机型）；Sourcegraph API 返回 403。
- 反证/局限：静态反汇编/源码对照；公开检索无结果只表示“未找到”，不等于私有或不存在；未做运行时验证，未证明 V3 数据表/协议不可用，只证明函数接口与控制流不同代际，不能直接复制。

## C-074 [CONFIRMED（构建/静态符号；等价性/运行时 NOT_TESTED）] E-024：唯一开启 V2_2 `FTS_AUTO_LIC_UPGRADE_EN`（0→1）可补齐 `fts_lic_upgrade`，missing 8→7，其余 `fts_*` 名称集合与 config 不变；与 stock 非指令等价
- 主张：在 Hadenix 02656cbf + 0001..0004 + 单行 0005（`kernel/patches/0005-fts-v22-enable-auto-lic-upgrade.patch`，`focaltech_config.h:204`）上，使用 `qin2pro_fts_v22_defconfig`、GCC 4.9、固定 KBUILD 环境构建 exit 0、0 warning/0 error；E-024 `fts_*` 文本符号 150（E-022 149），仅新增 `fts_lic_upgrade`（`ffffff800861e9b8 T`），相对设备/stock 82 个 missing 7（`fts_crc16_calc_host`、`fts_ft8006p_{get_hlic_ver,lic_upgrade,param_upgrade,upgrade,upgrade_mode}`、`fts_resume_work`）、candidate_only 75 同 E-022；resolved.config 109,171 B sha `281b6eabcd9acd4137d1b42531204bb48f13f251354f1e0b8da89921958be73e` 与 E-022 `cmp` 完全相同。Image 17,298,272 B sha `fd8a10901456f6f9efdcb41325c8ea9265cf19366a8e435d3614a2dfea0bc8ae`、Image.gz 6,997,238 B sha `a4da663406c91375499414507a9009e4caf7831b97d49cf434ffdc213190909b`、vmlinux 192,641,136 B sha `1b483f78d4f84989c9b9b5c679c6d9db21820bb3cbd8ebfaba4101e7c5a88fdf`；模块 leds `bc783d1c…`、vibrator `66d7d77d…`。`fts_lic_upgrade` stock 202 ins/808 B、E-024 215 ins/860 B，助记符相同 68，归一化（地址/符号屏蔽、偏移保留）58（全 `0x` 屏蔽 59）；观察到额外 printk 与数据偏移差异，非逐指令等价。
- 证据：`research/NOTES-024.md`、`research/evidence/2026-12-21/e024_build_summary.txt`、`e024_symbol_diff.txt`、`e024_disasm_cmp.txt`、`logs/E-024/`（19 文件 + SHA256SUMS）、`scripts/disasm_text_diff.py`、`kernel/patches/0005-fts-v22-enable-auto-lic-upgrade.patch`。
- 反证/局限：仅构建/静态符号与单函数反汇编；未做同 O 重复构建；跨 O 路径不同（e024-lic vs e022-v22）不比较 Image 字节；未比较受同一宏影响的 `fts_fwupg_auto_upgrade` 等调用者；stock 与 V2_2 版本差可能贡献差异；未加载/运行/测触摸/升级；不能宣称等价或功能已恢复。

## C-075 [CONFIRMED（构建/静态符号；等价性/运行时 NOT_TESTED）] E-025：补丁 0006 按 stock client 模型新增 V2_2 FT8006P 支持并导出 `fts_crc16_calc_host`，`fts_*` 150→156，设备缺失 7→1（仅余 `fts_resume_work`）
- 主张：clean baseline Hadenix `02656cbf` + 0001..0005 + 新增 `kernel/patches/0006-fts-v22-add-ft8006p-support-and-export-crc16.patch`（28,887 B，LF-only，sha `7b6da2100eeeea32560ac052bd4e5efd6fea2c6dd7269614076229e3c33c3ece`）在 `clean-e025` 依次应用；`qin2pro_fts_v22_defconfig`、GCC 4.9、固定 KBUILD 环境构建 exit 0、0 warning/0 error，resolved.config 109,171 B sha `281b6eabcd9acd4137d1b42531204bb48f13f251354f1e0b8da89921958be73e` 与 E-024 逐字节相同。补丁新增 V2_2 `focaltech_flash/focaltech_upgrade_ft8006p.c`（897 行，由 V3 文件按 stock/V2_2 `struct i2c_client *` API 改写；get_hlic_ver 采用 `(hlic_buf[3]<<8)+hlic_buf[2]`；upgrade_mode 用 `fts_fwupg_enter_into_boot`/`fts_i2c_write`/0x7A 数据长度/`fts_fwupg_erase`/`fts_flash_write_buf`/`fts_fwupg_ecc_cal`/`fts_fwupg_reset_in_boot`/msleep(400)），注册 `upgrade_func_ft8006p`（ctype `{0x11}`、newmode=true、fwveroff 0x210E、fwcfgoff 0x1F80、appoff 0x2000、paramcfgoff 0x12000、paramcfgveroff 0x12004、pramboot 引用基线 V3 `FT8006P_Pramboot_V1.5_20181119.i` 3682 B），将 V2_2 `static fts_pram_ecc_calc_host` 改名导出为 `u16 fts_crc16_calc_host`（调用点同步），focaltech_flash.h 增加 `FTS_CMD_APP_DATA_LEN_INCELL 0x7A`/extern/原型，flash Makefile 增加 `focaltech_upgrade_ft8006p.o`。符号：候选 `fts_*` 文本符号 156（E-024 150 +6），新增 `ffffff800861d018 T fts_crc16_calc_host`、`ffffff8008627334 t fts_ft8006p_get_hlic_ver`、`ffffff800862859c t fts_ft8006p_lic_upgrade`、`ffffff80086283fc t fts_ft8006p_param_upgrade`、`ffffff80086284cc t fts_ft8006p_upgrade`、`ffffff800862791c t fts_ft8006p_upgrade_mode`；相对设备/stock 82 个 missing 仅 `fts_resume_work`（7→1）、candidate_only 75 不变，device/stock 双向差集 0。反汇编 stock 12117 vs E-025：`fts_crc16_calc_host` 117/117（mnemonic 117、normalized 115）、`get_hlic_ver` 44/44（44/28）、`upgrade` 52/52（52/26）、`param_upgrade` 52/52（52/26）、`lic_upgrade` 145/145（145/76）、`upgrade_mode` 679/696（mnemonic 93、normalized 23）。Image 17,302,112 B sha `b9383078a61201e4030f8a2df2cd0a334d203f0a96c2c554971246da3bb74717`；Image.gz 6,999,210 B sha `5c6e8007aeb430dc2bd8a122a368f11dd6cfaf0287a45b0571b3cb7f8296a94b`；vmlinux 192,736,056 B sha `f6d9bf73f2c73831908f8d00bf7f0c56a3dcb5be925c8e324455b43fb839b66d`；模块 leds 266,352 B sha `8f127b04b52376ef75684bd4dd0ae6d450631f1ceb9a8f7075309c32ace8d81d`、vibrator 234,280 B sha `9fad15d920b68571565d6a01099e3fcd7d9a7792fe3bafd0d33957b95ab71279`，vermagic `4.4.147 SMP preempt mod_unload modversions aarch64`。
- 证据：`research/NOTES-025.md`、`research/evidence/2026-12-21/e025_build_summary.txt`、`e025_symbol_diff.txt`、`e025_disasm_cmp.txt`、`logs/E-025/`（28 文件 + SHA256SUMS 28/28 OK）、`kernel/patches/0005-fts-v22-enable-auto-lic-upgrade.patch`、`0006-fts-v22-add-ft8006p-support-and-export-crc16.patch`。
- 反证/局限：仅构建/静态/反汇编；5 个函数指令数/助记符相同不代表语义等价（normalized 28–115/117），`upgrade_mode` 696 vs 679（候选保留独立 `replace_3gamma`、日志/寄存器/栈帧差），候选树同时编入其他 IC 升级文件致 helper 多份；pramboot 3682 B/首字节 `020bbf22…` 与 stock 3576 B/`020b5b22…` 不一致，未解决；仅一次构建；未加载模块、未运行/启动、未测试触摸 probe/IRQ/坐标/LIC 固件升级、未重封 boot、未连接/写/刷写/重启设备，runtime NOT_TESTED。
