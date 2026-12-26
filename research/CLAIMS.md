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

## C-076 [CONFIRMED（构建/静态符号覆盖；等价性/运行时 NOT_TESTED）] E-026：补丁 0007 对齐 stock 风格 `fts_resume_work` 并关闭三项 V2_2 feature 开关，使设备 82 个 `fts_*` 符号 missing 1→0；与 stock 非指令等价
- 主张：clean baseline Hadenix `02656cbf` + 0001..0006 + 新增 `kernel/patches/0007-fts-v22-align-stock-resume-work-and-features.patch`（4,406 B，LF-only，0 CRLF，sha `e8913a18c6a78390b62e54639fbcff07dfe303ace8f17eb937dafd1327140189`）在 `clean-e026` 依次应用；`qin2pro_fts_v22_defconfig`、GCC 4.9、固定 KBUILD 环境构建 exit 0、0 warning/0 error，resolved.config 109,171 B sha `281b6eabcd9acd4137d1b42531204bb48f13f251354f1e0b8da89921958be73e` 与 E-024/E-025 逐字节相同。补丁把 V2_2 `fts_tpd_resume_work_callback` 改为 `static void fts_resume_work(struct work_struct *work)`（`FTS_INFO("pull up ft800p ic en pin")`、`irq_set_irq_type(...,IRQ_TYPE_EDGE_FALLING)`、suspended 检查、GPIO reset 0→msleep(5)→1、`fts_release_all_finger`、`!is_incell` 时 `fts_reset_proc(200)`、`fts_tp_state_recovery`、清 `fb_tpd_suspend_flag`、`fts_gesture_resume`/失败时 `fts_irq_enable`，ADF/FB 两处 `INIT_WORK` 改绑），并将 `fts_ts_resume` 的 static 原型与定义用 `#ifdef CONFIG_HAS_EARLYSUSPEND` 包裹以避开 `-Werror=unused-function`；同时把 `focaltech_config.h` 的 `FTS_DEBUG_EN`/`FTS_PINCTRL_EN`/`FTS_POWER_SOURCE_CUST_EN` 1→0（`FTS_AUTO_UPGRADE_EN=1`、`FTS_AUTO_LIC_UPGRADE_EN=1` 保持）。符号：候选 `fts_*` 文本符号 153，相对设备/stock 82 个 `missing_in_candidate=0`、`candidate_only=71`（E-025 75），`device_minus_stock=0`/`stock_minus_device=0`；新增 `ffffff800861afec t fts_resume_work` size 0x160（352 B，88 指令）；nm 无 `fts_ts_resume`/`fts_tpd_resume_work_callback`/`fts_power_source_ctrl`/`fts_pinctrl_select_normal`。全量符号覆盖：candidate text 39,752，missing 190（clone 19 + base-absent 171，无 FTS 组）。反汇编 stock `fts_resume_work` @ `ffffff8008614dac` size 0x160/88 ins vs E-026 @ `ffffff800861afec` size 0x160/88 ins：归一化序列比 0.8864，关键调用序列一致（printk/irq_set_irq_type/gpio_to_desc/gpiod_direction_output_raw/msleep×2/mutex/input_event/input_mt_report_slot_state/fts_tp_state_recovery/fts_gesture_resume/fts_irq_enable/fts_reset_proc），但 container_of/FB 偏移、ldurb/sturb 负偏移不同且候选多一条清 `fb_tpd_suspend_flag`（stock 无），非指令等价。Image 17,302,112 B sha `e0a0bbbc31103e21ec802ef2caef61546b307f2a32b4ef92daedb6deb8d3c7ca`；Image.gz 6,997,888 B sha `f392b4f59ad32d22c97fe5251035ec4d8ebe8bcd4e45aba64925bad661fbefd0`；vmlinux 192,727,096 B sha `cd1118402c8b3c01baea7eaee08cb61fb47d161c6846655581a286a81cb6ee7d`；模块 leds `846f4c81…`/vibrator `efdb3002…`。
- 证据：`research/NOTES-026.md`、`research/evidence/2026-12-21/e026_build_summary.txt`、`e026_symbol_diff.txt`、`e026_disasm_cmp.txt`、`e026_symbol_coverage.txt`、`logs/E-026/`（SHA256SUMS）、`kernel/patches/0007-fts-v22-align-stock-resume-work-and-features.patch`。
- 反证/局限：仅构建/静态/反汇编；88/88 指令不代表语义等价（归一化 0.8864、多 fb 字段写、结构偏移不同）；feature 开关值 0 是基于 stock 反汇编/字符串与设备 DTS 缺 pinctrl/regulator 节点的静态推断；`FTS_GESTURE_EN=1` 保留但手势路径/事件未验证；未加载模块、未运行/启动、未测试触摸 probe/IRQ/坐标/suspend-resume/LIC 升级、未重封 boot、未连接/写/刷写/重启设备，runtime NOT_TESTED；只一次构建。

## C-077 [CONFIRMED（静态）] stock 12117 probe 硬编码 FT8006P（0x86/0x22, type 0x11），V2_2 的 _FT3427 配置与 mapping 无 type 0x11；E-026 候选 82/82 符号覆盖仍缺芯片识别/升级选择路径，stock pramboot 3576 B 与源码表不一致
- 主张：stock 12117 ELF（sha256 `57468574644541896b15fcc73a68d62dd04a4ff62a4ac2160eb44cc393a6b2e3`，19,019,574 B）的 `fts_ts_probe` 在正常路径 `0xffffff8008613d48..0xffffff8008613da4` 直接比较 `w0==0x86`、`w0==0x22`，命中后 `mov x2,#0x11` 并写 `ids={0x86,0x22,0x86,0x22,0x86,0xA2,0,0}`；invalid-fw boot-id 路径 `0xffffff8008613f78..0xffffff800861400c` 要求 `id_h==0x86` 且 `(id_l & 0x7f)==0x22`，同样写 type 0x11/上述 ids；probe 在 `0xffffff8008613cf4..0xffffff8008613d0c` 写 `is_incell=1`（[x19,#24]）、`hid_supported=0`（[x19,#25]）。V2_2 基线 `focaltech_touch_V2_2/firmware_config/firmware_default/focaltech_config.h:104` 为 `FTS_CHIP_TYPE _FT3427`（0x34270402，IDC=0/HID=1），无 `_FT8006P` 定义；`focaltech_common.h:57-76` 的 mapping 无 type 0x11 / 0x86,0x22；`focaltech_core.c:286-315` 未命中返回 -ENODATA，`focaltech_flash.c:1858,1886-1905` 按 `ids.type` 选升级函数，故 0006 的 `upgrade_func_ft8006p`（ctype 0x11）在候选配置下不可达。V3 对照有 `_FT8006P=0x86220811`（`:48`）、`:117 FTS_CHIP_TYPE _FT8006P`、mapping 0x11（`focaltech_common.h:72`）。stock `upgrade_func_ft8006p` struct @ `0xffffff80090a7850`（sha256 `32d7725e79b8667ac5e96b3d6d42163e857a7246521caa6ae6782cc9f43e409f`）：`ctype[0]=0x11`、newmode=1、fwveroff=0x210e、fwcfgoff=0x1f80、appoff=0x2000、licoff=0、paramcfgoff=0x12000、paramcfgveroff=0x12004、paramcfg2off=0；pramboot_ptr=`0xffffff80090a78d8`、`pb_length=3576`（0xdf8）；stock pramboot sha256 `c26b1a6748e65f07cf60ca6d9711aa10003d7b63581ac6a5a82d71435b7cbec2`，首32 `020b5b22…`。对比 V3 V1.5 3682 B（min 中 2157 B 不同，prefix=2）、V2_2 FT8006 v1.4 4568 B（3529 B，prefix=0）、FT8006U v0.6 2880 B（2776 B，prefix=1），三份 `.i` 均不匹配 stock 3576 B。
- 证据：`research/NOTES-027.md`、`research/evidence/2026-12-21/e027_stock_probe_chipid.txt`（sha `c226628e…`）、`e027_chip_mapping_source.txt`（sha `a6c34560…`）、`e027_stock_ft8006p_struct.txt`（sha `288b9b5a…`）、`scripts/stock_ft8006p_inspect.py`（sha `fe6b66c0…`）；私有提取件 `qin2pro-local/work/e027/stock_pramboot_ft8006p.bin` 不入公共仓库。
- 反证/局限：仅静态 ELF/源码；未构建、未运行/加载/启动、未读实际 I2C id；硬件 boot-id 是否带 bit7/0x86A2 未实测；stock struct bool 区域 `0000000000000100`（offset 0x40..0x47，byte 0x46=1）与 V2_2 `struct upgrade_func`（`hid_supported`@0x40、`pramboot_supported`@0x41）布局不同，原因 UNKNOWN；stock pramboot 3576 B 属原厂二进制数据，公共仓库仅存脚本/证据，不提交数据本体。

## C-078 [CONFIRMED（构建/静态配置与符号）] 补丁 0008 为 V2_2 增加 FT8006P 配置与 mapping type 0x11；clean-e028 构建 0 warning/0 error、config 不漂移、设备/stock 82 个 `fts_*` 符号 missing 0
- 主张：`kernel/patches/0008-fts-v22-add-ft8006p-chip-config-and-mapping.patch`（1,829 B，LF-only，0 CRLF，sha256 `63ced19311ea58129447f63f3b5805c08870e00148fb86d61e8d06c32c042b14`）在 Hadenix `02656cbf` + 0001..0007 的 clean worktree 上 clean apply；在 V2_2 `firmware_config/firmware_default/focaltech_config.h` 增加 `#define _FT8006P 0x86220811`（line 49）并将 `FTS_CHIP_TYPE` 从 `_FT3427` 改为 `_FT8006P`（line 105），在 `focaltech_common.h` line 74 增加 mapping `{0x11, 0x86, 0x22, 0x86, 0x22, 0x86, 0xA2, 0x00, 0x00}, \`。`qin2pro_fts_v22_defconfig`、GCC 4.9、固定 KBUILD 环境构建 exit 0，`BUILD_RC=0 WARNINGS=0 ERRORS=0`；resolved.config 109,171 B sha256 `281b6eabcd9acd4137d1b42531204bb48f13f251354f1e0b8da89921958be73e` 与 E-024..E-026 逐字节相同；`CONFIG_TOUCHSCREEN_FTS_V2_2=y`、`# CONFIG_TOUCHSCREEN_FTS_V3 is not set`、`# CONFIG_TOUCHSCREEN_ADAPTIVE is not set`。产物：Image 17,269,216 B sha256 `159dfd642de3bf8bc78ff808df176b4ae33a92ed90053c1dcf24ee5e737c075e`；Image.gz 6,981,016 B sha256 `6d2f0010384af52408ffc4108d8cbb295dacf7beff38f29ebf57add0f1d21140`；vmlinux 192,649,040 B sha256 `d02689560e494892ba47c4f3118cb6a02c7282afec7a6ca7aa92f3c48de611d4`；leds 266,344 B sha256 `d8e62815…`、vibrator 234,272 B sha256 `24d6af55…`；vermagic `4.4.147 SMP preempt mod_unload modversions aarch64`。`fts_*` 文本符号 153；`scripts/fts_symbol_diff.py` 实测设备/stock 82 个 missing_in_candidate=0、candidate_only=71、device_minus_stock=0、stock_minus_device=0；nm 含 `pb_file_ft8006p ffffff8009091e28 D`、`upgrade_func_ft8006p ffffff8009091da0 D`、`fts_ft8006p_upgrade_mode ffffff8008626b7c t` 等。
- 证据：`research/NOTES-028.md`、`research/evidence/2026-12-21/e028_build_summary.txt`、`e028_symbol_diff.txt`、`e028_chip_config_mapping.txt`、`logs/E-028/`（20 文件+SHA256SUMS）、`kernel/patches/0008-fts-v22-add-ft8006p-chip-config-and-mapping.patch`；VM 大产物 `out/E-028/` 与 `out/e028-chip/` 不入公库。
- 反证/局限：只验证 clean apply、构建、resolved config、静态配置/mapping 行和符号集合；GCC 4.9 objdump 不支持 `--disassemble=<sym>`，`fts_get_chip_types` 机器码级可达性未验证；boot-id `id_l&0x7f` 与 0x86A2 路径未实测；stock pramboot 3576 B 与 V3 3682 B 仍不一致；未加载模块、未运行/启动、未测触摸 probe/IRQ/坐标/LIC 升级、未重封 boot、未连接/写/刷写/重启设备，runtime NOT_TESTED。

## C-079 [CONFIRMED（静态来源/数据级）] 公开 Volla 仓库的 FT8006P_Pramboot_V1.3_20180921.i 解析出的 3,576 B 与 stock 12117 pramboot 逐字节一致
- 主张：公开仓库 `HelloVolla/android_kernel_volla_mt6763`（commit `e14904901fe526651e09c85acee63401bc445024`，2023-11-29T20:55:56Z）路径 `drivers/input/touchscreen/mediatek/focaltech_touch/include/pramboot/FT8006P_Pramboot_V1.3_20180921.i`（18,103 B sha256 `136caef0136b2a4756a11a2dd5dac95c7b90198acd15fd1ae76f818e47b9ec29`，父驱动 GPL-2.0）解析为 3,576 B，sha256 `c26b1a6748e65f07cf60ca6d9711aa10003d7b63581ac6a5a82d71435b7cbec2`；与 stock 12117 `upgrade_func_ft8006p` @ `0xffffff80090a7850` 的 `pb_length=3576`/`pramboot_ptr=0xffffff80090a78d8` 提取字节（`qin2pro-local/work/e027/stock_pramboot_ft8006p.bin`）逐字节一致（differing_bytes=0）。未使用/不提交 stock pramboot 二进制本体。
- 证据：`research/NOTES-029.md`、`research/evidence/2026-12-21/e029_pramboot_source_match.txt`（sha `6f0465c26433ac2c8de4fc7c2c930bc1feb17bcb26bfccdd22d0c5381a19a3be`）、`scripts/pramboot_compare.py`（sha `32b0c5ed…`）。
- 反证/局限：仅数据级来源匹配；公开树与设备厂商不同；不能证明该表在实际硬件上能被正确加载或进入 bootloader。

## C-080 [CONFIRMED（构建/静态）] 补丁 0009 以 V1.3 3,576 B 表替换 V3 Pramboot 后，E-029 候选 pramboot 与 stock 字节一致，构建 0 warning/0 error 且 config/符号不漂移
- 主张：`kernel/patches/0009-fts-v22-use-stock-match-ft8006p-pramboot-v1-3.patch`（19,641 B，LF-only/0 CRLF，sha256 `32dfd4e0772c17dfb2896d80e23ff952e9f46199ef158891881fb1ff5ac51b30`）在 clean baseline `02656cbf` + 0001..0008 上 clean apply；仅把 V2_2 `focaltech_upgrade_ft8006p.c` 第 42 行 include 从 V3 `FT8006P_Pramboot_V1.5_20181119.i`（3682 B）改为 `../include/pramboot/FT8006P_Pramboot_V1.3_20180921.i` 并新增 18,103 B `.i` 文件。VM los-b1 GCC 4.9、`qin2pro_fts_v22_defconfig` 构建 `BUILD_RC=0 WARNINGS=0 ERRORS=0`；resolved.config 109,171 B sha `281b6eab…` 与 E-026/E-028 逐字节相同；`fts_*` 文本符号 153（不变）。候选 nm `pb_file_ft8006p` @ `0xffffff8009091e28` size `0xdf8`（3,576）提取字节 sha `c26b1a67…`、first16 `020b5b22ffffffffffffff020d6a6d11`、last16 `00020256000000040258000000000000`，与 stock/公开 V1.3 完全相同。产物：Image 17,269,088 B sha `f8634798d948103895a3f8c2cb2603c930513ee095b9ce9bf2e1507a10c934f9`；Image.gz 6,981,025 B sha `2e6373e3c729e62ec49554bb1de0ed7b3fd5e5244a8318f89f8ee5277071fc93`；vmlinux 192,649,048 B sha `5fd6ac677b9cf39571d29dad40ba6bd31e390352e6e3c0d48d513ba6283f1fb3`；模块 leds `16f8106f…`、vibrator `5fdf8694…`。
- 证据：`research/NOTES-029.md`、`research/evidence/2026-12-21/e029_build_summary.txt`（sha `8c79bda1…`）、`e029_symbol_coverage.txt`（sha `762772b7…`，candidate text 39,730、built-in missing 190、FTS 82/153 missing 0/extra 71）、`logs/E-029/`（22 文件+SHA256SUMS）、`kernel/patches/0009-...patch`。
- 反证/局限：仅构建/静态/字节对照；boot-id 0x7f/0x86A2、`fts_ft8006p_upgrade_mode` 696 vs 679 ins、`upgrade_func_ft8006p` bool 结构布局差异仍未消除；未加载模块、未运行/启动、未测 pramboot 进入/升级或触摸，未重封 boot，未连接/写/刷写/重启设备，runtime NOT_TESTED。

## C-081 [CONFIRMED（构建/静态反汇编/rodata）] E-029 候选 `fts_get_chip_types` 机器码与 rodata 表验证 type 0x11 mapping 在位
- 主张：GCC 4.9 objdump 不支持 `--disassemble=<sym>`，E-029 改用地址范围 `objdump -d --start-address=0xffffff8008619418 --stop-address=+0x400` 反汇编 `fts_get_chip_types.isra.3`：`mov x2,#0x130`（304 B=19×16）、`__memcpy`、`cmp w1,#0x13` 循环，逐项比较 `[x0,#8..15]`；`objdump -s` rodata 表 `0xffffff8008a429f8..0xffffff8008a42b28`，entry 0x11 @ `0xffffff8008a42af8` = `11000000 00000000 86228622 86a20000`（mapping `86 22 86 22 86 a2 00 00`），与补丁 0008 配置一致。
- 证据：`logs/E-029/chip_types_disasm_range.txt`（265 行）、`logs/E-029/chip_types_table_dump.txt`、`research/evidence/2026-12-21/e029_chip_types_mapping.txt`（sha `874fa762eafecac0333c6471b7505d7b045cc88d6437596c6ed0e7a989ad7062`）、`research/NOTES-029.md`。
- 反证/局限：验证的是候选二进制中的静态映射表/查找循环，不等于真实硬件 chip-id/boot-id 读取成功或 probe/IRQ/坐标/升级可用；runtime NOT_TESTED。

## C-082 [CONFIRMED（静态反汇编）] E-029 候选的 5 个 FT8006P 函数与 stock 12117 在屏蔽地址/立即数后指令级一致，`upgrade_mode` 为 679/679 全等
- 主张：VM los-b1 GCC 4.9 `nm -S` 显示 stock 与 E-029 候选（vmlinux sha `5fd6ac677b9cf39571d29dad40ba6bd31e390352e6e3c0d48d513ba6283f1fb3`）5 个函数大小/指令数相同：`fts_ft8006p_upgrade_mode` 0xa9c/679、`fts_ft8006p_upgrade` 0xd0/52、`fts_ft8006p_param_upgrade` 0xd0/52、`fts_ft8006p_lic_upgrade` 0x244/145、`fts_ft8006p_get_hlic_ver` 0xb0/44。按 `--start-address/--stop-address` 反汇编后，`scripts/ft8006p_upgrade_compare.py` 归一化（`addr_norm` 屏蔽符号/地址，`imm_norm` 再屏蔽十进制立即数）结果：`upgrade_mode` 679/679 全等；`upgrade` mnemonic 52/52、addr_norm 51/52（#21 `ldr w3,[x2,#2172]` vs `[x2,#3532]`，即 struct+0x2c appoff 读取因数据页不同）、imm_norm 52/52；`param_upgrade` 52/52、addr_norm 51/52（#2180 vs #3540，struct+0x34 paramcfgoff）、imm_norm 52/52；`lic_upgrade` 145/145、`get_hlic_ver` 44/44 全等。E-029 报告中的“696 vs 679 ins”是 E-025（未关 `FTS_DEBUG_EN`）旧候选读数；E-026 补丁 0007 关闭 DEBUG 后 E-029 候选已是 679 ins，以本实验为准。
- 证据：`research/NOTES-030.md`、`research/evidence/2026-12-21/e030_ft8006p_static_compare.txt`（sha `2bca0435699d2884d56eebeef5fa3171003c7ca0a58a762b5bc32f567112f2f4`）、`logs/E-030/`（14 文件+SHA256SUMS）、`scripts/ft8006p_upgrade_compare.py`（sha `04c19ecbb166d113689491574a63c2b918dd3da7e9ecf13d566f52a8acd74d10`）。
- 反证/局限：仅对已构建 ELF/反汇编的静态比较；未验证编译器之外的数据页/ABI 影响、未运行/加载模块/启动/触摸/LIC 升级、未重封 boot、未连接/写/刷写/重启设备，runtime NOT_TESTED。struct bool 区差异见 C-083。

## C-083 [CONFIRMED（静态/源码+反汇编）] boot-id 0x7f 掩码兼容性与候选 mapping 接受集合等价；stock 与 V2_2 `upgrade_func` bool 布局差异保留为 UNKNOWN
- 主张：stock 12117 probe 正常路径要求 id `0x8622`；invalid-fw boot-id 路径要求 `id_h==0x86 && (id_l & 0x7f)==0x22`，u8 下仅接受 `(0x86,0x22)` 与 `(0x86,0xa2)`。V2_2 `fts_get_chip_types()`（`focaltech_core.c:286-315`）对 id 有 `id_h==0||id_l==0` 的早期 -EINVAL，随后 VALID 精确匹配 `chip_idh/chip_idl`、INVALID 精确匹配 `rom_idh/rom_idl` 或 `pb_idh/pb_idl` 或 `bl_idh/bl_idl`；补丁 0008 的 type 0x11 mapping（`focaltech_common.h:57-76`）为 chip `8622` / rom `8622` / pb `86a2` / bl `0000`，bl=0 被早期检查排除。因此候选 VALID 接受集合 `{8622}` 与 stock 相同、INVALID 接受集合 `{8622,86a2}` 与 stock 相同（脚本判定 `INVALID pair sets equal: True`）。静态反汇编显示 stock `upgrade_func_ft8006p` @ `0xffffff80090a7850` 的 `pramboot_supported` 位在 offset 0x46（其余 0x41..0x45 为 0），候选 @ `0xffffff8009091da0` 在 offset 0x41；两 struct 0x88 B 其余数值偏移/指针/回调语义一致（pramboot ptr@0x48、pb_length@0x50=0xdf8、回调@0x60..0x78）。差异字段名/5 个额外全零字节语义 UNKNOWN，不据此改结构。
- 证据：`research/NOTES-030.md`、`research/evidence/2026-12-21/e030_ft8006p_static_compare.txt`、`logs/E-030/{stock,cand}_upgrade_func_ft8006p.hex`、`logs/E-030/SHA256SUMS`；源码位置 `focaltech_touch_V2_2/focaltech_core.c:286-315,325-390`、`focaltech_common.h:57-76`。
- 反证/局限：集合等价仅在 u8、V2_2 源码/mapping 语义层面；未验证硬件实际返回的 chip-id/boot-id、probe/IRQ/坐标/升级/启动；stock struct 布局差异原因与外部模块 ABI 影响未证；另记未深究项：`fts_fwupg_enter_into_boot` stock 0x138/78 ins vs cand 0xe4/57 ins（可能 FTS_DEBUG/配置残留）；runtime NOT_TESTED。

## C-084 [CONFIRMED（静态反汇编）] E-031：`fts_fwupg_enter_into_boot` 78 vs 57 ins 差异来自 stock 额外保护分支；FT8006P 默认 pramboot_supported=1 时两侧都进入 `fts_pram_write_init`
- 主张：stock 12117 ELF 与 E-029 候选 vmlinux（sha `5fd6ac677b9cf39571d29dad40ba6bd31e390352e6e3c0d48d513ba6283f1fb3`）的 `fts_fwupg_enter_into_boot` 分别为 78 与 57 条指令（0x138 vs 0xe4 B），mnemonic 同 27/57、addr_norm 24/57、imm_norm 26/57；调用数 stock 19 / 候选 14。stock 独有调用 `fts_fwupg_check_state`、`fts_fwupg_reset_in_boot`，候选无独有调用。V2_2 源码 `focaltech_flash.c:662-702` 中 `:675-682` 检查 fw valid 并在 valid 时复位到 boot，`:684-687` 在 `pramboot_supported` 时调用 `fts_pram_write_init`，`:696-702` 的 `fts_fwupg_check_state` 位于 `#if 0` 不编译。反汇编静态解释：stock 在 fwvalid 失败路径额外读取 struct byte@0x44，非零才调用 `fts_fwupg_reset_in_boot`；FT8006P stock struct byte@0x44=0，因此跳过。stock 的 `fts_fwupg_check_state` 仅在 `pramboot_supported=0` 的 else 分支可达；FT8006P 两侧 `pramboot_supported=1`（stock@0x46 / V2_2@0x41），因此两侧都走 `fts_pram_write_init`。
- 证据：`research/NOTES-031.md`、`research/evidence/2026-12-21/e031_upgrade_entry_compare.txt`（sha `7798bead9a29f3fecb8dcc200934b13c79c3bf98a2dda37e859db381cf496968`）、`logs/E-031/`（4 个 .dis + README + SHA256SUMS）、`scripts/upgrade_entry_compare.py`（sha `bdf42a6b45c1f676f28f7980b1d8d91304876c4c6c01033aa5c2b01460a788eb`）、`logs/E-030/{stock,cand}_upgrade_func_ft8006p.hex`。
- 反证/局限：stock 源码不可得，额外分支语义由反汇编与 struct 字节推断；stock struct 额外 5 个零字节/字段名与语义 UNKNOWN；仅静态，不等于运行时路径已验证，runtime NOT_TESTED。

## C-085 [CONFIRMED（源码+反汇编静态）] E-031：`fts_pram_write_init` 365/365 指令除地址重定位/struct 标志偏移外等价；候选 ECC 完成轮询 msleep(20) vs stock msleep(1) 为真实 20× 时序差
- 主张：`fts_pram_write_init` 两侧同为 365 条指令，mnemonic 365/365 全同，addr_norm 358/365，imm_norm 365/365，68 个调用序列完全相同。7 处字面差异中，ins#10/37/58/97/121 为 `fwupgrade` 全局加载偏移 stock `#3952` vs cand `#4064`（数据布局/重定位），ins#21 为 `ldrb w0,[x0,#70]`（stock offset 0x46）vs `[x0,#65]`（V2_2 offset 0x41，即 `pramboot_supported`），ins#238 为 `mov w0,#0x1` vs `mov w0,#0x14`（msleep 1 vs 20）。V2_2 `focaltech_flash.c:141-152` 内联 `fts_pram_ecc_cal_algo`：`cmd[0]=FTS_ROMBOOT_CMD_ECC_FINISH`（0xCE），`for (i=0; i<100; i++)`，`msleep(20)`，`fts_i2c_read`，`val[0]==0` 退出，否则 `-EIO`；stock 对应指令为 `msleep(1)`，循环次数同为 100（脚本 `cmd_0xCE=True loop_100=True`）。单次/最长等待静态估算 stock 约 1 ms/100 ms，候选 20 ms/2000 ms，20×。
- 证据：`research/NOTES-031.md`、`research/evidence/2026-12-21/e031_upgrade_entry_compare.txt`、`logs/E-031/{stock,cand}_fts_pram_write_init.dis`、`logs/E-031/SHA256SUMS`；源码 `focaltech_touch_V2_2/focaltech_flash.c:141-152,662-702`。
- 反证/局限：仅静态/源码对照，未运行/加载/测 pramboot 升级；时序差是否导致超时/失败 UNKNOWN；E-032 仅改 `msleep(20)`→`msleep(1)` 单变量验证后仍为构建/静态，runtime NOT_TESTED。

## C-086 [CONFIRMED（构建/静态）] E-032 单变量补丁（ECC 轮询 msleep 20→1）clean 构建 0 warning/0 error，config/符号表与 E-029 不漂移
- 主张：补丁 `kernel/patches/0010-fts-v22-align-ecc-poll-delay-with-stock.patch`（579 B，LF-only/0 CRLF，sha `c7fdb1eae27a537f552b4ac71fef06b9b20f3767c8b57f8a03b74a17c79e273b`）仅改 V2_2 `focaltech_flash.c:143` `msleep(20)`→`msleep(1)`。clean-e032（Hadenix `02656cbf` + 0001..0010）、`qin2pro_fts_v22_defconfig`、GCC 4.9：`BUILD_RC=0`、`WARNINGS=0`、`ERRORS=0`；resolved config 109,171 B sha `281b6eabcd9acd4137d1b42531204bb48f13f251354f1e0b8da89921958be73e` 与 E-029 逐字节相同；`vmlinux.nm` 每侧 95,682 行/93,513 个唯一 symbol name，name/address/type 双向差集 0；`fts_*` 文本符号 153（同 E-029）。产物：Image 17,269,088 B sha `7c0c822235d1b2992052982e7540fd9520611c076a2de33195fa436b50ccf992`；Image.gz 6,981,023 B sha `fdbe419cb94cc2c1f69dd4ffd145b0bf1e3d910b3642d9c4be843435f84ce723`；vmlinux 192,648,880 B sha `62b7ae4e65a4f1068fc62981ba3a651b31ac098da65ffaac06b6c0ee3d357fec`；leds 266,344 B sha `4f4b5ef2…`、vibrator 234,272 B sha `cf51bf98…`，vermagic 4.4.147 SMP preempt mod_unload modversions aarch64。
- 证据：`research/NOTES-032.md`（6,042 B sha `39c7b2c977b043486c9db377779232905105741b40e8da1821ad43ab651a3909`）、`logs/E-032/`（21 文件，其中 SHA256SUMS 20 项校验全过）、`research/evidence/2026-12-21/e032_build_summary.txt`、`e032_symbol_config_check.txt`。
- 反证/局限：仅构建/静态；未加载模块、未运行/启动、未测触摸/ECC/pramboot/LIC 升级、未重封 boot、未连接/写/刷写/重启设备；runtime NOT_TESTED。

## C-087 [CONFIRMED（静态反汇编/二进制）] E-032 唯一编译语义差为 `fts_pram_write_init` 的 ECC 轮询立即数；Image 122 字节差全部归因于立即数/路径字符串/build-id
- 主张：E-029 vs E-032 `fts_pram_write_init` 同为 `ffffff800861ce30` size `0x5b4`；循环 `subs w20,w20,#0x1` @ `ffffff800861d1dc`、`ffffff800861d1e8 bl msleep` 不变；唯一指令差 @ `ffffff800861d1e4` 从 `52800280 mov w0,#0x14 // #20` 变为 `52800020 mov w0,#0x1 // #1`（与源码 msleep(20)→msleep(1) 一致）。`cmp -l` E-029/E-032 Image 共 122 个差异字节：偏移 5,886,437..5,886,438（2 B，0x80/0x02→0x20/0x00 为该指令立即数编码）、11,449,742..12,325,359（100 B = 50 对 ASCII `2,9`→`3,2`，`clean-e029`→`clean-e032` 路径字符串）、12,790,417..12,790,436（20 B GNU build-id）；无其他差异。
- 证据：`logs/E-032/pram_write_init_disasm_e029_vs_e032.txt`、`logs/E-032/image_cmp_e029.txt`（122 行）、`logs/E-032/ecc-loop-after.txt`、`research/evidence/2026-12-21/e032_single_variable_disasm.txt`（sha `4c2a850f341d697400ac8cd5bee3a659a2acc2f16680ab93156845bd08ce874a`）。
- 反证/局限：opcode 及 Image 差已核对；paths/build-id 不具运行时语义；`msleep(1)` 是否在真实硬件足够、是否影响 ECC/pramboot/LIC 升级或触摸启动仍未验证（runtime NOT_TESTED）；既有 stock `fts_fwupg_enter_into_boot`/struct 偏移残差仍开放。

## C-088 [INCONCLUSIVE/PARTIAL（静态源码/配置/符号核对）] E-033：设备 built-in 缺失 190 符号中 SPIDEV 源在基线但配置关闭，其余多为厂商私有驱动或版本/内联差异
- 主张：以 `logs/E-032/vmlinux.nm`（sha `a4976ac2…`）对比设备 kallsyms（sha `e5a5bd99…`）与 stock 12117 nm（sha `468eec66…`），E-032 候选缺 190 个设备 built-in 文本符号 = clone-suffix-only 19 + base-absent 171；分组为 F2FS 6、HEADSET 4、I2C 4、IR 9、MIR3DA 56、NSA 4、SPIDEV 12、STK 65、UNCLASSIFIED 9、VMA 2。SPIDEV：11 个 base 名均在基线 `drivers/spi/spidev.c`（如 `spidev_open:583`、`spidev_probe:705`、`spidev_init:805`），`drivers/spi/Makefile:10` 为 `obj-$(CONFIG_SPI_SPIDEV) += spidev.o`，而 `qin2pro_stock_defconfig:1750`、`qin2pro_fts_v22_defconfig:1755`、`logs/E-032/resolved.config:1762` 均 `# CONFIG_SPI_SPIDEV is not set`；stock/设备二进制含 13/14 个 `spidev_*` 符号且无 `spidev.ko`，机制 UNKNOWN。其余：IR（9）、MIR3DA（56）、STK（65）、NSA（4）及部分 I2C/充电器 helper 在基线相关源 0 命中，stock 地址邻接推断为厂商私有驱动；HEADSET 部分为日志字符串假阳性或内联；F2FS 为版本/DIO 补丁差异（`__submit_merged_write_cond.part.41` 等）；ION/CAM 源存在但候选无同名符号，推断内联。
- 证据：`research/NOTES-033.md`（10,078 B sha `124ec79c…`）、`scripts/missing_source_reconcile.py`（10,039 B sha `b7c8cd44…`）、`research/evidence/2026-12-21/e033_missing_source_reconcile.txt`（13,054 B sha `837e5d42…`）、E-032 日志/配置与设备 kallsyms/stock nm。
- 反证/局限：仅静态源码/配置/符号与名称启发式分组，未做源码级等价证明或反汇编确认内联；SPIDEV 配置与 stock 二进制矛盾机制未解；未构建/未运行/未操作设备，runtime NOT_TESTED。

## C-089 [CONFIRMED（构建/静态）] E-034：仅启用 CONFIG_SPI_SPIDEV=y 的 clean 构建成功，SPIDEV 缺失组消失、设备 built-in missing 190→180
- 主张：补丁 `kernel/patches/0011-arm64-config-enable-spi-spidev.patch`（396 B，0 CRLF，sha `1d221f0f51071180143c7652fe411078c500a7ec3feb2d2d035a341f060fbfd5`）仅将 `qin2pro_aw87339_defconfig` 的 `# CONFIG_SPI_SPIDEV is not set` 替换为 `CONFIG_SPI_SPIDEV=y`（defconfig 行 1755）；clean-e034（Hadenix `02656cbf` + 0001..0011）、`qin2pro_fts_v22_defconfig`、GCC 4.9，`BUILD_RC=0 WARNINGS=0 ERRORS=0`，defconfig warning 0，release 4.4.147。resolved.config 109,160 B sha `9ac7f0b2…` 与 E-032 仅第 1762 行单键变化。产物：Image 17,269,344 B sha `9d6e0cc8…`；Image.gz 6,986,179 B sha `f444eb00…`；vmlinux 192,738,288 B sha `a9b3eac8…`；vmlinux.nm 4,047,509 B sha `39afd67e…`；leds 266,352 B sha `1e492c13…`；vibrator 234,280 B sha `dd1edaa3…`。SPIDEV 文本符号 15；symbols_added vs E-032 27、removed 0；重跑 E-033 脚本 candidate text 39,744、missing 180（clone 21 + base-absent 159），SPIDEV base-absent 组消失。Image 17,269,088→17,269,344（+256 B），`cmp -l` 9,611,981 个字节位置不同/18,002 段，归因于新增驱动后的布局/地址重定位，不解读为单指令差。
- 证据：`research/NOTES-034.md`（10,346 B sha `74cec5b7…`）、`research/evidence/2026-12-21/e034_build_summary.txt`、`e034_config_spidev.txt`、`e034_symbol_diff.txt`、`e034_missing_reconcile.txt`、`logs/E-034/`（19 文件 + SHA256SUMS，sha `40d60e65…`）、补丁 0011。
- 反证/局限：构建/静态 PASS，未加载模块/未运行；spidev 运行时 probe/传输、设备树是否有 spidev 节点、bootloader 接受性均未测；stock 的 CONFIG_SPI_SPIDEV=n 与含 spidev 符号矛盾仍未解释；runtime NOT_TESTED，未重封 boot、未操作设备。

## C-090 [CONFIRMED（静态 DT/配置/源码）] E-035：设备/基线 DTS 无 spidev 绑定节点，E-034 启用 SPIDEV 不会 probe `spi-ir`（`Silead,silead_fp`）
- 主张：`research/evidence/2026-12-19/dev_runtime.dts` 中 SPI 控制器 `spi@70a00000`、`spi@70b00000` 为 `sprd,spi-r4p0`；`spi@70b00000` 唯一子节点是 `spi-ir`（reg `<0x00>`，compatible `Silead,silead_fp`）；`spi@70c00000`/`spi@71400000` disabled；`spi@41800000` 子节点为 `sprd,sc2721` PMIC。基线 `drivers/spi/spidev.c:695` 的 `spidev_dt_ids[]` 只有 `rohm,dh2228fv` 与 `lineartechnology,ltc2488`（`:705` probe、`:716` of_match_device、`:824` register driver、`:831` module_init），runtime DT 中没有匹配节点、含 spidev 的 compatible 为 0；基线 `arch/arm64/boot/dts` 也无相关 DTS。故 E-034 `CONFIG_SPI_SPIDEV=y` 只是编入并注册 spidev 驱动/class，不会绑定 `spi-ir`，不会为它创建 `/dev/spidev`，不修复 IR/SPI 客户端功能。
- 证据：`research/NOTES-035.md`（6,601 B sha `cd98d77844652fbc9b5d78711328403d5223217ea15ddbccacadc507b777f565`）、`scripts/spi_spidev_static.py`（sha `fc55b6f7e4cefe6c5b59350086ded340e9f69c8c347cc38a636df25cca9a633c`）、`research/evidence/2026-12-21/e035_spidev_dts_static.txt`（5,122 B sha `e1a8cc7b6b68fb83f3ba25a2de76af645c385d4126b83a37c82e3029154fd54e`，104 行）；输入 `dev_runtime.dts`/`spidev.c` 哈希见 NOTES-035。
- 反证/局限：仅静态 DT/源码/配置核对，无新构建、无实机操作；未加载/运行、未实测 spidev probe/传输/IR 功能，未重封 boot，runtime NOT_TESTED。

## C-091 [CONFIRMED（静态源码/符号）；矛盾机制 UNKNOWN] 基线无 `Silead,silead_fp` SPI 驱动源码；stock/设备 spidev 13 唯一名、E-034 14 唯一名多 `spidev_exit`
- 主张：基线 C/H 对 exact compatible `Silead,silead_fp`/`sil,silead_fp` 命中 0，只有 `drivers/power/zte_misc.c:220 bool is_silead_fp(void)` 指纹 chip-ID helper，无 SPI IR 驱动源码；设备 `spi-ir` 驱动属独立于 SPIDEV 的厂商缺失。文本符号核对（T/t/W/w）：stock 12117 14 行/13 唯一名，设备 built-in 同样 14 行/13 唯一名且规范化集合相等；E-034 候选 15 行/14 唯一名，多 `spidev_exit` @`ffffff8008d0ce24`，part 后缀 `.part.4/.part.5` 对 stock `.part.7/.part.8`，相对 stock 规范化名仅多 `spidev_exit`、缺 0。
- 证据：`research/NOTES-035.md`、`research/evidence/2026-12-21/e035_spidev_dts_static.txt`（[4][5][6] 节）、`logs/E-034/vmlinux.nm`（sha `39afd67e…`）、stock nm（sha `468eec66…`）、设备 kallsyms（sha `e5a5bd99…`）；config：设备/stock defconfig 1750 行 `# CONFIG_SPI_SPIDEV is not set`，E-034 resolved 1762 行 `CONFIG_SPI_SPIDEV=y`。
- 反证/局限：stock/设备二进制含 spidev 符号但 stock defconfig SPIDEV=n 的矛盾机制仍 UNKNOWN；E-034 与 stock 非完全等价符号集（多 `spidev_exit`/part 编号差异）未做指令级对照；未运行/未测硬件，runtime NOT_TESTED。

## C-092 [CONFIRMED（构建/静态反汇编）] E-036：stock spidev 含 Silead IR 厂商扩展；补丁 0012 按 stock 反汇编重建并 clean 构建通过
- 主张：stock 12117 vmlinux ELF（`qin2pro-local/work/e027/stock_12117_vmlinux.elf`，sha `57468574…`）的 `spidev_dt_ids` @ `ffffff8008a22b00` 有第三项 `Silead,silead_fp`（@ `8a22d40`），`spidev_probe` 入口调用 `get_ir_dts_info`（`8bb72a8` `en_gpio`、`8bb7300` `ir_power`，2,800,000 uV）、设备名固定 `silead_fp_dev`、创建 `test`/`ir` sysfs 属性（0640）、`ir_wakelock`；stock 还包含 `ir_suspend`/`ir_resume` pm_ops、`test_ir`（spi max_speed_hz=30400、8-bit 8-byte SPI transfer）、`ir_thread_func`（msleep 500）/ `ir_store` / `ir_show`（kthread/ir_red_test、测试计数）等函数；`spidev_init` 使用 register_chrdev(153,"sileadfp",...) 与 class_create(...,"spidev")，且无 `spidev_exit`。补丁 `kernel/patches/0012-spi-spidev-add-silead-ir-extension.patch`（6,412 B LF-only/0 CRLF sha `1f42734a61e7283c93f5167b9d49ac96f1c43b1d04b581568f5a3a010f219f91`）在基线 `drivers/spi/spidev.c` 重建上述扩展；clean-e036（Hadenix `02656cbf` + 0001..0012）、`qin2pro_fts_v22_defconfig`、GCC 4.9，`BUILD_RC=0 WARNINGS=0 ERRORS=0`，release 4.4.147，resolved config 109,160 B sha `9ac7f0b2…` 同 E-034。9 个 IR 文本符号全部出现（`get_ir_dts_info` 全局 T，其余 t）；spidev 文本符号 14 行/13 唯一名/12 规范化名，与 stock 规范化集合相等（`spidev_exit` 已移除，part 后缀为 `.part.6/.part.7` 对 stock `.part.7/.part.8`）；相对 E-034 symbols added 23 / removed 5；重跑缺失符号对账：candidate text unique 39,752、设备 built-in missing 180→171（clone 21 + base-absent 150），IR 与 SPIDEV 组均消失。产物：Image 17,269,472 B sha `17e6bf01…`、Image.gz 6,986,989 B sha `e962729e…`、vmlinux 192,743,648 B sha `a4a9ab2c…`、leds 266,344 B sha `1b8cbf13…`、vibrator 234,272 B sha `c8368e11…`。
- 证据：`research/NOTES-036.md`（9,393 B sha `3e766c13…`）、`scripts/ir_extension_static.py`（4,746 B sha `87261311…`）、`research/evidence/2026-12-21/e036_build_summary.txt`（2,939 B sha `95a73d1c…`）、`e036_symbol_diff.txt`（2,110 B sha `2f49f408…`）、`e036_ir_extension_static.txt`（6,819 B sha `10c65f55…`）、`e036_missing_reconcile.txt`（9,912 B sha `a0973fc3…`）、`logs/E-036/`（build.log、resolved.config、vmlinux.nm、ir-symbols.txt、stock_ir_disassembly.txt 等 + SHA256SUMS 1,931 B sha `af0806bc…`，全过）、evidence SHA256SUMS 40 项全过（3,651 B sha `b94b1de8…`）。
- 反证/局限：仅构建/静态/反汇编，未加载/运行/启动、未测 IR GPIO/regulator/SPI 传输、sysfs test/ir、spidev 绑定、suspend/resume 或 LIC 升级；test_ir 在 kmalloc 失败时 stock 继续写 NULL（危险）而候选安全早退 -ENOMEM（已知偏差）；part 后缀不同；stock config SPIDEV=n 与二进制含 spidev/IR 的矛盾仍 UNKNOWN；runtime NOT_TESTED，未重封 boot、未操作设备（C-093/H-047）。

## C-093 [CONFIRMED（静态偏差/边界）] E-036 候选与 stock 的已知差异、无指令等价声明与日志边界
- 主张：补丁 0012 是 `drivers/spi/spidev.c` 的单文件厂商扩展重建，不是上游 spidev 行为；候选的 `test_ir` 在 `kmalloc(8000,GFP_KERNEL)` 失败时直接 `return -ENOMEM`，stock 仅 printk 后继续（可能 NULL 写），此为有意安全偏差；候选移除 `spidev_exit` 与 `module_exit` 以对齐 stock 符号（避免 `-Werror=unused-function`）；`spidev_get_ioc_message`/`spidev_ioctl` 的 `.part.N` 后缀不同（候选 .part.6/.part.7 vs stock .part.7/.part.8），未做逐指令等价声明。E-036 仅构建/静态 PASS，resolved config 与 E-034 相同（SPIDEV=y 由 0011 提供），未产生新 defconfig 变化；未加载模块/未运行/未测硬件、未重封 boot、未连接/写/刷写/重启设备，runtime NOT_TESTED。
- 证据：`research/NOTES-036.md`、`research/evidence/2026-12-21/e036_* `、`logs/E-036/`（含 `stock_ir_disassembly.txt`、`ir-symbols.txt`、`symbols_added_vs_e034.txt`、`symbols_removed_vs_e034.txt`、`build.log`、`vmlinux.nm`）。
- 反证/局限：运行时行为、GPIO/regulator 供电、SPI 客户端 probe、板级 DT（`Silead,silead_fp`）实际匹配均未验证；stock 二进制扩展的完整语义（例如 `ir_wakelock` 生命周期）只按反汇编近似重建；stock config 矛盾未解。

## C-094 [INCONCLUSIVE/PARTIAL（静态来源核对）] E-037：公开 GPL-2.0 厂商树可覆盖 MIR3DA/NSA 与 STK 大部分缺失符号，但无单一源与 stock 完全重合
- 主张：E-036 后剩余 base-absent 传感器组中，15 个公开 GPL-2.0 候选源（SPRD SC9832E @0575b83b、W250 @1b799281、Nubia NX659J @6384c171、Samsung universal7885 @ae3bd5ae、Volla mt6763 @e1490490 等）并集覆盖 MIR3DA 50/56、NSA 4/4、helper 7/8、STK3X3X 18/18、STK 45/47；缺 `mir3da_clear_step_data`、`mir3da_get_step_data`、`mir3da_pm_resume`、`mir3da_pm_suspend`、`mir3da_step_clean_show`、`mir3da_step_work_func`、`register_step_count_input`、`stk_als_delay_show`、`stk_als_delay_store`。无单一公共源与 stock 符号集完全重合，非指令/行为等价。
- 支持证据：`research/NOTES-037.md`、`scripts/sensor_source_provenance.py`（8,892 B sha `286b4a78…`）、`research/evidence/2026-12-21/e037_sensor_source_provenance.txt`（17,844 B sha `f3c3e125…`）；候选源位于私有 `qin2pro-local/work/e037/cand/`（保留 GPL-2.0 头，不入库）。
- 反证/替代解释/下一验证：覆盖统计为符号名正则启发式，脚本解析 e036_missing_reconcile 得 143 个唯一基名，与 E-036 150 base-absent 的口径差异来自 ABSENT 行解析/去重/分组，不替换 E-036 数字；E-038 已实际移植 SPRD MIR3DA 并完成隔离构建，见 C-096/C-097；E-039 STK 与 runtime 仍未测。
- 影响范围：MIR3DA/NSA/STK 厂商传感器源与 P2 符号缺口、E-038/E-039 移植计划。

## C-095 [OBSERVED（静态）] stock 12117 ELF 含 MIR3DA/STK 厂商路径与日志字符串，基线树缺相关源码且配置未启用
- 主张：stock ELF（私有 `qin2pro-local/work/e027/stock_12117_vmlinux.elf`，19,019,574 B sha `57468574644541896b15fcc73a68d62dd04a4ff62a4ac2160eb44cc393a6b2e3`）嵌入路径 `/build/proj/qin2/kernel4.4/drivers/input/misc/mir3da/mir3da_cust.c`，含 MIR3DA 与 STK 的日志/DT 字符串（如 `stk,transmittance`、`stk,irq-gpio`、`stk,stk3x3x`、`stk3x3x_proc_plat_data`）；基线树无 `drivers/input/misc/mir3da`、`stk3x3x.c/stk3x1x.c`，设备 config 中 `# CONFIG_ZTE_SENSOR_COMMON is not set`、`# CONFIG_STK3310 is not set`。
- 支持证据：`research/evidence/2026-12-21/e037_sensor_source_provenance.txt`（ELF 字符串匹配、baseline 目录与 config keys）；`research/NOTES-037.md`。
- 反证/局限/下一验证：字符串/路径匹配为静态线索，不能证明源码与 stock 二进制等价；需 E-038/E-039 移植与反汇编对照。
- 影响范围：基线缺口来源、MIR3DA/STK 移植范围。

## C-096 [CONFIRMED（构建/静态）] E-038：SPRD MIR3DA 加速度计驱动在 clean 基线+GCC 4.9 构建通过，补回 41/56 mir3da_*、NSA 4/4 并将 built-in 缺失 171→119
- 主张：以 E-037 定位的 SPRD SC9832E mir3da_core.c/mir3da_cust.c 为源新增补丁 kernel/patches/0013-input-misc-add-sprd-mir3da-accelerometer.patch（113,458 B LF-only/0 CRLF sha 1e4c85228104249b99fa45ac5e7519e1150895c2219e823389461326b5b2bafe），在 Hadenix 02656cbf + 0001..0012 的 clean-e038 上全部 APPLIED；qin2pro_fts_v22_defconfig 启用 CONFIG_INPUT_MIR3DA_I2C=y，GCC 4.9 构建 BUILD_RC=0 WARNINGS=0 ERRORS=0，release 4.4.147。resolved config 109,186 B sha b3fcdd9e0cb7e1a6e3e70f91090d5ee08500b268c0a5404fe0cc6fd05ae30395，相对 E-036 仅多第 1618 行 CONFIG_INPUT_MIR3DA_I2C=y。mir3da_* 文本符号 50 个名字、覆盖 stock/设备 56 个中的 41/56；NSA_* 4/4（NSA_NTO_auto_calibrate、NSA_NTO_calibrate、NSA_get_reg_data、NSA_interrupt_ops）；设备 built-in missing 171→119（clone-only 21 不变；base-absent 150→98：F2FS 6、HEADSET 4、I2C 1、MIR3DA 15、STK 65、UNCLASSIFIED 5、VMA 2）；候选 text unique 39,814。产物：Image 17,286,880 B sha a8d2b533dd0082d9476927702ecdf347c4f32589d407221c7fd32b44eadd950b、Image.gz 6,995,860 B sha e5b98c984d756158bfbc6f4cf56f192ff09605ebf7dd4c17757aee4f1d544a5b、vmlinux 192,874,248 B sha 6045bde3de469c45ac97424406b3e3b7a2c82e8ab1b66427c06d1e255fd58e14、vmlinux.nm 4,052,216 B sha 8bc4a31174ffc997da6acaea36144a6c4d60e2926f1b007828ca1a951e6be8b5、leds 266,352 B sha 9a8eb7fc…、vibrator 234,280 B sha 5501efd2…；modules vermagic 4.4.147 SMP preempt mod_unload modversions aarch64。
- 证据：research/NOTES-038.md（11,216 B sha 8cbbe5500b2080bf2ef30c3be2aac2a32977ca35f2bf32f9e8d4a2e5a4a69e3b）、research/evidence/2026-12-21/e038_build_summary.txt（2,321 B sha 5afbe44c…）、e038_config_vs_e036.diff（459 B sha 104868c0…）、e038_symbol_coverage.txt（8,795 B sha c68a902d…）、e038_missing_reconcile.txt（7,768 B sha 6232f3e8…）、e038_mir3da_port_static.txt（4,026 B sha a0af6f58…）、scripts/mir3da_port_static.py（4,528 B sha 9cb13365…）、logs/E-038/（20 文件 + SHA256SUMS 1,675 B sha 7dd07090… 全过）、evidence SHA256SUMS 46 项（4,209 B sha ac541822… 全过）。
- 反证/局限：仅构建/静态/源码，未加载模块、未运行/启动、未在设备上 probe/IRQ/xyz 数据/方向校准/suspend-resume/计步；未重封 boot、未写/刷/重启设备，runtime NOT_TESTED（C-097/H-049）。

## C-098 [CONFIRMED（构建/静态）] E-039：STK3x3x ALS/PS 驱动移植在 clean 基线+GCC 4.9 构建通过，STK/STK3X3X 文本符号基名覆盖 47/47 与 18/18，built-in 缺失 119→60
- 主张：新增补丁 kernel/patches/0014-input-misc-add-stk3x3x-als-ps-driver.patch（5500 行/163,467 B/LF-only 0 CRLF/sha 2a6afc4e6e255100dcf7c767e1c0105d144da92f9980347abf786d17291b7c20，9 files +5440）在 clean-e039（Hadenix 02656cbf + 0001..0014）全部 APPLIED；qin2pro_fts_v22_defconfig 启用 CONFIG_INPUT_STK3X3X=y，GCC 4.9 BUILD_RC=0 WARNINGS=0 ERRORS=0，release 4.4.147。resolved.config 109,209 B sha 2289553f8fce06d43991354cfc52f92edcaa834bcf7ca402d3347d347447e0ff，相对 E-038 仅多第 1620 行 CONFIG_INPUT_STK3X3X=y。候选 STK 家族文本符号 111（stk_ 81 + stk3x3x_ 30）；stock/设备 STK 家族基名 65（stk_ 47 + stk3x3x_ 18）归一化覆盖 47/47 与 18/18；raw 精确名 6 个仅因 clone 后缀不同（stk_ps_val.isra.18→plain、stk3x3x_enable_als→.part.23、enable_ps.isra.22→.isra.30、i2c_read_data.isra.14→.isra.13、set_ps_thd_h.isra.12→.isra.11、set_ps_thd_l.isra.13→.isra.12）；整机 built-in 缺失 119→60（clone-only 21→26、base-absent 98→34），候选 text unique 39,930。
- 证据：research/NOTES-039.md（含 E-040 历史更正后 13,277 B sha 907067f9…；E-039 原版 12,526 B sha a7188e81dfd870734c85310db7c8aaa989b59ca6fddef8bf2e0360b8e30fc1f0）、research/evidence/2026-12-21/e039_build_summary.txt（4,310 B sha 96f8d373…）、e039_symbol_check.txt（7,524 B sha 01336e6e…）、e039_missing_reconcile.txt（6,587 B sha d70f4984…）、scripts/stk_symbol_check.py（7,580 B sha 38060028…，py_compile 通过）、logs/E-039/（20 文件+SHA256SUMS 1,669 B sha 0f4bc150… 全过）、evidence SHA256SUMS 49 项（4,479 B sha cfc5694c… 全过）。
- 反证/局限：仅构建/静态/源码/ELF 反汇编对照，未加载驱动、未运行/启动、未在设备上 probe/测 ALS/PS/IRQ/睡眠唤醒；未重封 boot、未写/刷/重启设备，runtime NOT_TESTED（C-099/H-050）。

## C-099 [CONFIRMED（静态） / runtime NOT_TESTED] E-039 的 STK 驱动是 Nubia+ASUS+stock 反汇编重建，存在已知行为差异且设备 DT 无 STK 节点
- 主张：主驱动源自公开 Nubia NX659J_Q_kernel @6384c171bcca6dc0f01324a50ef8b77748f71cad 的 stk3x3x.c（含 sensor_common 移植），poll_delay 逻辑参考 LineageOS android_kernel_asus_sdm660 @e26f265140972b3fc24b583790d7910d907eb580，misc fops/open/release/ioctl 与 delay show/store 按 stock 12117 ELF 反汇编重建；基名覆盖不等于指令/行为等价，且未实现 stock delay_store 对 stk_data+636/+640/+632 三个 int 的清零（Nubia struct 字段映射未确定）。（E-040 历史更正：E-039 候选实际为 60 ms 下限且未清 FIR 三字段；E-040 补丁 0015 改为 110 ms 并清零 fir.sum/number/idx，映射见 C-101。）
- 证据：research/NOTES-039.md（已知差异/局限节）、logs/E-039/vmlinux.nm、scripts/stk_symbol_check.py 输出 [3]/[4]；dev_runtime.dts 无 stk,stk3x3x/stk3337/stk3x3x/als_ps（i2c@70900000 只有 tcs3430@39 disabled，compatible ams,tcs3430）；device_modules.txt 仅 tcs3430 Live、无 stk/als_ps；device_input_devices.txt 无 als_ps/STK。
- 反证/局限：硬件属性/阈值/struct 字段未按 Qin2Pro 实机验证；驱动虽编译成功但设备树无匹配节点，真实 probe 绑定路径 UNKNOWN；STK3X3X 18/18 与 STK 47/47 仅为文本符号基名覆盖，不能证明传感器可用；runtime NOT_TESTED。
- 影响范围：STK 传感器驱动、后续 DTS/probe 假设与 E-040 行为差异分析。

## C-100 [CONFIRMED（构建/静态） / runtime NOT_TESTED] E-040 仅加补丁 0015 即可在 clean 基线可复现构建，配置与符号 name/type 不变
- 主张：在 Hadenix 02656cbf2b9dfde4bbfc8fe584a02e25943d2144 + 补丁 0001..0014 基础上仅追加 0015（STK MIN_ALS_POLL_DELAY_NS 110000000、delay_store 清零 fir.sum/number/idx），clean-e040 用 GCC 4.9 可 0 warning/0 error 构建 release 4.4.147；resolved config 与 E-039 逐字节一致；符号 name/type 集合无增删。
- 证据：kernel/patches/0015-align-stk-delay-and-fir-reset.patch（717 B LF-only 0 CRLF sha 71c193404993e1136ee3ebe464357def9f29feca9fd6b7d7d661ef13c361a2ff）；research/NOTES-040.md；research/evidence/2026-12-21/e040_build_summary.txt（4,667 B sha 1b59c2a4…）、e040_symbol_config_check.txt（1,479 B sha bed89c72…）；logs/E-040/（e040_build.sh 4,975 B sha c1778161…、build.log 120,254 B sha 97f03b43…、resolved.config 109,209 B sha 2289553f… 与 config_vs_e039.diff 0 B、vmlinux.nm 96,060 行 sha 898348fa…、symbols_added/removed 空）。
- 反证/局限：仅构建/静态，未加载/运行/启动，未在设备上测 STK probe/ALS/PS/IRQ/suspend-resume；未重封 boot、未写/刷/重启设备，runtime NOT_TESTED（C-100/H-051）。
- 影响范围：E-040 产物、STK 驱动补丁系列、后续 E-041 剩余 34 个 base-absent 符号分析。

## C-101 [CONFIRMED（静态反汇编） / runtime NOT_TESTED] E-040 STK delay_store 的 110ms 阈值与 FIR 三字段清零已在指令级对齐，但日志与结构偏移仍不同
- 主张：E-039 候选 stk_als_delay_store @ ffffff800863c2cc size 0xec/236 B，阈值 0x39386ff/0x3938700（60,000,000 ns）且无 FIR 零写；E-040 同址 size 0xf8/248 B，阈值 0x68e777f/0x68e7780（110,000,000 ns），并出现三条 `str wzr,[x19,#792/#796/#800]`；stock @ ffffff8008624574 size 0x100/256 B，阈值同 110,000,000 ns，写 `[x19,#636/#640/#632]`（+632=fir.sum、+636=fir.number、+640=fir.idx，由 stk3x3x_get_als_reading stock @0xffffff80086282bc..8330 佐证）；候选偏移 = stock +160（als_poll_delay +408 vs +384，io_lock +0x68 vs +0x58）；delay_show E-040 @ ffffff800863bf88..bfe4 与 stock @ ffffff8008624674..46d0 各 23 条指令，锁/读/scnprintf/unlock 序列相同（仅偏移/重定位差）。
- 证据：logs/E-040/{stock,e039,e040}_stk_als_delay_store.dis、stock/e040_stk_als_delay_show.dis、stock_stk3x3x_get_als_reading.dis；scripts/stk_delay_check.py（2,646 B sha b0d3ca83…）输出 STATIC_CHECK_PASS；research/evidence/2026-12-21/e040_static_check.txt（1,939 B sha 4585eb8b…）。
- 残余/反证/局限：stock delay_store 有 2 次 printk（kstrtoull 失败路径 + clamp 告警），E-040 仅 1 次 dev_err 且 clamp 路径无 printk；函数大小 256 vs 248 B；clamp 条件语义一致。仅静态，未运行/测 ALS/PS/IRQ/suspend-resume，runtime NOT_TESTED。
- 影响范围：STK 驱动行为对齐、后续可能日志对齐/其余 base-absent 符号分析。

## C-102 [CONFIRMED（构建/静态） / runtime NOT_TESTED] E-041：MIR3DA step/enable 缺失函数移植补丁 0016 在 clean 基线+GCC 4.9 构建通过，设备 built-in 缺失 60→48
- 主张：kernel/patches/0016-mir3da-add-step-and-enable-functions.patch（234 行/7,992 B/LF-only 0 CRLF/sha b9fea2ad…）在 clean-e041（Hadenix 02656cbf + 0001..0016）全部 APPLIED；qin2pro_fts_v22_defconfig、GCC 4.9 BUILD_RC=0 WARNINGS=0 ERRORS=0，release 4.4.147；resolved.config 109,209 B sha 2289553f… 与 E-040 逐字节相同（config diff 0 B）。新增 12 个 mir3da 函数符号（symbols_added=32/removed=17，多为 clone/BSS 后缀迁移）；设备 built-in text unique 36,869，candidate text unique 39,942，missing 60→48 = clone-suffix-only 26 + base-absent 22（F2FS 6/HEADSET 4/I2C 1/MIR3DA 3/STK 1/UNCLASSIFIED 5/VMA 2）；MIR3DA 仅剩 mir3da_pm_resume/pm_suspend/step_work_func，helper register_step_count_input 仍缺。
- 证据：research/NOTES-041.md（7,169 B sha f8b9d99b…）、research/evidence/2026-12-21/e041_build_summary.txt（2,112 B sha 508806d9…）、e041_missing_reconcile.txt（6,320 B sha d47e57b7…）、logs/E-041/（18 文件+SHA256SUMS 1,501 B sha 99d9c270…，全过）、evidence SHA256SUMS 55 项 5,023 B sha e52f646e…；大产物留 VM out/E-041 与 out/e041-mir3da。
- 反证/局限：仅构建/静态/反汇编，未加载/运行/启动、未测 probe/IRQ/xyz/计步/suspend-resume/sysfs、未重封 boot、未写/刷/重启设备，runtime NOT_TESTED。
- 影响范围：MIR3DA 驱动补齐、E-042 剩余函数与 helper 分析。

## C-103 [CONFIRMED（静态反汇编） / runtime NOT_TESTED] E-041 新增 12 个 MIR3DA 函数中 9 个助记符序列与 stock 相同，3 个存在已知差异
- 主张：scripts/mir3da_step_compare.py（2,354 B sha 002b9c83…）对照候选 vs stock：get_step_enable 26、set_step_enable 86、get_sm_enable 26、set_sm_enable 75、get_tilt_enable 26、set_tilt_enable 52、step_show 26、step_clean_show 11、step_clean_store 12 指令数与助记符序列完全一致；mir3da_irq_init 134 vs 131 ins（17 次 mask_write 调用同序，差异来自 debug 日志/封装）；get_step_data 34 vs 45 ins（stock 失败路径多 debug 日志，成功读 0x0d/0x0e 2 字节、steps=((b0<<8)|b1)>>1、返回 0/-1）；clear_step_data 46 vs 34 ins（候选 SPRD mask_write 多一次 read-modify-write 读，stock 单读后直接写 0x2e|0x80，净效果一致但不指令等价）。
- 证据：research/evidence/2026-12-21/e041_static_compare.txt（3,409 B sha 81719dd0…）、logs/E-041/e041_newfuncs.dis、e041_stockfuncs.dis。
- 反证/局限：9 个助记符一致不等于逐字节/行为等价；W250/stock 混源；DT 无 mir3da 节点（E-038），runtime NOT_TESTED。

## C-104 [CONFIRMED（运行时，Android/Magisk）] 重启后 USB gadget serialnumber 回到空；Magisk service.d 脚本在开机后重写并重新枚举，Pi adb 恢复显示非空序列号
- 主张：`/data/adb/service.d/92-qin-usb-serial.sh`（仓库副本 `scripts/qin_usb_serial_service.sh`）在重启后执行，日志 `serialnumber written (len 19)`、`done UDC=musb-hdrc.0.auto`；`sys.boot_completed=1`；Pi `adb devices -l` 显示 `Qin2ProSM… device usb:1-1.2`；`SERIAL_LEN=20`、`UDC=musb-hdrc.0.auto`。
- 证据：research/NOTES-021.md §4；设备端 `/data/local/tmp/qin_usb_serial_persist.log`（不入库）；脚本内容见仓库 `scripts/qin_usb_serial_service.sh`。
- 反证/局限：仅验证 Android 启动与 Pi USB adb 的序列号非空；Windows 端重启后换插复测 NOT_TESTED；不修改 /vendor、/boot、/recovery；TWRP 不运行 Magisk，其无 ADB 问题仍由 E-019 候选处理。

## C-105 [CONFIRMED（运行时，Windows）] 重启后换插 Windows，Qin ADB 在线
- 主张：Magisk service.d 持久化脚本执行后，Windows `C:/platform-tools/adb.exe devices -l` 列出 Qin 为 `device`（model `Phh_Treble_vanilla`，device `phhgsi_arm64_ab`），`sys.boot_completed=1`，`SERIAL_LEN=20`。
- 证据：research/NOTES-021.md §4 2026-12-22 Windows 复测；`adb devices -l` 与设备 shell 只读查询。
- 局限：Windows 端后续若停用/删除该脚本会回到空序列号；不改 /vendor、/boot、/recovery。

## C-106 [CONFIRMED（运行时，Windows + TWRP）] E-042：仅改 ramdisk 的 init.recovery.usb.rc 使 TWRP 在 mtp,adb 下自动拉起 adbd，USB ADB 持久可用
- 主张：在 E-021 signed recovery 基础上仅增加匹配 `sys.usb.config=mtp,adb` 的 trigger（`/init.recovery.usb.rc:42-43` start adbd、`:51-55` 绑定 ffs.adb 并写 UDC），内核/dtbo/vbmeta/boot 均未变；刷入 E-042 signed（sha256 `be7c24f361370637434b79f44a4356486e5d71d6a1e0d3dc448ffc809e5e842e`）后，Android→TWRP 两次循环均在约 15–16 s 自动出现 Windows `qin2pro recovery`，无需手工 `setprop`；设备端 `sys.usb.config=mtp,adb`、`sys.usb.state=adb`、UDC=`configured`、adbd 运行，dmesg 显示 `:42`/`:51` trigger 与 `USB_STATE=CONNECTED/CONFIGURED`。`vbmeta` 仍为 `b8e0bf43…`、boot 仍为 `e0a0a46c…`。
- 证据：research/NOTES-042.md；research/evidence/2026-12-22/e042_twrp_usb_persist.txt；qin2pro-local/E-042/logs/{pack.log,verify.log,device_post_flash.txt}；源码 device/twrp/Qin/qin2pro/recovery/root/init.recovery.usb.rc（2672 B sha256 `108338e5…`）。
- 反证/局限：仅验证该 TWRP 3.5.0_9-20210125 + 当前 gadget 序列号 `qin2pro` + Windows 主机；未测 MTP 本身（TWRP legacy MTP 仍报错，与 ADB 无关）、其他主机/其他 TWRP 版本。

## C-107 [CONFIRMED（运行时，Windows fastboot）] 方案 B 自定义 vbmeta 接受后，同私钥重签 recovery 可直接刷写，无需再动 vbmeta
- 主张：设备已写入自定义 vbmeta（sha256 `b8e0bf43a1dc5f10947d152088cd98b6c84e2427442c4256abb826d4d1e429a2`）并接受 E-021 recovery 后，E-042 recovery 仅用同一 `sign.pem` 重签 AVB footer（公钥 sha1 `2597c218aae470a130f61162feaae70afd97f011`，release `avbtool 1.1.0`），直接 `fastboot flash recovery` 成功（Sending OKAY 1.781s / Writing OKAY 1.638s），vbmeta 未重写、设备端哈希未变；随后两次进入 TWRP 且自动 ADB 在线。
- 证据：research/NOTES-042.md；research/evidence/2026-12-22/e042_twrp_usb_persist.txt；qin2pro-local/E-042/logs/verify.log 与 device_post_flash.txt。
- 反证/局限：未测试更换密钥或改动 vbmeta 内容的场景；换密钥时仍需先 vbmeta 后 recovery（用户 m11337 结论保持）。

## C-108 [INCONCLUSIVE（运行时未取得证据）] E-043：E-039 自研内核 recovery 已写入，但进 recovery 后无 ADB/USB 枚举
- 主张：E-043 signed（41,943,040 B sha `f66c27d677e91141abd8f4d804638e0baa65dc384089b216c126a0c0a107f180`）以 E-042 signed 为 template，仅替换 kernel 为 E-039 Image（17,354,848 B sha `5b46a1f80bb899903df2cf4d0ca0fba127c68e1dd707aad873dfa71ca19361c4`），ramdisk sha `aa93ef94…`、recovery_dtbo sha `67523e7b…` 与 E-042 相同；AVB verify RC=0；`fastboot flash recovery` RC=0 后 `fastboot reboot` 可正常进入 Android（约 31s ADB 在线）；`adb reboot recovery` 后 >135s 无 ADB、无 fastboot，Windows 无手机 USB 枚举。
- 证据：research/NOTES-043.md；research/evidence/2026-12-22/e043_selfbuilt_recovery.txt（sha256 `375924ff6d68af3fc2c9ced9cc8d3dc392fbb618cce0cb9313139e36415d9058`）；qin2pro-local/E-043/logs/{pack,verify,flash,boot_recovery}.log。
- 反证/局限：无串口/dmesg/pstore，无法判断内核是否启动；不能把无 ADB 等同于内核未启动。设备当前需用户长按电源键强制重启回 Android；随后应重刷 E-042 signed recovery 恢复可达性。

## C-109 [CONFIRMED（静态构建/打包） / runtime NOT_TESTED] E-044：E-007 stock-config 内核已装入 E-042 recovery 模板并完成 AVB 签名
- 主张：E-044 signed 以 E-042 signed 为 template，仅替换 kernel 为 E-007 Image（17,080,928 B sha256 `0f83a8988a330546366088abfa7d8c9c8b62d10112b38eda955259277d1a7934`），ramdisk sha `aa93ef94…`、recovery_dtbo sha `67523e7b…` 保持；unsigned 41,943,040 B、new_end 31,000,576；AVB verify RC=0；最终 signed 41,943,040 B sha256 `01b96b32a93f9a73b14d72d1236ff84eedd8123442c83f3b3f8ba35991387750`。
- 证据：research/NOTES-044.md；research/evidence/2026-12-22/e044_prep.txt（sha256 `df3e68da…`）；qin2pro-local/E-044/logs/{pack,verify,sign}.log。
- 反证/局限：仅静态构建/签名，未刷写、未启动；设备当前处于 E-043 recovery 不可达状态，等待用户强制重启回 Android 后执行实机验证。

## C-110 [CONFIRMED（静态/离线原型） / runtime NOT_TESTED] stock U-Boot 具备 misc BCB recovery 入口，未发现 bootcount 支持；用户态 bootloop rescue 原型已离线完成
- 主张：Qin 2 Pro stock U-Boot 备份（Pi `/home/pi/spd-tools/qin2pro/device-backup/raw/small/uboot`）字符串含 `bootcmd=cboot normal`、`bootdelay=0`、`get_recovery_message`、`set_recovery_message`、`boot-recovery` 及 `recovery, fastboot, dloader, charge, normal, vlx, caliberation.`，未见 `bootcount`/`altbootcmd`；设备 misc 1 MiB 首 2 KiB 当前全 0；TWRP toybox `dd` 不支持 `conv=notrunc`，32 B 块（`boot-recovery`+19 NUL）可正确编码并回读。离线 Magisk 模块 `device/rescue/qin2pro-rescue/`（zip sha256 `c9285434…`）实现计数、misc 备份、BCB 写入回读验证与 60 s 稳定后清零。
- 证据：research/NOTES-046.md；设备只读 `adb shell` 读取 misc；Pi uboot `strings` 扫描；TWRP `/tmp` BCB 编码测试。
- 反证/局限：未安装模块、未写 misc、未触发 fallback；U-Boot 是否实际按 BCB 启动 recovery 待实机验证；用户态计数只在 Android init/Magisk 到达 `post-fs-data` 后生效，内核早期 panic/挂死或 /data 挂载失败时计数不增加，E-043 类内核启动失败不在覆盖范围；bootloader 级计数需改造 U-Boot。

## C-111 [CONFIRMED（静态哈希/版本字符串）] 两份原厂 PAC 的 U-Boot 同为 2015.07 sharkl3，但构建时间与二进制不统一
- 主张：q2p 国际版 build 12117 的 `u-boot-sign.bin` 为 508,100 B、sha256 `bb88da21…`、版本 `U-Boot 2015.07 (Mar 24 2020 - 11:01:37 +0800)sharkl3`，且与同包 `fdl2-sign.bin` 字节相同；国内 `Qin2Pro_Ver1.1.8_by_Sillage` 的 `u-boot.bin` 为 511,220 B、sha256 `f78b33a9…`、版本 `U-Boot 2015.07 (Nov 06 2020 - 13:55:26 +0800)sharkl3`，其 `fdl2.bin` 为 511,908 B、sha256 `cf60a81f…`、版本 `U-Boot 2015.07 (Jul 08 2019 - 16:06:18 +0800)sharkl3`。两包 SPL 相同（53,652 B sha256 `cf9839ed…`）。设备当前 uboot 备份版本字符串为 Mar 24 2020，匹配国际版构建时间；但设备 `uboot-trim.img`（sha256 `72ea4ecc…`）整段哈希与 PAC 文件不同。
- 证据：research/NOTES-045.md 补充节；本地 q2p-intl `extracted/u-boot-sign.bin`、`fdl2-sign.bin`；Pi `/home/pi/spd-tools/qin2pro/extracted/{u-boot.bin,fdl2.bin,u-boot-spl-16k.bin}`；Pi `device-backup/uboot-trim.img` 与 `raw/small/uboot` 的 Python 字符串/哈希扫描。
- 反证/局限：仅静态字符串与哈希核对，未验证不同 U-Boot 与设备/其他分区兼容性；国际版 PAC 中 UBOOTLoader 与 FDL2 条目字节相同的原因未明，可能是打包/构建复用，需进一步反汇编/构建信息确认。

## C-112 [CONFIRMED（公开先例 + 本地静态） / Qin 实机 NOT_TESTED] 展讯 SPL/U-Boot 两层签名校验与 SC9863A 可绕开先例已核实；Qin U-Boot 为 AArch64 DHTB 结构
- 主张：公开先例表明展讯启动链信任顺序为 BOOTROM→SPL/FDL1→(TOS)→UBOOT/FDL2→KERNEL，SPL/FDL1 处存在可绕过签名校验的公开路径：BootROM 对 hash-fixed patched SPL 只重算 DHTB SHA-256（SPRD3 代际）、CVE-2022-38694 可在运行时经 exec_addr 加载 unsigned FDL1/FDL2 绕过写时校验、stock SPL 校验 U-Boot 时可用 magic64/difftool 保留原 payload 与签名并在运行时打补丁（Patch-Post-Verification）。本地 Qin 国际版 PAC 中 U-Boot 508,100 B sha256 `bb88da21…`、SPL 53,652 B sha256 `cf9839ed…`，均为 AArch64 + DHTB 头（payload 0x200 起、mImgSize 0x7bc10 / 0xcee0、footer/cert 0x254、cert+0x10c 为 payload sha256）；U-Boot payload 起始附近 qword @0x208=0x9f000000，推断 magic64/difftool load_addr=0x9F000000（待运行验证）。
- 证据：research/NOTES-047.md；research/evidence/2026-12-22/e045_uboot_signcheck_research.txt（sha256 `6987ed5a…`）；公开来源 TomKing062/CVE-2022-38694_unlock_bootloader、TomKing062/unisoc_chipram_signcheck_exploit、TheGammaSqueeze/UnisocBypass、ripper121/ulefoneNote22Root、nec093/uis7861-uboot-avb-bypass、mgd34msu/k70-pro-unlock；本地 `qin2pro-local/rescue/q2p-intl/extracted/{u-boot-sign.bin,u-boot-spl-16k-sign.bin,fdl2-sign.bin,s9863a1h10.xml}`。
- 反证/局限：不同代际（T618/T820/UMS9230/SC9863A）BootROM 校验策略不同，SC9863A 具体是否只验 DHTB SHA-256 需 Qin 实机 RAM-only 验证；公开先例的地址、哈希、unlock marker 均属他机，未套用；Qin 未执行任何写入或运行验证。
- 下一步：E-046 离线用 magic64/difftool 生成零补丁/最小补丁输出并做静态校验；仅在用户批准后按 NOTES-047 分阶段做 BROM RAM-only 与单分区写入回读。

## C-113 [CONFIRMED（运行时，Windows fastboot + TWRP ADB）] E-046：仅加 battery-adapt-fun 边界/NULL 保护的自研 4.4.147 内核可启动 TWRP recovery 并自动 ADB
- 主张：在 Hadenix 4.4.147 `02656cbf` 干净树中仅修改 `drivers/power/sprd_battery.c`，对 `sprdbat_bat_fun[fun_num]` 增加数组边界与 NULL 检查（越界/空则 `dev_warn` 并跳过），config 与 E-007 逐字节相同；E-046 Image（17,080,928 B sha256 `f71d7d6e…`）装入 E-042 TWRP recovery 模板并同私钥重签为 `cdb1bb49…`（41,943,040 B，AVB verify RC=0）后，刷入 recovery 成功，TWRP 3.5.0_9-20210125 启动，Windows adb `qin2pro recovery` 在线；uname `4.4.147 #1 SMP PREEMPT Tue Dec 22 14:10:17 UTC 2026 aarch64`；dmesg 出现 `unsupported battery-adapt-fun 1, skip`，无 NULL Oops；boot（`e0a0a46c…`）与 vbmeta（`b8e0bf43…`）未改；`adb reboot recovery` 第二次冷启动同样成功。
- 证据：research/NOTES-048.md；research/evidence/2026-12-22/e046_boot.txt；qin2pro-local/E-046/logs/；qin2pro-local/E-046/artifacts/{Image,System.map,config.txt}；qin2pro-local/E-046/recovery/recovery-qin2pro-e046-signed.img。
- 反证/局限：触摸驱动未注册（dmesg `cannot find compatible node "adaptive-touchscreen"`，runtime DT 节点为 `focaltech,fts`）；电池变体 GPIO 识别（weike/tianmao）未实现、bat_id 被跳过；未测完整充电/电量/温控/休眠；P4 功能恢复仍待进行。
- 下一步：按 stock DT `focaltech,fts` 对齐触摸驱动并恢复触摸；随后补电池变体识别与电源子系统验证；boot 仍保持原厂。

## C-114 [CONFIRMED（运行时，TWRP ADB + 用户目视）] E-047：启用 FTS V2_2 驱动恢复 TWRP 触摸
- 主张：在 Hadenix 4.4.147 `02656cbf` 干净树 + battery guard（补丁 0017）+ FTS V2_2 对齐补丁 0005..0010 上，仅把 defconfig 从 E-046 stock 配置改为 `qin2pro_touch_v22_defconfig`（启用 `CONFIG_ZTE_TOUCHSCREEN=y`、`CONFIG_TS_FIRMWARE="firmware_default"`、`CONFIG_TOUCHSCREEN_FTS_DIRECTORY="focaltech_touch"`、`CONFIG_TOUCHSCREEN_FTS_V2_2=y`，保留 ADAPTIVE=y）后，E-047 Image（17,269,728 B sha256 `410891e6fe3faceebe134a2256dde363424fe220ad89c177d35a071a1dfa4d9d`）装入 E-042 TWRP recovery 模板同私钥重签为 `aa037eef51977e99fba5cb1455b222f1c025a12db272710ec2259765d4292a73`（41,943,040 B，AVB verify RC=0）并刷入 recovery 成功；TWRP 3.5.0_9-20210125 启动、ADB 在线；`fts_ts` probe 成功（IC ID `0x8622`，`/proc/bus/input/devices` 出现 fts_ts event0，`/sys/bus/i2c/devices/3-0038/driver -> fts_ts`）；用户触摸后 IRQ 67 计数 0→210，`getevent` 捕获 392 行（210 条 ABS_MT_POSITION、24 条 BTN_TOUCH，含 DOWN/滑动/UP），用户目视确认 TWRP 触摸有反应；boot（`e0a0a46c…`）与 vbmeta（`b8e0bf43…`）未改。
- 证据：research/NOTES-049.md；research/evidence/2026-12-22/e047_touch.txt（sha256 `991c00213e4a5df9ccacc1fa7409d277a3a1ec2475a2d72b0b7ee9a429ad2071`）；qin2pro-local/E-047/logs/{build.log,pack.log,verify.log,flash.log,event0_capture.txt,dmesg_e047.txt,input_devices_e047.txt,sysfs_touch_e047.txt}；kernel/configs/qin2pro_touch_v22_defconfig；kernel/patches/0017-power-sprd-battery-guard-adapt-fun.patch。
- 反证/局限：仅 recovery/TWRP 环境验证；未验证 Android/HAL 触摸、多点触控、手势、suspend/resume；固件升级文件缺失（`upgrade fw file len:0`）未执行升级，但芯片已有固件可响应；`IRQs are inconsistent` 警告仍在（client->irq=0，ts_data->irq=67），实际 GPIO IRQ 67 正常触发；adaptive-ts 仍编入但未匹配 DT。
- 下一步：在 Android 环境验证触摸/多点/手势/suspend-resume（需用户选择 boot 或后续方案）；随后电池变体 GPIO 识别与电源子系统验证；boot 仍保持原厂。

## C-115 [CONFIRMED（运行时，TWRP ADB）] E-048：补丁 0018 恢复 battery-adapt-fun weike/tianmao 电池识别
- 主张：在 E-047 基线（Hadenix `02656cbf` + battery guard 0017 + FTS V2_2 补丁 0005..0010，config 与 E-047 逐字节相同）上仅新增补丁 0018（`drivers/power/sprd_battery.c`，62 行：`sprdbat_bat_adapt_weike` 按 `battery-id-gpio` GPIO17 区分 tianmao/weike，weike 使用 `rint-weike`/`ocv-tab-vol-weike`）后，E-048 Image（17,269,728 B sha256 `f78b7200d71151e13cafc551e41cf9f83c635a142ad5e1baf71f0a48c56e197f`）装入 E-042 TWRP recovery 模板同私钥重签为 `cd2b0df964c228b3fd8e9e6447e96d1ffa38165af3598546b78ec2792fb0d89d`（41,943,040 B，AVB verify RC=0）并刷入 recovery 成功；TWRP 3.5.0_9-20210125 启动、ADB 在线；dmesg 出现 `[0.933828] this is tianmao battery`、`[0.934201] sprdbat: rint:281`、`ocv_tab_size:21`，不再出现 E-047 的 `unsupported battery-adapt-fun 1, skip`；`power_supply` 电池 capacity=96/status=Charging/health=Good/voltage_now=4230000/current_now=107000/temp=283/charge_full=2130000；`fts_ts` 仍为 event0 且 `3-0038/driver -> fts_ts`；boot（`e0a0a46c…`）与 vbmeta（`b8e0bf43…`）未改。
- 证据：research/NOTES-050.md；research/evidence/2026-12-23/e048_battery.txt（sha256 `44d3bd21178532c7cb3f013ecbb07aee80dd858c3dc1d15eb6d4600b36309795`）；qin2pro-local/E-048/logs/；kernel/patches/0018-power-sprd-battery-weike-adapt.patch（sha256 `be82fa5d1d2f5c2d5e9b0737a6de2ffa22fbda19d7abd821e08dac82901d0584`）。
- 反证/局限：仅 recovery/TWRP 环境与 GPIO=0 tianmao 电池实测；weike 分支（GPIO=1）仅静态存在；未测长时间充电曲线/JEITA 温控/关机充电/suspend-resume/Android HAL；本轮未重复触摸 getevent（FTS 配置与 E-047 相同，仅核对 input 设备与驱动绑定）。
- 下一步：继续 P4 电源/充电稳定性验证；评估 FTS 残留警告与固件加载；Android/HAL 与完整电源测试需用户授权 boot 测试窗口；boot 仍保持原厂。

## C-116 [CONFIRMED（运行时，TWRP ADB）] E-049：启用 AW87339 main+receiver 驱动后两路 PA 均 probe 成功并读出 chip id 0x39
- 主张：在 E-048 基线（Hadenix `02656cbf` + FTS V2_2 补丁 0005..0010 + battery 补丁 0017/0018）上追加 AW87339 补丁 0002（`aw87339_audio.c`/Kconfig）、0003（`aw87339_audio_receiver.c` + `sprd-headset-sc2721.c`/`sprd-asoc-card-utils-hook.c` board hook）、0004（四阶段固件回调链），并仅把 defconfig 改为 `qin2pro_touch_audio_defconfig`（相对 E-048 仅多 `CONFIG_SND_SOC_AW87339=y`）后，E-049 Image（17,303,392 B sha256 `7fcb65c0a7dcec41da61a31045035f4defc0fa91e22b2b9ee1f3b7dda6c02070`）装入 E-042 TWRP recovery 模板同私钥重签为 `35461538f4948e6cc65e95e618a6698f511765975818cee9205843ddcf21db2f`（41,943,040 B，AVB verify RC=0）并刷入 recovery 成功；TWRP 3.5.0_9-20210125 启动、ADB 在线；dmesg 显示 `aw87339_pa` 5-0059 与 `aw87339_pa_receiver` 5-0058 均 `reset gpio provided ok`、`aw87339_read_chipid This Chip is AW87339 chipid=0x39`，`headset_detect_probe success`，board hook 执行 `aw87339_l/r spk off` 与 `aw87339_l receiver off`；`/sys/bus/i2c/devices/5-0058/driver -> aw87339_pa_receiver`、`5-0059/driver -> aw87339_pa`；第二次 `adb reboot recovery` 冷启动重复 probe 成功；boot（`e0a0a46c…`）与 vbmeta（`b8e0bf43…`）未改，FTS `fts_ts` 与 tianmao 电池识别未回归。
- 证据：research/NOTES-051.md；research/evidence/2026-12-23/e049_audio.txt（sha256 `07cee8a66ab32ecee16adaa063bcc15daf96824498fd77fef987cef23d96f727`）；kernel/configs/qin2pro_touch_audio_defconfig（sha256 `adee4a9e670c3e8ccb180971fd1e484664a5ac076f981e23bc6738218eecdc4b`）；qin2pro-local/E-049/{artifacts,recovery,logs}/。
- 反证/局限：仅验证驱动 probe/chip-id 与 I2C 绑定，未验证扬声器/听筒实际出声、音频通路/PA 模式切换、headset 检测、固件加载或 Android HAL；TWRP 无 tinymix/tinyplay/aplay/amixer，功能性音频输出 NOT_TESTED。
- 下一步：评估 TWRP 下可行的音频功能测试；继续 P4 电源/充电稳定性与 FTS 残留；Android/HAL 音频/触摸/电源需用户明确授权 boot 测试窗口；boot 仍保持原厂。

## C-117 [CONFIRMED（运行时，TWRP ADB）] E-050：将 BLTC RGB LED 驱动由模块改为内建后生成 6 个 LED class 设备并执行 brightness enable/disable 路径
- 主张：E-049 的 stock-like 配置中 `CONFIG_LEDS_SPRD_BLTC_RGB=m`，仅构建 Image 时模块未载入，TWRP 下 `/sys/class/leds` 为空（尽管 runtime DT `bltc-rgb@180` compatible `sprd,sc2721-bltc-rgb` status okay 且父 PMIC `sprd,sc2721` 已注册 regmap）。在 E-049 同一 clean 基线（AW87339 补丁 0002..0004 + FTS V2_2 0005..0010 + battery 0017/0018）上仅把该配置改为 `=y` 后，E-050 Image（17,305,184 B sha256 `5bd15b0d5c4bc148abea2847bab40c65e2301b987333399cb49a04066b4a7b1a`）装入 E-042 TWRP recovery 模板同私钥重签为 `4c4aa08130a3734b139c17ee326e843e4505a55ff6910ba45a30c756eafd6c56`（41,943,040 B，AVB verify RC=0）并刷入 recovery 成功；TWRP 3.5.0_9-20210125 启动、ADB 在线；`/sys/class/leds/` 出现 red/green/blue/red_bl/green_bl/blue_bl 六个设备；写 `blue` brightness 100→0 得到回显 100/0 与 dmesg `sprd_leds_bltc_rgb_enable`/`work_for rgb!`/`sprd_leds_bltc_rgb_disable`；第二次 `adb reboot recovery` 冷启动后六节点保持，`green` 50→0 同样触发 enable/disable；`fts_ts`、`this is tianmao battery`、AW87339 receiver chipid=0x39 与 board hook 日志保持；boot（`e0a0a46c…`）与 vbmeta（`b8e0bf43…`）未改。
- 证据：research/NOTES-052.md；research/evidence/2026-12-23/e050_led.txt（sha256 `f4bb319d6a4f8a05b022662262f7d9e2ad534d6977a0d454b403e8190467db18`）；kernel/configs/qin2pro_touch_audio_led_defconfig（sha256 `beda6b44979972457d65554ea64a57322dd7e35b1d37e44f2e95ecc187c45889`）；qin2pro-local/E-050/{artifacts,recovery,logs}/。
- 反证/局限：仅验证 LED class 注册、sysfs 写入与驱动 enable/disable 路径；实际灯珠是否肉眼可见发光 NOT_TESTED；red/red_bl/green_bl/blue_bl 未逐一写亮度；rising/falling/high/low/on_off 等属性未测；Android lights HAL 未测；stock 配置原为 `=m`，本实验为 recovery 验证改为 `=y`。
- 下一步：继续 P4 其他子系统（TWRP 下音频功能测试、传感器/按键事件、长时充电观测、Wi-Fi/BT 外置模块与内核配置依赖）；Android/HAL 验证需用户明确授权 boot 测试窗口；boot 仍保持原厂。

## C-118 [CONFIRMED（运行时，TWRP ADB）] E-051：PM_SYS CM4 启动 + sensorhub 三路传感器固件加载 + 加速度计 IIO 真实样本
- 主张：E-050 TWRP 下 sensorhub 停在 `mcu_mode=0 (SHUB_BOOT)`、`op_download` 因 SIPC PM_SYS 通道未 READY（`sbuf-6-4 not ready to write`，nwrite=-19）失败，是因为 PM_SYS CM4 未启动。运行时把 `/dev/block/by-name/pm_sys`（sha256 `6ea223bdeeb014356ca342550585a9f5baf92f64af62e52906c75e1371226020`，与 q2p 国际版 PAC `sharkl3_cm4.bin` slice 一致）经 `/proc/pmic/pm_sys` 写入 241,664 B 并写 `/proc/pmic/start` 后，dmesg 出现 `sprd_cproc_native_arm_start:start over` 与 SIPC `smsg_ch_open channel 6-22/6-5/6-6/6-4 success`、`sbuf_thread ... recv cmd msg`；再以无尾换行的 `printf` 写入 `acc_firms=accelerometer_mir3da,accelerometer_mc3416`、`light_firms=light_stk3339`、`prox_firms=proximity_stk3339` 并 `cat op_download` 得到 `543 31`，dmesg `CM4 Version:8(M:15,D:2,V:31,SV:543)`，accel 在 mir3da 失败后由 mc3416 `init sensor success`，light_stk3339、proximity_stk3339 均 `init sensor success`，`mcu_mode=2`、`version=543`，hwsensor_id 显示 acc/prox/light status=1（mag/gyr/prs=2）；启用 handle 1（`echo '1 1' > .../enable`）并设置 IIO trigger `SPRDSensor-dev1`/buffer 后，`dd if=/dev/iio:device1 bs=40 count=4` 取得 160 B 四条记录（handle=1，x/y/z 为 float，z≈9.83–10.16 m/s²，时间戳每 10ms +10000）。
- 证据：research/NOTES-053.md；research/evidence/2026-12-23/e051_sensorhub.txt（sha256 `a2fb42a25d66863dc2366ad0b634173baf8f800b49181ad7066cbef2407467bc`）；qin2pro-local/E-051/logs/（dmesg_after_cm4_start2.txt sha `2b17a3f0…`、dmesg_after_op3.txt sha `ad187759…`、state_after_op3.txt sha `190ec466…`、dmesg_iio_accel.txt sha `91ddf657…`、iio_accel.bin 160 B sha `f528625c…`）。
- 反证/局限：仅 TWRP recovery 环境，未在正常 Android boot/HAL 验证；light/prox 仅固件 init 成功，`in_illuminance_raw=0`、`raw_data4` EPERM、带 light/prox 的 IIO buffer 0 B，数据路径 NOT_TESTED；`/mnt/vendor/productinfo/sensor_calibration_data/*` 在 TWRP 下缺失，校准未从该路径加载；mag/gyr/prs 未加载；module 参数与 CM4 启动在重启后不保留；`hwsensor_id` 名称显示 `don't know`（id_toname 表无 0x0020/0x0058 映射），不能据此判断具体型号；未测 suspend/resume 与长时间稳定性。
- 下一步：研究正常 Android 启动路径中 PM_SYS CM4 的启动者/固件加载与 shub 参数持久化（init/rc 或 U-Boot）；补测 light/prox 数据路径（光照/遮挡、batch、IIO）；Android/HAL 验证需用户明确授权 boot 测试窗口；boot 仍保持原厂。

## C-119 [CONFIRMED（运行时，TWRP ADB）] E-052：TWRP ramdisk 持久化服务每次启动自动加载 PM_SYS CM4 并完成 sensorhub 固件/加速度计路径
- 主张：在 E-042 signed recovery ramdisk 增加 `/sbin/qin2pro_sensorhub.sh`（1,242 B sha256 `e8108f09cac3300d7d1d0b660dae10672234bc751bc21098cb52965a7968039a`）并修改 `/init.recovery.usb.rc`（2,951 B sha256 `de370760dd3e950a634f5281f140aad8f406ebaf87fb8e23c953d6f2e8a290b0`；on boot `start qin2pro_sensorhub`；service class late_start oneshot）后，重启进入 TWRP 无需手工操作即自动完成：等 /data/vendor/sensorhub → `printf '%s'` 设三组固件参数 → `dd if=/dev/block/by-name/pm_sys of=/proc/pmic/pm_sys bs=4096 count=59` → `echo 1 > /proc/pmic/start` → sleep 3 → `cat .../op_download > /dev/null`。E-052 signed recovery（sha256 `905fbc874babed43ef94858d535e4b2d29b824135e0397eead25208d92a83c57`，41,943,040 B，AVB verify RC=0）刷入 recovery 成功；设备回读 recovery=`905fbc87…`、boot=`e0a0a46c…`、vbmeta=`b8e0bf43…` 未改；两次冷启动均 `mcu_mode=2`、`version=543`、hwsensor_id acc/prox/light=1，dmesg 有 `init: starting service 'qin2pro_sensorhub'`（809）、`cproc_proc_write: start!`（970）、`CM4 Version:8(M:15,D:2,V:31,SV:543)`（1269）、三条 `init sensor success`（1285/1306/1315）、`Service 'qin2pro_sensorhub' (pid 267) exited with status 0`（1358）；第二次冷启动同样成功（2248/2707/2723/2744/2753/2796）；IIO 再次采到 4×40 B=160 B（sha256 `b80687fd1707ebe32e63ce93b70ff18734819df7b500e6daab8bccc25c2fe86f`，z≈9.82–10.13 m/s²）；fts_ts、AW87339 chipid=0x39 两路、`this is tianmao battery`、LED 六节点均保持。
- 证据：research/NOTES-054.md（sha256 `2d2fe801b4a4e0a86922541d6a6282674a7050d56452035c61f66ec0006df56b`）；research/evidence/2026-12-23/e052_sensorhub_autostart.txt（sha256 `bab0be12692689fe57929f12e03c702182484c0228827281653dacadb88bbe42`）；device/twrp/Qin/qin2pro/recovery/root/init.recovery.usb.rc（sha256 `de370760dd3e950a634f5281f140aad8f406ebaf87fb8e23c953d6f2e8a290b0`）；device/twrp/Qin/qin2pro/recovery/root/sbin/qin2pro_sensorhub.sh（sha256 `e8108f09cac3300d7d1d0b660dae10672234bc751bc21098cb52965a7968039a`）；scripts/repack_recovery_ramdisk_qin.py（sha256 `dadf6eae5d2dbd7a17322ffc877c288869b3e27f87ac703252b7933f420f2601`）；qin2pro-local/E-052/{recovery,logs}/。
- 反证/局限：仅 TWRP recovery；light/prox 数据路径仍未测；服务为 oneshot，无失败重试/超时日志；未测 Android boot / HAL / suspend-resume。
- 下一步：继续 P4 其他子系统；正常 Android 启动路径的 PM_SYS 启动者（vendor.modem_control service）已观察存在，仍需对照验证；boot 保持原厂。

## C-120 [CONFIRMED（运行时，TWRP ADB；数据通路）] E-053：sensorhub light/prox 的 40 B HAL_SEN_DATA 事件可经 IIO buffer 捕获
- 主张：E-052 自动启动 sensorhub（mcu_mode=2、version=543）后，在 TWRP 下写 `/sys/class/sprd_sensorhub/sensor_hub/enable` 启用 handle 5（light）/handle 8（prox），可由 `shub_data_callback`/`shub_send_event_to_iio` 产生完整 40 B `HAL_SEN_DATA` 事件（header 0x81、len 0x20）；启用 `logctl` dump 时 dmesg 打印完整 `data[i]`；配置 IIO trigger=`SPRDSensor-dev1`、length=4、buffer enable=1 后，`/dev/iio:device1` 各读到 1 条 40 B 记录：light `iio_light_e053.bin` sha256 `34bdb633b5d4b93deed40ff602bb18e865b54a1f0adb958041f0259ccf3246f3`（handle=5，bytes 8..23 全 0，ts=1681166000 us），prox `iio_prox_e053.bin` sha256 `184370c6568c6bf63734ba225a780c5899727075f3b67450e8c4d2246f9a382d`（handle=8，floats=(5.0,0.0,9.0,0.0)，ts=1707518000 us），且无 `active_scan_mask = NULL` 警告。
- 证据：research/NOTES-055.md（sha256 `8625f0ac6194fbff6991f7adc0f3e86d3867e510207bc7d981bb8235ea964153`）；research/evidence/2026-12-23/e053_light_prox.txt（sha256 `bbecec4fb29189417d081d6adcd2c88c47887635e8d5b98ba4ab99cd3800e7af`）；qin2pro-local/E-053/logs/{iio_light_e053.bin,iio_prox_e053.bin,dmesg_logctl_light.txt,dmesg_logctl_prox.txt,light_iio_capture.txt,prox_iio_capture.txt,dmesg_final_e053.txt,state_e053_final.txt}；源码 `drivers/iio/sprd_hub/shub_core.c` L329-339/L341-353/L683-709/L897-937/L1096-1147/L1432-1477。
- 反证/局限：仅 TWRP recovery 运行时，未刷写、未重启；light 事件数据区全 0（backlight 255 后仍 0），无法区分暗环境或值未就绪，物理光照测量 NOT_TESTED；prox floats 含义未确认，未做遮挡/靠近刺激；`raw_data3`=0、`raw_data4` EPERM（`read RegMapR_GetProximityRawData failed!`）；事件由 enable 触发一条，未测持续采样/batch 频率；Android HAL 与 suspend/resume 未测。
- 下一步：由用户做光照/遮挡物理刺激以确认 light/prox 测量语义；继续 P4 其他子系统与 Android HAL（需用户授权 boot 测试窗口）；boot 保持原厂。

## C-121 [CONFIRMED（运行时，TWRP ADB）] E-054：battery_charging_enabled sysfs 双向停止/恢复充电并驱动 fan54015 reg0 切换
- 主张：在 E-052/E-053 TWRP 运行态（recovery `905fbc87…`、boot `e0a0a46c…`、vbmeta `b8e0bf43…` 未改）下，写 `/sys/class/power_supply/battery/battery_charging_enabled` 0→1 可双向控制充电：写 0 返回 0，battery `status` 转 `Not charging`，dmesg `[3062.350376] battery charging enabled 0` → `[3062.350404] event :0x12` → `[3062.350414] stopflags flags:0x200` → `[3062.350906] sprdbat_stop_charge`，fan54015 reg0 `208/d0`→`192/c0`；写 1 返回 0，battery `status` 恢复 `Charging`，dmesg `[3088.858662] battery charging enabled 1` → `[3088.858690] event :0x13` → `[3088.858704] clear_stopflags` → `[3088.861030] sprdbat_start_charge` → `[3088.868749] start_charge health:1,chg_current_type:550`，reg0 恢复 `208/d0`；之后 `post_state.txt`/`state_e054_final.txt` 保持 Charging、charging_enabled=1、input_current_limit=500000、health=Good；`battery_charging_enabled` 读回 -1 是源码 getter 在无 `get_charge_status` 时返回 `-EPERM`，不是写入失败。
- 证据：research/NOTES-056.md（sha256 `1ece0d1061901aba576731df1da01f49d49d4b35a354c7f91f2ad21023cf3d01`）；research/evidence/2026-12-23/e054_charge_control.txt（sha256 `c3a2d5995ebcaedd76c3adafa44640fb6e7dbd5819e43649ee0f98586af62d34`）；qin2pro-local/E-054/logs/{pre_state.txt,write0_poll.txt,write1_poll.txt,post_state.txt,state_e054_final.txt,dmesg_charge_events_e054.txt,dmesg_full_e054.txt}；源码 `drivers/power/sprd_battery.c:783-787,849-860,906-926`。
- 反证/局限：仅 TWRP recovery 运行时，未真插拔、长时充电曲线、JEITA 温控、关机充电、Android power HAL、suspend-resume；只测 `battery_charging_enabled` 一个属性；capacity 90→89、charge_counter 1917000→1895700 的窗口变化受屏幕常亮与测试时长影响，不能用于评估充电效率。
- 下一步：继续 P4 电源/充电稳定性（长时充电、温度/电流边界、`charging_enabled`/`input_current_limit` 对照）与其他子系统；Android/HAL 需用户明确授权 boot 测试窗口；boot 保持原厂。
## C-122 [CONFIRMED（运行时，TWRP ADB）] E-055：sprd_backlight pwm_bl brightness/bl_power sysfs 控制
- 主张：在 E-052/E-050 TWRP 运行态（recovery `905fbc87…`、boot `e0a0a46c…`、vbmeta `b8e0bf43…` 未改）下，`/sys/class/backlight/sprd_backlight/brightness` 写 0→1→64→128→255 rc=0 且读回 actual_brightness 同比，dmesg 每步 `backlight: pwm_bl: brightness = N`（[4678.848623]、[4679.119539]、[4679.297189]、[4679.526216]、[4679.764298]）；写 256 被钳 255 并 `[4680.042111] warning: brightness 256 > max_brightness 255`；`bl_power` 1 → `[4680.245927] pwm_bl: brightness = 0`，0 → `[4680.532066] brightness = 255`；最终恢复 brightness=255 actual=255 max=255 bl_power=0 type=raw。`actual_brightness` 在无 get_brightness 时返回 props.brightness，不是硬件反馈。
- 证据：research/NOTES-057.md；research/evidence/2026-12-23/e055_backlight.txt（sha256 `add074c1c5e7ef4216df1c94be188cb4bc42405b2ee5c70a6fa04ee743cb409d`）；qin2pro-local/E-055/logs/{pre_state_e055.txt,backlight_seq_e055.txt,state_e055_final.txt,dmesg_pre_e055.txt,dmesg_after_e055.txt}；源码 drivers/video/backlight/pwm_bl.c:95-121、drivers/video/backlight/backlight.c:132-205,248-262；dev_runtime.dts:12-20。
- 反证/局限：仅 TWRP 运行时；未目视灯珠实际亮度/屏幕显示，未读 PWM 占空寄存器（debugfs pwm 不可用）；未测 Android display HAL/自动亮度/suspend-resume；未做持续亮度扫描。
- 下一步：P4 display/backlight 继续（PWM 占空或目视确认）；继续其余子系统；Android/HAL 需用户授权 boot 窗口；boot 保持原厂。
## C-123 [CONFIRMED（运行时，TWRP ADB）] E-056：SPRD vibrator 内置驱动、PMIC 0xeb4 LDO 开关与物理振动
- 主张：在 E-050 基线仅将 `CONFIG_SPRD_VIBRATOR=m`→`=y`（defconfig `qin2pro_touch_audio_led_vib_defconfig`，108,651 B sha256 `2c37de91…`）构建的 E-056 自研内核（Image 17,306,720 B sha256 `249b9929…`，signed recovery 41,943,040 B sha256 `bd31e489…`，AVB verify RC=0，刷入 recovery 成功；boot `e0a0a46c…`/vbmeta `b8e0bf43…` 未改）运行于 TWRP recovery 时，`/sys/class/timed_output/vibrator/enable` 可写且 hrtimer 倒计时生效（2000ms：t0_ns=1979048577→t200ms=1736072308→t2300ms=0；write 0 立即归零）；PMIC regmap `spi5.0` 0xeb4 在使能时由 `000003b4` 变 `000000b4`、关闭后恢复 `000003b4`；手动启动 sensorhub 后 CM4 加速度计在振动期间检测到物理机械振动（最大均值偏差 5.624 m/s²，100ms 窗平均偏差由 <0.18 升至 5.32 m/s²）。
- 证据：research/NOTES-058.md；research/evidence/2026-12-23/e056_vibrator.txt（sha256 `8292c38a905461bacf90b4b352ef061f5da2747f682c255cdac113fbe068814e`）；qin2pro-local/E-056/logs/{build.log,state_e056.txt,vibrator_sysfs_test.txt,vibrator_value_probe.txt,vibrator_regmap_toggle.txt,sensorhub_start_for_vib.txt,iio_base_e056.bin,iio_vib_e056.bin,dmesg_boot2_e056.txt,state_boot2_final_e056.txt}；源码 `drivers/soc/sprd/sprd_vibrator.c:54-67,86-101,103-112`、`drivers/staging/android/timed_output.c:31-55`、runtime DTS `vibrator@eb4`（compatible `sprd,sc2721-vibrator`）。
- 反证/局限：仅 TWRP recovery 运行时；`vibrator_get_time` 返回 int，>2.147s 剩余 ns 溢出/回绕（16000/20000 同读数证明 clamp 15000）；物理振动仅在第一次启动、手动启动 sensorhub 后测量；未验证 Android HAL/framework、suspend-resume、长时连续振动、电流/功耗；第二次冷启动回归触摸/AW87339/tianmao 电池/LED 保持，mcu_mode=0 因 E-042 ramdisk 无 E-052 自启。
- 下一步：P4 继续（集成 E-052 ramdisk 自启、FTS 残留警告、音频实际出声、sensorhub light/prox 物理语义、电源/充电稳定性）；Android/HAL 与 boot 测试需用户明确授权窗口；boot 保持原厂。
## C-124 [CONFIRMED（运行时，TWRP ADB）] E-057：E-056 自研内核 TWRP 音频通路可配置，但 hw_ptr 仅 ~2,932 frames/s（48 kHz 的 6.1%）
- 主张：E-056 自研内核 TWRP 运行态下（recovery `bd31e489…`、boot `e0a0a46c…`、vbmeta `b8e0bf43…` 未改），用正确 `tinymix_static -D 0 set ...` 设置 SPKL/HPL/HPR 等 10 项并跑 `tinyplay_static ... -D 0 -d 0 -p 1024 -n 4 -E`（1 kHz 48 kHz stereo S16_LE WAV，768,044 B）：hw_params 六点均 48000 (48000/1)/S16_LE/2ch/period_size 1040/buffer_size 4160，state 六点全 RUNNING，dmesg_t3 有 `vbc_hw_params VBC(DAC01)`、`vbc[0].rate=48000`、`aw87339 id=0 spk_on=1`、`aw87339_l spk on`；但 hw_ptr t1..t6=4320/8240/12160/13120/17200/21120（uptime 544.12→549.85），(21120−4320)/5.73=2,931.9 frames/s=48,000 的 6.1%（约 1/16），6 s 仍 RUNNING，tinyplay.log 0 B。
- 证据：research/NOTES-059.md（sha256 `dbfefd98433fd4a4e7cbb0b9bc9d3914df0a20fcd1f1a15e9ff08e63a0c80b4f`）；research/evidence/2026-12-23/e057_e059_audio_slow.txt（sha256 `73dcc359367bcb3e695efc3ccc2d9a16f3e54706789a3ccf2893e6348f5e6264`）；qin2pro-local/E-057/logs/e057_run_v2/{result.txt, mixer_after.txt, dmesg_t3.txt}`（result sha `b0ccbd45…`、dmesg sha `53e9434b…`）。
- 反证/局限：hw_ptr 为 `sprd_pcm_pointer_1stage` 的 DMA source address 软件计数，非频域测速；clk_summary 不可读（debugfs 未挂）；只测一组参数；`E-057/logs/e057_run` 是旧 tinymix 语法失效运行（未设 mixer），不作证据。慢速原因本实验不能单独归因（E-059 见 C-125）。
- 下一步：用原厂 #2 内核同条件对照（E-059/C-125）；窗口 10:00–12:00/19:00–23:00 外不做发声测试；boot 保持原厂。

## C-125 [CONFIRMED（对照实验，TWRP ADB）] E-059：原厂 #2 内核同条件复现 ~2,509 frames/s 慢速，排除 E-056 自研内核回归
- 主张：E-059 = 设备原厂 boot #2 内核（`qin2pro-local/E-059/stock/stock-boot-Image` 17,357,464 B sha256 `d8fd3603e968d222fa4d557b5f95a6a36a5c9ed8db5aa07e44b32ac96a53ab39`，`Linux version 4.4.147 (dqbldsvr2@jenkins-4) ... #2 SMP PREEMPT Sat Nov 7 11:19:39 CST 2020`）仅替换 E-042 signed recovery 的 kernel 重签（signed 41,943,040 B sha256 `00fe6cbfa7faf68f9dcd4d3634d3afc2e6a551cd1942de2c7e8ddd31dffe025f`，AVB verify RC=0），同 E-042 TWRP ramdisk/dtbo；10:45 刷入、TWRP uname #2，同 v2 脚本同条件：hw_ptr t1..t6 2480/5280/8000/10960/13760/16480（uptime 33.09→38.67），(16480−2480)/5.58=2,509.0 frames/s=48,000 的 5.2%（约 1/19），state 六点 RUNNING，dmesg 有 vbc_hw_params/vbc[0].rate=48000/aw87339 spk on；与 E-056 2,931.9 同量级 → 排除 E-056 自研内核改动为回归原因，指向 TWRP 环境/共享 stock 音频栈，根因未定。
- 证据：research/NOTES-060.md（sha256 `a5064ceaedacd5cd3fa850a3dcf4512b4983c8704bc19c230cb522390ae36cf7`）；research/evidence/2026-12-23/e057_e059_audio_slow.txt；qin2pro-local/E-059/logs/e059_run_v2/{result.txt,dmesg_t3.txt}（result sha `a49eb34c…`）、flash_v2.log `d11f0ac0…`、restore_e056_v2.log `0513697b…`。
- 反证/局限：两次共用 E-042 TWRP ramdisk，未测原厂 ramdisk/正常 Android，不能排除 TWRP/ramdisk 环境；hw_ptr 非频域；差 ~17% 属噪声级、同量级不能称完全相同；E-059 config 4156 行同设备原厂，E-056 vs 设备 27 key 差无音频项。
- 下一步：TWRP 内分离时钟（debugfs mount 后读 clk）、DMA/pointer、period；恢复 E-056 后设备状态：recovery `bd31e489…`、boot `e0a0a46c…`、vbmeta `b8e0bf43…`、uname #1 06:00 UTC、mixer 默认；boot 保持原厂。

## C-126 [CONFIRMED（对照实验，Android GSI）] E-060：正常 Android 11 GSI 原厂 #2 内核同量级慢速，排除 TWRP 环境
- 主张：E-060-B 正常 Android 11 GSI（原厂 #2 内核 #2 SMP PREEMPT Sat Nov 7 11:19:39 CST 2020，无 TWRP）同条件 tinyplay 下，hw_ptr 3040→17440（uptime 61.69→67.89）=14400/6.20=2,322.6 frames/s=48,000 的 4.8%（约 1/20.7），state 六点 RUNNING，dmesg vbc_hw_params/vbc[0].rate=48000/aw87339 spk on；与 E-059 的 2,509.0（5.2%）、E-057 的 2,931.9（6.1%）同量级。E-060-A E-056 TWRP 挂 debugfs 后仍慢（t1→t4 1201.1、t5→t6 1777.8 frames/s，trigger 在 t4→t5 重置）；六点 clk_summary 与 idle 完全相同（clk_audif/clk_audio_gate/clk_26m_pmu 0/0 26000000，vbc_eb/aud_eb/audif_eb 0/0 128000000，clk framework 计数看不到 aon_apb 直写 gate 的硬件状态）。→ 排除 TWRP 环境/E-042 ramdisk 为慢速来源，慢速在共享 stock 4.4.147 音频栈或硬件路径内，根因未定。
- 证据：research/NOTES-061.md（sha256 `8064774c83afa5b8efe69f2f1c7f32ef116041add5728224155f61accff13745`）；research/evidence/2026-12-23/e060_audio_env_control.txt（sha256 `2c952604004cffbdcf58bfb49640f2f3cd283d6216e0c5655486f66180d72683`）；qin2pro-local/E-060/logs/e060_run/{result.txt,dmesg_t3.txt}（result sha256 `8d17535e…`、dmesg `6a02e39e…`）、e060_android_run/{result.txt,dmesg_t3.txt}（result `220eb8d3…`、dmesg `c516bfbf…`）；result 原文在 qin2pro-local/E-060/logs。
- 反证/局限：GSI 是 Android 11 userspace，不是原厂 Android 9 完整系统；非纯单一变量（TWRP→正常 Android GSI）；hw_ptr 是软件指针非频域测速；6 s 短样本；clk_summary 全 0 只说明 clk framework 未计数，不能证明 APB gate 硬件状态；未读物理寄存器。
- 下一步：继续 stock 4.4.147 音频栈根因（读 AON APB/PMU 寄存器 / VBC-codec 时钟门控 / DMA pointer）；声测仅 10:00–12:00/19:00–23:00；boot 保持原厂。

## C-127 [OBSERVED（E-061 中止）] E-061 音频寄存器只读调试模块 insmod 成功；全量 /proc 读取超时后 qin2pro ADB 失联，无寄存器数据
- 主张：E-061 out-of-tree 只读模块 qin2pro_audiodebug.ko（212,528 B，sha256 6460f318…）在 E-056 TWRP 上 insmod RC=0（dmesg taints kernel、aon=ffffffc07d7b7800 pmu=ffffffc07d329000 vbc=ffffff800f500000），但 13:17:29 adb -s qin2pro exec-out cat /proc/qin2pro_audioreg 30s 超时（rc124，0 B），13:18:43 后 qin2pro 从 adb devices 消失（USB PnP 仍枚举 Android ADB Interface，fastboot 空）。宽范围 regmap 读（AON 0x0..0xfc、PMU 0x0..0x2fc、VBC 0x0..0x1fc）后设备挂死/ADB 无响应。未取得任何寄存器值。
- 证据：research/NOTES-062.md（sha256 c35756b8eaf00af954066836e78c11773da5a2510df67fac2ab6bc175d078b68）；research/evidence/2026-12-23/e061_audio_reg_module_incident.txt（sha256 28ea2c353f3c038d3e16c94f0735361b9952c26c7743fff33ff303d0ee787a25）；qin2pro-local/E-061/logs/incident.txt（sha256 198831d8…）、build.log（6435aef6…）。
- 反证/局限：无设备侧证据；失联原因为时间相关推断，具体寄存器未知；H-072 未验证（INCONCLUSIVE）。不能引用任何寄存器结论。
- 下一步：用户长按电源键 ~10s 强制重启（预计原 Android GSI serial Qin2ProSM2001021418 → adb reboot recovery）；恢复后仅单寄存器小范围读，禁止全范围 dump；boot 保持原厂。

## C-128 [INFERRED（E-063 静态复核）] E-057 音频慢速的四条静态路径自洽，未找到可解释 ~1/16 的算术或配置错误
- 主张：对 E-057 v2 dmesg_t3:2920-2956 的 1-stage DMA 配置（chan=2 totsize=0x4100 period=0x1040 linklist_node_size=0x2a0；datawidth=1 fragmens_len=0xa0 block_len=0x820 trans_len=0x820；src_step=4 dst_step=0 source_offset=0x1040 step_num=0x410 fact=2 node_bytes=0x820；4 节点 src 0xf9250000/…30c0 des 0x40021000 dev_id7）按 sprd-2stage-dmaengine-pcm.c:2240-2472、sprd_dma.c:583-651、sprd_dma.h:62-64 逐项复算一致；sprd_pcm_pointer_1stage:2817-2869 + sprd-2stage-dmaengine-pcm.h:137-148 + sprd_dma.c:440-450 的 src 地址折算无位宽/算术错误；AUD_DAC_CTL 0x03f1 低4位=1=DAC_FS_MODE_48k（sprd-codec.c:1225-1266,4102-4138）；clk_audif mux（dev_runtime.dts:3297-3305）全树无 consumer 且 E-060-A 六点 clk_summary 全为 0（clk framework count 看不到 APB 直写 gate）→ 四条静态路径均不能解释 ~2.3–2.9k frames/s，根因仍未定。
- 证据：research/NOTES-064.md；research/evidence/2026-12-23/e063_audio_static_review.txt（4,133 B，sha256 cabc92e2…）；E-057 v2 dmesg_t3.txt; E-060-A result.txt。
- 反证/局限：纯离线静态复核，无设备侧新数据（qin2pro ADB/fastboot 空）；未读 AON APB/PMU/VBC 物理寄存器，clk framework count 0 不能证明 APB gate/时钟选择位状态，不能排除未覆盖路径。
- 下一步：设备恢复后按 E-062 白名单做单寄存器读（AON_APB_EB0 bit17-19 等）；窗口外只读；boot 保持原厂。

## C-129 [OBSERVED（E-064 离线解码）] E-057 v2 t3 的 VBC 播放态寄存器使能位与 FIFO 水位全部符合驱动预期，无异常
- 主张：E-057 v2 t3（uptime 546.37、state RUNNING、hw_ptr 12160）的 `vbc_t3.txt`（5,447 B，sha256 217df144…）解码：VBC_ENABLE_CTRL(0x18)=0x00000303 → DAC0/1_FIFO_EN + DAC0/1_DMA_EN；VBC_CHN_EN(0xC8)=3 → DAC0/1_DP_EN；VBC_DAC_SRC_CTRL(0x94)=0 → vbc_da_src_set(48000) 的 bypass 值；VBC_DAC01_FIFO_LVL(0xE4)=0x0001e050 → AF_LVL=80/AE_LVL=240=VB_DA01_FULL/EMPTY_WATERMARK；DAC0/1_FIFO_STS(0xBC/0xC0)=0x00210250 → bit18 FIFO_EMPTY=0（非空）；DGMIXER_EN/EQ6_EN/ALC_EN 均 1。无门控位缺位/水位异常可解释 ~1/16 慢速。
- 证据：research/NOTES-065.md（sha256 f5f178dd…）；research/evidence/2026-12-23/e064_vbc_playback_register_decode.txt（2,667 B，sha256 ec3b3217…）。
- 反证/局限：仅单点 t3 离线解码，无新设备数据（qin2pro ADB/fastboot 仍空）；不能证明 APB 时钟门控/模拟时钟状态；源内位段解释对保留位未知。
- 下一步：设备恢复后按 E-062 白名单单寄存器读；窗口外只读；boot 保持原厂。

## C-130 [HYPOTHESIS（E-065 静态证据）] E-057 音频 hw_ptr 慢速可由「DMA period 回调缺失 + 1Hz /proc status 读唤醒副作用」解释（待机验证）
- 主张：E-057/E-059/E-060 全部 playback 日志无 `DMA Callback CALL` →（sp_asoc_pr_info 的 SP_AUDIO_DEBUG_BASIC 默认开，dmesg:2922 同宏行可证）sprd_pcm_dma_buf_done 的首次回调必打印且 cb_called 每次 hw_params 重置（:2689）→ 6s 内回调从未调用、snd_pcm_period_elapsed 未发生；读 `/proc/asound/card0/pcm0p/sub0/status` 经 pcm_native.c:756-757 snd_pcm_update_hw_ptr→pcm_lib.c:487→:228-230 twake wake_up，1Hz 读把 2s wait_for_avail 超时（pcm_lib.c:1903-1926,1949,1974-1979）不断打断（否则应 -EIO，而 E-057 v2 6s RUNNING/tinyplay.log 0B）。E-057 v2 步差 +3920/+3920/+960/+4080/+3920，总 16,800≈4×4160 buffer → 每次读≈放行一个 buffer 的测量假象；H-073。
- 证据：research/NOTES-066.md（sha256 88d4daf94c90dc92069816a4e830d76fc6fb41a512df6dce2eb5cace8e227fa6）；research/evidence/2026-12-23/e065_audio_dma_callback_static.txt（5,104 B，sha256 144f9f902b7a877e1dc5a07bc92a5121a652b018d99a3be6331416968c5df81c）。
- 反证/局限：纯离线（qin2pro ADB/fastboot 空）；无播放时 /proc/interrupts sprd_dma 计数与无读对照；snd_pcm_lib_write1:2045-2047 入口 update 次路径未排除；未读物理寄存器。
- 下一步：设备恢复确认 E-056 哈希后，①读 /proc/interrupts 82 基线 ②不读 /proc 播放验 ~2s -EIO ③对照读/不读 hw_ptr（声测仅 10:00–12:00/19:00–23:00）；boot 保持原厂。

## C-131 [CONFIRMED（E-066 运行对照）] E-057/E-059/E-060 音频慢速 = 缺 period 唤醒下外部 /proc status 轮询节流，不是 48 kHz 采样时钟变慢；紧轮询 4.000 s 音频 4.008 s 播完（47,900.7 frames/s，99.79%）
- 主张：E-066 在 E-056 TWRP（recovery bd31e489…、boot e0a0a46c…、vbmeta b8e0bf43…）同一 48 kHz/2ch/S16_LE 4.000 s WAV 与同一低音量 mixer 路由下：不读 /proc/asound 状态 5 s 时 tinyplay 仍存活（ALIVE_AFTER_5S yes、WAIT_RC=143、tinyplay.log 0 B；原 H-073 的“约 2 s -EIO 退出”预测被反证）；~9–10 Hz status 读 30 点时 hw_ptr 1760→31120（Δt 3.1262567 s，9,391.4 frames/s）；紧循环 status 读时 tinyplay rc=0、`Played 768000 bytes. Remains 0 bytes.`、dmesg trigger cmd:1 3969.025745 → cmd:0 3973.034040（4.008295 s，192,000 帧 = 47,900.7 frames/s，48 kHz 的 99.79%）。全程 dmesg 0 条 `DMA Callback CALL`、/proc/interrupts `sprd_dma` GICv3 82 前后为 0。→ 慢速是缺 period 唤醒时依赖外部 status 读刷新 hw_ptr 并唤醒写线程的轮询节流；硬件 DAC/VBC 路径在紧轮询下实时 48 kHz。
- 证据：research/NOTES-067.md（7,276 B，sha256 `e47c6869a8327f51cf9b3ec5a98789dc5a582ee06a81591f50051e5d3659fc5f`）；research/evidence/2026-12-23/e066_audio_polling_controls.txt（7,355 B，sha256 `7c5abf0e826c6080e1b40e77c7cca36254a92e33ab08b4ae9dc951b6dc2d2f1e`）；脚本副本 e066_hifreq2.sh.txt（`fe30225a…`）、e066_pollbusy.sh.txt（`e12869a4…`）、e066_nopoll_test.sh.txt（`227a6b8e…`）；本地原始日志 qin2pro-local/E-066/logs/{run1,hifreq2,pollbusy}；hw_params 48000/S16_LE/2ch/period 1040/buffer 4160；codec_t AUD_DAC_CTL=0x03f1。
- 反证/局限：无麦克风/人耳/示波器声学测量；48 kHz 判据是 ALSA 帧计数+dmesg trigger 时间+WAV 大小+tinyplay 完成日志；pollbusy 不是产品级修复（CPU 开销/长时稳定性未测）；未验证原厂 Android HAL 正常播放如何规避缺唤醒。
- 下一步：P4 音频查原厂 HAL/音频策略；如需根治，评估 AON DMA/VBC 唤醒路径或客户端持续刷新 hw_ptr 策略；声测仅 10:00–12:00/19:00–23:00；boot 保持原厂。

## C-132 [CONFIRMED（E-066/E-068 运行时 + E-091 静态链，Round 77 升级）] AON DMA（40100000）无 interrupts 属性、probe 不注册 IRQ，与音频 VBC DMA 0 次完成回调/0 中断计数一致
- 主张：运行时 dev_runtime.dts:930-940 的 AON DMA 节点 dma-controller@40100000（sprd,aon-dma-v2.0，9 chan）无 `interrupts` 属性，而 sprd-pcm-audio 的 dmas 用 phandle 0xe0（AON DMA，dev_runtime.dts:4369-4379）；drivers/dma/sprd_dma.c:1720-1726 仅 of_find_property("interrupts") 存在才 platform_get_irq，:1826-1837 仅 irq != -ENXIO 才 request_irq/tasklet_init。→ 可解释 E-066 全部 playback 0 条 `DMA Callback CALL`、/proc/interrupts 仅 GICv3 82 sprd_dma 且计数 0（AP DMA 路径未参与 VBC 音频），sprd_pcm_dma_buf_done/snd_pcm_period_elapsed 不运行 → 无 period 唤醒。
- 证据：research/NOTES-067.md；research/evidence/2026-12-23/e066_audio_polling_controls.txt；dev_runtime.dts:930-940,4369-4379；drivers/dma/sprd_dma.c:1720-1726,1826-1837；sprd-2stage-dmaengine-pcm.c:1046-1057,1323-1365,2384-2385；E-066 hifreq2 的 clk_play。
- 反证/局限：AON DMA 硬件无中断/无其它唤醒路由为源码+DT+运行时无 IRQ/无回调推断（未读物理寄存器、未示波/IRQ trace）；C-131 的运行对照已确认节流机制本身。
- 下一步：若需根治，离线评估为 AON DMA/VBC 增加 period 唤醒或改用不依赖 period 唤醒的 PCM 客户端；修改前单独分析/授权。
- 补充（Round 77 / E-091，状态 INFERRED→CONFIRMED 静态）：静态链已逐环闭合——①`dev_runtime.dts:4369-4379` sprd-pcm-audio 的 dmas 全为 phandle 0xe0；②`dev_runtime.dts:930-940` dma-controller@40100000 "sprd,aon-dma-v2.0" 仅 reg/#dma-cells/#dma-channels/syscon/clock，**无 interrupts**（对照 AP DMA `:706-716` 有 `interrupts=<0x00 0x32 0x04>`）；③BSP `sharkl3.dtsi:565`、`sharkle.dtsi:456`、`sharklj1.dtsi:684` 的 aon_dma 同样无 interrupts（平台设计）；④`drivers/dma/sprd_dma.c:1721-1726` 条件取 IRQ、`:1826-1829` 条件 `devm_request_irq`（注释 “if there is no irq, do not request”）；⑤`sprd-2stage-dmaengine-pcm.c:1323-1365` 只有该 DMA 回调里才 `snd_pcm_period_elapsed()`，`cb_called` 于 `:2689` 清零；⑥同文件 `:1040-1049` 对非 I2S（VBC）分支显式 `|SNDRV_PCM_INFO_NO_PERIOD_WAKEUP`，驱动自述无 period 唤醒；⑦tinyalsa `src/pcm.c:460-469` NOIRQ→NO_PERIOD_WAKEUP + `:1568-1590` mmap 轮询、`:1676-1691` 阻塞 RW ioctl。运行时四联征（无 DMA Callback CALL / sprd_dma IRQ 0 / 阻塞客户端 2.3–2.9k fps / MMAP+NOIRQ 客户端 47,584 fps）全部一致。证据：`research/evidence/2026-12-24/e091_audio_period_wakeup_irq.txt`、`research/NOTES-091.md`。局限：未读 AON DMA 物理寄存器（禁止再宽范围扫描）、无 IRQ trace/ftrace。

## C-133 [CONFIRMED（E-067 静态：原厂 HAL 二进制+源码）] 原厂 Qin 32-bit 音频 HAL 的 out_write 以 PCM_MMAP|PCM_NOIRQ|PCM_MONOTONIC（flags 0xb）打开 PCM，并用时间戳/avail 轮询 + pcm_mmap_write 写入，不依赖 period 唤醒
 - 主张：`/vendor/lib/hw/audio.primary.sp9863a.so`（312,364 B，sha256 `132bcecdc9591d681f6551aa78b12e600847750ca3ac019d7677ccab08c07c39`，32-bit ARM）的 `out_write`（0x22568，Thumb st_value 0x22569，size 9024）内 5 处 `pcm_open` 调用点（0x22b5e、0x22c36、0x23312、0x2389e、0x23f2a）的 `r2` 均为 `0xb`；按 tinyalsa 常量即 PCM_OUT(0)|PCM_MMAP(1)|PCM_NOIRQ(2)|PCM_MONOTONIC(8)。`out_write` 无 `pcm_write`/`pcm_writei`，有 5 处 `pcm_mmap_write`、1 处 `pcm_get_htimestamp`、3 处 `pcm_set_avail_min`、7 处 `usleep`；`/vendor/etc/audio_hw.xml` 设 `<interrupt_playback_support value="false"/>`。tinyalsa `src/pcm.c:460-469` 的 `PCM_NOIRQ` 设置 `SNDRV_PCM_HW_PARAMS_NO_PERIOD_WAKEUP`，`pcm_mmap_transfer:1536-1613` 按 `noirq_frames_per_msec=rate/1000` 计算 poll 超时。原厂 HAL 因而走 MMAP+NOIRQ 时间戳轮询，不依赖 E-066 证实的缺失 period 唤醒。
 - 证据：`research/NOTES-068.md`（7,440 B，sha256 `9e09a520263674744928ec6b36bef9cafffedaeae073e3e578ec9be6a88fb595`）；`research/evidence/2026-12-23/e067_hal_audio_policy.txt`（5,121 B，sha256 `d5c97ebe3f357c1b86bddcf9eb45a92ac98bc186053c2855f429bd1de2d93808`）；私有 HAL/反汇编 `qin2pro-local/work/e067/`（不提交专有二进制）；E-066 运行对照见 C-131。
 - 反证/局限：静态分析，未在 Android 用户态实际运行 vendor HAL，未观察音频策略选择 `pcm_config_mm`/`pcm_config_mm_ul`/offload 分支；只完整扫描 `out_write`；无听感/声学测量。
 - 影响范围：P4 音频；说明原厂 HAL 不依赖 period 唤醒，E-057/E-059/E-060 的慢速属于测试工具路径；若需 TWRP 播放工具应改用支持 NOIRQ 或持续刷新 hw_ptr 的客户端。

## C-134 [CONFIRMED（E-067 静态 + E-066 运行）] tinyplay 默认非 MMAP 阻塞写路径不含 PCM_NOIRQ，是 E-057/E-059/E-060 音频慢速的直接来源
 - 主张：`qin2pro-local/work/tinyalsa/utils/tinyplay.c:58` 默认 `cmd->flags=PCM_OUT`；L362-363 的 `-M` 只加 `PCM_MMAP`，L365-366 的 `-E` 只设 eos，均不设 `PCM_NOIRQ`；主循环 L487-503 调 `pcm_writei` → `src/pcm.c:1676-1694` 非 MMAP 的 `SNDRV_PCM_IOCTL_WRITEI_FRAMES` 阻塞写，依赖 period 唤醒/hw_ptr 刷新。E-057/E-059/E-060 使用 `-p 1024 -n 4 -E`（无 `-M`/NOIRQ），在 AON DMA 缺 period 唤醒时被外部 status 轮询节流（E-066：1 Hz 约 2.3–2.9k frames/s，紧轮询 4.008295 s 播完 4.000 s WAV=99.79%）；原厂 HAL 不经过该阻塞路径（C-133）。
 - 证据：`research/NOTES-068.md`、`research/evidence/2026-12-23/e067_hal_audio_policy.txt`、`qin2pro-local/work/tinyalsa/{utils/tinyplay.c,src/pcm.c}`；E-066 见 `research/NOTES-067.md`。
 - 反证/局限：未重跑带 `-M` 或 NOIRQ 的 tinyplay；未运行 vendor HAL 的 Android 音频通路；无听感/声学测量；tinyplay 源码本地为同版本 tinyalsa，设备 `tinyplay_static` 行为已由 E-066 运行证实。
 - 影响范围：P4 音频根因收尾；后续测试用 tinyplay 应改造成 MMAP+NOIRQ/轮询客户端，不以它的默认阻塞写评价内核音频。

## C-135 [CONFIRMED（E-068 运行 + E-067 静态）] 自建 tinyalsa PCM_MMAP|PCM_NOIRQ|PCM_MONOTONIC 客户端无需外部 /proc/asound status 轮询，即可在 E-056 TWRP 上按 48 kHz 实时播放
 - 主张：在 E-056 TWRP（4.4.147 #1，AON DMA 无 period 唤醒）上，显式 flags=0xb、period=1024、period_count=4、avail_min=1024 的 tinyalsa 客户端 `e068_noirq_player` 播放 4.000 s 48 kHz/2ch/S16_LE WAV（192,000 帧），播放期间不读任何 `/proc/asound` status，仍于 4.034968 s 完成写入（47,584.0 frames/s = 48k 的 99.13%；含 150 ms drain 总 4.191714 s，overall 45,804.7 fps），pcm_stop/pcm_close rc=0、result=OK；`pcm_mmap_write`/`pcm_get_htimestamp` 路径成立；dmesg 有正常 VBC/aw87339 启停、无 `DMA Callback CALL`、sprd_dma IRQ 0。
 - 证据：`research/NOTES-069.md`（8,203 B，sha256 `a5efcfba5289ab85f5b0d353bd32b482adbb8c7f40e71366bb98af8b81a8e305`）；`research/evidence/2026-12-23/e068_noirq_client.txt`（4,956 B，sha256 `5c387714538660dc24c1cbf7ce30cedeb5530df28249b2094d7b99cc774d0654`）；源码/脚本/构建副本 `e068_noirq_player.c.txt`（`152ecb2e…`）、`e068_noirq_test.sh.txt`（`f9681841…`）、`e068_build.log.txt`（`c19d0dfd…`）、`e068_build_info.txt`（`093712b7…`）；本地原始日志 `qin2pro-local/E-068/logs/e068_run/`；二进制 sha256 `1f3e286e51e76cfeb907cd43db1d0c1a981329ec224d0cd89582895215b2c604`（767,512 B，不提交二进制）。
 - 反证/局限：仅 4 s 单次播放与 TWRP 环境；未运行 vendor Android HAL、未做连续长播/暂停恢复/睡眠唤醒；无听感/声学/示波器测量；`pcm_mmap_write` 为 tinyalsa deprecated API（与原厂 HAL 同类调用）；脚本尝试 `tinymix reset` 不受支持，已按测试前读数手动恢复全部 11 项并 diff 为空。
 - 影响范围：P4 音频；与 C-131/C-133/C-134 一起闭合 E-057/E-059/E-060 慢速根因（测试工具路径，不是硬件/DMA 频率）；MMAP+NOIRQ 客户端可作后续 TWRP 音频回归工具。

## C-136 [OBSERVED（E-069 只读枚举）] Qin 2 Pro 的 gpio-keys 已注册 event1，四个键码与设备 DTS 一致
 - 主张：E-056 TWRP 下 `/proc/bus/input/devices` 的 input1/event1 为 `sprd-gpio-keys`（Phys=`gpio-keys/input0`，Handlers=`sysdump event1`，PROP=0，EV=3，KEY 位图 `200000 0 1c000000000000 0`；bustype/vendor/product/version=0019/0001/0001/0100；event major/minor=13/65）。`getevent -pl /dev/input/event1` 列出 KEY_VOLUMEDOWN(114)、KEY_VOLUMEUP(115)、KEY_POWER(116)、KEY_SOUND(213)。设备 runtime DTS `qin2pro-local/work/dts/dev_runtime.dts:30-67` 的 key-volumedown/0x72、key-volumeup/0x73、key-power/0x74、key-voice/0xd5 四节点与之一一对应，四键均有 `gpio-key,wakeup`，其中 power/voice/volumeup 另有 `gpio-key,level-trigger`，voice/volume 的 debounce=2 ms。
 - 证据：`research/NOTES-070.md`（5,071 B，sha256 `9d9da0ea32b1ba3d3518c2a05f626bf4eb1a2045fe0e7883e8ae88cadaf00448`）；`research/evidence/2026-12-24/e069_gpio_keys_inventory.txt`（3,227 B，sha256 `852fb4598204785d67846998425d1e1973e9eb1fc418c98a9c298dc350e5c723`）；原始输出 `e069_key_inventory_raw.txt`（1,756 B，sha256 `7b8d5365ddf029395033cb12f61b0ccd96e8ba7c2d0d9b323294fdb13c34fe78`）；本地原始目录 `qin2pro-local/E-069/logs/key_inventory.txt`；键码定义见 `qin2pro-kernel-tree/include/uapi/linux/input-event-codes.h`。
 - 反证/局限：未按任何实体键，未采集 EV_KEY 事件，不能证明物理事件到达用户态；未测长按/组合键/电源唤醒/TWRP 与 Android 的不同语义；未分析 SPRD `sysdump` handler 行为。
 - 影响范围：P4 硬件按键；下一步需一次人工按键 + `getevent -lt /dev/input/event1` 采集；H-076 待验证。

## C-137 [OBSERVED（E-070 只读盘点）] E-056 TWRP 下 WCN 用户态接口未出现，DT/平台驱动节点存在，vendor 存有 matching vermagic 的 WCN 模块
 - 主张：E-056 TWRP 运行时 `/sys/class/net` 无 wlan0（仅 dummy0/ip6_vti0/ip6tnl0/ip_vti0/lo/seth_lte0..7/sit0），`/sys/bus/sdio/devices` 为空，`/proc/modules` 为空，`/sys/class/rfkill` 为空。平台侧：`sprd-wlan`（compatible `sprd,sp9863a`）、`wcn_bt`、`wcn_fm`（`sprd,wcn_internal_chip`）均为 NO_DRIVER；`wcn_wifi_cmd/data0/data1` 绑定 `swcnblk`；`88000000.cpwcn_btwf` 绑定 `wcn_integrate_platform`；`20400000.sdio` 绑定 `sprd_sdhcr11`；`sipc@88180000` 绑定 `sipc`。runtime DTS `dev_runtime.dts` 中 cpwcn_btwf（`sprd,integrate_marlin`, 0x88000000/0x180000, wcnmodem 0x178000）、swcnblk channels 7/8/9、ttyBT ch4、fm、sprd-wlan 节点存在。只读 `/vendor/lib/modules/`（TWRP `/tmp/vendor` 挂载 mmcblk0p32 ro）含 `sprdwl_ng.ko`、`sprdbt_tty.ko`、`sprd_fm.ko` 等 8 个模块；三 WCN 模块 ELF64 AArch64，vermagic `4.4.147 SMP preempt mod_unload modversions aarch64`，license GPL。
 - 证据：`research/NOTES-071.md`（sha256 见提交）；`research/evidence/2026-12-24/e070_wcn_abi_inventory.txt`、`e070_device_wcn_survey.txt`、`e070_ko_inspect.txt`；本地私有模块目录 `qin2pro-local/E-070/vendor-modules/`（不入库）；sha256: sprdwl_ng.ko `b4e2c86c7bbdc717c83fddc627898598782b97e85ec34994c8805fce80e8c3f7`、sprdbt_tty.ko `8e1bc5db1712b14639a216071ddea76faeaf3498828b9eab09dae24b914fd55a`、sprd_fm.ko `354201f4338f80b2636f580dc70aee880b54b044290063d22d5492f51cc5e06a`。
 - 反证/局限：未在 E-056 上加载模块或启动 wlan0；无法由 TWRP 盘点推断 Android 下 WCN HAL/服务状态；未读取 wcnmodem 固件内容。
 - 影响范围：P4 Wi-Fi/蓝牙/FM；下一步为模块加载/ABI 兼容或自研驱动。

## C-138 [INFERRED（E-070 静态 CRC/配置/镜像核对）] E-056 因 CONFIG_MODVERSIONS CRC 与 stock vendor 模块不一致，不能直接加载这些模块；差异不在已记录的 config 差异
 - 主张：E-056 Module.symvers（8,272 entries，module_layout CRC `0xe76c9f7d`）与三个 vendor 模块的 `__versions` 对比：sprdwl_ng 164 versions / 0 missing / 82 mismatch；sprdbt_tty 70 / 0 / 40；sprd_fm 55 / 0 / 24。典型 mismatch 含 module_layout（vendor `0xbcfc8bf4`）、kmalloc_caches、mutex_lock/unlock、wakeup_source_add/prepare、__pm_stay_awake/relax/wakeup_event、tty_*、cfg80211_*、register_netdevice 等；所有导入符号名在 E-056 symvers 存在。stock #2 Image（d8fd3603…）含三者全部 CRC（164/164、70/70、55/55），E-056 Image（249b9929…）仅含 82/164、30/70、31/55。E-056 与 stock 的 config key 差异 27 个，均不涉及 WCN/module/modversions/lock 配置；两侧 CONFIG_MODVERSIONS=y、MODULE_UNLOAD=y、SMP=y、PREEMPT=y、SLUB=y、TRACEPOINTS=y、FTRACE=y、KALLSYMS=y 等一致。
 - 证据：`research/NOTES-071.md`；`research/evidence/2026-12-24/e070_ko_crc_check.txt`、`e070_ko_crc_image_presence.txt`、`e070_crc_image_scan.txt`、`e070_cfg_diff_e056_vs_stock.txt`、`e070_check_ko_crc.py.txt`；stock #2 运行加载证据 `research/evidence/2026-12-19/device_modules.txt`（sprdwl_ng/sprd_fm/sprdbt_tty Live）。
 - 反证/局限：未实际在 E-056 上 insmod 验证内核拒绝消息（仅静态；本轮禁写/不冒险）；CRC 字节存在性为 4 字节概率性证据，已与 .mod.c 路径字符串、vermagic 和 stock /proc/modules 交叉支持；CRC 差异来自 Hadenix 源码树哪些 struct/头文件差异尚未逐项定位；未运行 Android HAL 验证。
 - 影响范围：P4 WCN 模块路线；不得 force-load 或关闭 modversions；后续需 ABI 对齐源码树或基于 E-056 自建驱动/模块。

## C-139 [OBSERVED（E-071 只读接口盘点）] E-056 TWRP 已注册相机 misc 字符设备与平台驱动绑定；无 V4L2 节点与 CONFIG_MEDIA_SUPPORT 关闭一致
 - 主张：E-056 自研 4.4.147 recovery 内核下，`/sys/class/misc` 存在 `sprd_image`(10:53)、`sprd_cpp`(10:54)、`sprd_sensor`(10:55)、`sprd_jpg`(10:56)、`sprd_vsp`(10:58)、`ion`(10:61)；平台 `60a00000.dcam -> sprd_image`、`62300000.jpeg-codec -> sprd_jpg`、`62400000.cpp -> sprd_cpp`、`62200000.video-codec -> sprd_vsp`，`60a00000.iommu`/`60b00000.iommu`/`62201000.iommu`/`62300000.iommu`/`62400000.iommu`/`63000000.iommu -> sprd_iommu_drv`；i2c `0-0020 sensor-main`、`1-0020 sensor-sub`、`1-002a sensor-sub2`、`1-006c sensor-main2` 分别绑定 `sensor_main`/`sensor_sub`/`sensor_sub2`/`sensor_main2`。设备无 `/sys/class/video4linux`、`/dev/video*`、`/dev/media*`；`/proc/config.gz` 中 `# CONFIG_MEDIA_SUPPORT is not set`、`CONFIG_SPRD_CAMERA=y`、`CONFIG_SPRD_CAMERA_DCAM_IF_R5P0_ISP_R6P12=y`、`CONFIG_SPRD_CAMERA_CPP_LITE_R4P0=y`、`CONFIG_SPRD_JPG=y`、`CONFIG_SPRD_VSP=y`、`CONFIG_ION=y`、`CONFIG_SPRD_IOMMU=y`。`60b00000.isp` 与 `60c/d/e.csi` 无独立平台 driver；源码显示 ISP 由 `cam_core.c:411` 内部初始化、CSI 由 `sprd_sensor_core.c:714` 调用，不能仅据此判缺陷。
 - 证据：`research/NOTES-072.md`（6,274 B，sha256 `867d5522413c7cb307ddd8b98c7f6996efcf4ca82df418a1527c2eecc6de5d35`）；`research/evidence/2026-12-24/e071_camera_modem_inventory.txt`（4,622 B，sha256 `be7c221f37d793f32889f978ce52452f1aa573eb7674f518a3cb36a7a7bf3b8a`）、原始 `e071_device_cam_modem_survey.txt`（27,512 B，sha256 `352cfc9a9df5b06e8cba20d5f0d4c19d1be723f0114d602b295e8e994996ff7a`）、`e071_device_cam_modem_focus.txt`、`e071_device_cam_modem_extra.txt`、`e071_config_excerpt.txt`（251 B，sha256 `3de4927d140b931f0ed4321431655e5cffaeb654581f899924dfa0d669a53bba`）；源码入口 `qin2pro-kernel-tree/drivers/misc/sprd_camera/dcam_if_r5p0_isp_r6p12/src/cam_core.c:48,411,909,1006`、`sensor/sprd_sensor_core.c:714-715`、`sensor/sprd_sensor_drv.c:283-298`、`cpp/lite_r4p0/cpp_core.c:49,1069-1072`、`sprd_jpg/sprd_jpg.c:322,378`、`sprd_vsp/sprd_vsp.c:962`。
 - 反证/局限：未打开相机设备、未执行 ioctl、未取帧、未验证 sensor 型号/供电时序/ISP 管线；驱动绑定与节点存在不等同于功能；`camera.sp9863a.so` 仅记录存在/哈希（本地私有，860,364 B，sha256 `d7252c8fc722bea0b6c463341895263c1166735962080542ef4072651aed2d14`）。
 - 影响范围：P4 相机；下一步在正常 Android GSI 下验证 camera HAL 与实际取帧，并分析 vendor HAL 的 sensor 识别配置。

## C-140 [OBSERVED（E-071 只读接口盘点）] E-056 TWRP 的 modem/SIPC 平台驱动与 lte/wcn 通道接口已注册，seth_lte 接口存在但未启用
 - 主张：E-056 TWRP 下平台 `sipc@0xd000`、`sipc@87800000`、`sipc@88180000`、`sipc@8841b000 -> sipc`，`1000c000.modem-dbg-log -> modem-dbg-log`；`/dev/sctl_pm`(243:0)、`/dev/sdiag_lte`(241:0)、`/dev/slog_lte`(237:0)、`/dev/slog_gnss`、`/dev/gnss_common_ctl`、`/dev/gnss_dbg`、`/dev/spipe_lte0..14`(242:0..14)、`/dev/spipe_wcn0..15`(239:0..15)、`/dev/spipe_pm0..1`、`/dev/stty_lte0..31`(240)、`/dev/sttygnss0`(238) 存在；`/sys/class/net` 有 `seth_lte0..7`，抽查 seth_lte0/seth_lte1 为 `operstate=down`、`flags=0x0`、`type=530`。`/proc/interrupts` 无 sipc 行；当前 dmesg 环形缓冲已覆盖 probe 行，不能作为否定证据。
 - 证据：`research/NOTES-072.md`、`research/evidence/2026-12-24/e071_camera_modem_inventory.txt`、`e071_device_cam_modem_survey.txt`、`e071_device_cam_modem_focus.txt`、`e071_device_cam_modem_extra.txt`；源码 `qin2pro-kernel-tree/drivers/staging/sprd/modem/sipc/sipc.c:490-491,608`。
 - 反证/局限：未打开 SIPC pipe、未加载/启动 modem 固件、未验证 SIM/驻网/通话/数据/GNSS；TWRP 无 RIL，不能由此推断 Android 数据通路；未在 stock Android 对照。
 - 影响范围：P4 modem/SIPC；下一步在正常 Android GSI 做 RIL/驻网/数据只读验证。

## C-141 [OBSERVED（E-072 构建 + 静态 CRC）] 用 stock #2 提取 config 重建（为链接加 AW87339=y）不能使 vendor WCN 模块 modversions CRC 匹配；config 差异不是 CRC 不匹配的原因
 - 主张：E-072 用设备 stock #2 提取配置（108,482 B，sha256 `d5cd8a5c…`）+ 链接必需的 `CONFIG_SND_SOC_AW87339=y`（`stock_with_aw.config` sha256 `f99421d7…`，`resolved.config` sha256 `ca850290…`）在源树 `src-e056` + GCC 4.9 下成功构建 Image 17,098,208 B（sha256 `3606f681…`）与 Module.symvers（449,079 B，sha256 `7ab9b901…`，8,270 entries）。E-056 Module.symvers（8,272 entries）与 E-072 共有 8,270 个符号且 crc_diff 0，`module_layout` 两侧均 `0xe76c9f7d`；对 vendor 模块的 mismatch 数完全相同（sprd_fm 24/55、sprdbt_tty 40/70、sprdwl_ng 82/164，missing 均 0）。首次构建仅 stock 配置时链接失败于 `aw87339_audio_off_receiver`/`aw87339_audio_drcv_receiver`（`sprd-asoc-card-utils-hook.c:260,272`），原因是 stock config 无 AW87339 补丁符号。
 - 证据：`research/NOTES-073.md`（5,826 B，sha256 `b59811b3…`）；`research/evidence/2026-12-24/e072_stockcfg_crc_compare.txt`（2,511 B，sha256 `becc7b89…`）；本地 `qin2pro-local/E-072/crc_compare.txt`（2,424 B，sha256 `e4ff354c…`）、`build.log`（`a41fed19…`）、`E-072/Image`、`E-072/Module.symvers`；对比脚本 `qin2pro-local/work/e072_crc_compare.py`。
 - 反证/局限：仅改 config，未定位源码树中造成 CRC 差异的具体头文件/struct；未在设备上 insmod vendor 模块（不用 force-load、不关 modversions）；E-072 配置是 stock config + AW87339=y，并非逐字节 stock；编译器版本字符串两侧均 GCC 4.9.x 20150123 prerelease 系，具体工具链构建差异未完全排除。
 - 影响范围：P4 WCN 模块路线；放弃『用 stock config 对齐 vendor CRC』路线，转向公开 sprdwl_ng 源码自建 out-of-tree 模块（E-073）。

## C-142 [OBSERVED/CONFIRMED 运行（E-073 TWRP）] 公开 sprdwl_ng 源码自建的 out-of-tree 模块可在 E-056 TWRP 加载并启动 WCN 固件，注册 wlan0/phy3，完成 ifconfig up/down 与 2.4GHz 扫描
 - 主张：以 KGVHub/sprdwl_ng main（归档 90,833 B，sha256 `6de7ffa4…`；上游自述来自 `kanadenadi/android_kernel_sprd_sc9832e` 的 `drivers/misc/sprdwcn_bsp/sc2332` Marlin2 SIPC 驱动）在 VM 上针对 E-056 构建出 `sprdwl_ng.ko` 4,502,840 B（sha256 `143276d3…`）。在 E-056 TWRP 上先只读挂载 `/vendor`（`connectivity_configure.ini` 7,481 B，conf_version=3；`connectivity_calibration.ini` 13,530 B），并在首次 CP 断言后用 `echo rebootwcn > /proc/mdbg/at_cmd` 清 carddump 状态，再 `insmod` rc=0：dmesg 出现 BTWF magic 序列完成、`WCN: finish OK!`、`after start2 ... WIFI:4`、`WIFI_CMD_GET_INFO` chip_model 0x2332 / chip_ver 0x1050000 / fw_ver 28887 / fw_capa 0x1ffe、`WIFI_CMD_OPEN` 响应、`iface 'wlan0' ... type 2 added`；出现 `/sys/class/net/wlan0` 与 `/sys/class/ieee80211/phy3`，sprd-wlan 平台驱动绑定，lsmod `sprdwl_ng 155648 0`，rfkill0 phy3 state=1。`ifconfig wlan0 up` rc=0，2 s 后 UP/BROADCAST/RUNNING/MULTICAST，控制命令 MULTICAST_FILTER/POWER_SAVE/NOTIFY_IP_ACQUIRED 均有响应，`ifconfig wlan0 down` rc=0。自建静态 iw 6.9（1,788,720 B，sha256 `51a156c3…`）显示 phy3/wlan0 与 2.4GHz 能力；`iw dev wlan0 scan` 合并命令因 iw 6.9 `handle_scan_combined` 的事件监听 race（源码自带警告注释）阻塞，而拆分 `scan trigger` rc=0 后 `scan dump` rc=0、36,716 B、解析 21 个 BSS（固件日志 `sprdwl_event_scan_done got 34 BSSes`，0.78 s 内完成）。
 - 证据：`research/NOTES-074.md`（8,140 B，sha256 `788df60a…`）；`research/evidence/2026-12-24/e073_wcn_selftest.txt`（5,390 B，sha256 `8ed8cf05…`）；本地原始日志 `qin2pro-local/E-073/logs/runtime1_wnclog.txt`（`eb08ba38…`）、`runtime3_full.txt`（`6b934d58…`）、`runtime4_reset_insmod.txt`（`10f5cb2a…`）、`runtime4_after_state.txt`（`17ba5741…`）、`runtime4_ifconfig_updown.txt`（`7dc457ed…`）、`iw_dev.txt`（`cbe6aa75…`）、`iw_trigger_diag.txt`（`8c9fef77…`）；构建 `E-073/build-attempt1.log`（`5a62cb98…`）。原始 BSS 列表含 SSID/BSSID/MAC，仅本地保留不入库；公开证据仅记数量。
 - 反证/局限：仅 E-056 TWRP recovery 环境、/vendor 为手动只读挂载；未测关联/认证/DHCP/数据吞吐/AP 模式/5GHz/suspend-resume/Android HAL/wpa_supplicant/BT/FM；iw 合并 scan 阻塞的 race 解释有 iw 源码支持但未抓包验证；raw `iw_dump2.txt` 未入库；未证明模块随 Android 启动自动加载或与 vendor HAL 的完整兼容。
 - 影响范围：P4 Wi-Fi；自建 out-of-tree sprdwl_ng 已打通 recovery 下 probe/控制/扫描；下一步在 Android GSI 或自研 boot 下验证 wpa_supplicant/HAL、关联与数据面，并测 BT/FM。


## C-143 [OBSERVED（E-074 TWRP pm_test）] E-056 TWRP 的 pm_test devices 分级挂起完成并自动恢复；pm_test platform 后 ADB offline、USB bulk 不响应，需人工重启
 - 主张：2026-12-24 04:09–04:28 UTC+0800 在 E-056 TWRP（4.4.147 #1 SMP PREEMPT 2026-12-23 06:00:00 UTC aarch64）上，先 `echo devices > /sys/power/pm_test; echo mem > /sys/power/state`：dmesg 记录 `[34872.455527] PM: suspend entry 2026-12-23 20:09:51.006532327 UTC`、`[34872.897347] PM: suspend of devices complete after 430.264 msecs`、`[34872.897352] suspend debug: Waiting for 5 second(s).`、`[34877.930436] PM: resume of devices complete after 32.643 msecs`、`[34877.933400] PM: suspend exit 2026-12-23 20:09:56.484418477 UTC`；WCN/sprd_codec/cpufreq/thermal/SensorHub 回调配对；ADB 在测试期间断开后重连成功（transport_id=4）。随后 `echo platform > /sys/power/pm_test; echo mem > /sys/power/state`：写 mem 后 adb shell 超时 rc=255（输出 0 B），8 s 后重连 `device offline`；`adb devices -l` 为 `qin2pro offline transport_id:5`，多次 reconnect/kill-server/start-server 仍 offline。主机 Windows PnP Android ADB Interface 仍 present（USB\VID_18D1&PID_4EE7\QIN2PRO，Status OK），pyusb GET_DESCRIPTOR 在 d.reset() 前后均成功（18 B `1201000200000040d118e74e040401020301`），但 raw ADB CNXN bulk OUT 0x01 写超时 `USBTimeoutError: [Errno 10060] Operation timed out`。无法采到 platform 测试后的 dmesg，pm_test 未能 shell 复位；需长按电源键强制重启。
 - 证据：`research/NOTES-075.md`；`research/evidence/2026-12-24/e074_pmtest_devices_platform.txt`；本地 `qin2pro-local/E-074/logs/pm_grep.txt`（2,299 B，sha256 `fb1710d5f8a9bc4392b83e93656faf51f2d013c9b6900e0f803f75ed6d9761b2`）、`pmtest_devices_dmesg.txt`（3,977 B，sha256 `b0ec6215…`）、`pre.txt`（506 B，`9f5a0d81…`）；源码 `qin2pro-kernel-tree/kernel/power/suspend.c:251,257-268,368-369,418-430`。
 - 反证/局限：仅 TWRP recovery 环境、实验前未刷写/未重启；未取得 platform 测试后的内核日志，不能区分 platform/noirq resume 失败、USB gadget 未恢复或 adbd 停止；pm_test devices 只覆盖设备回调，不等于平台低功耗/deep sleep；每次测试前需重启恢复以避免残留状态。
 - 影响范围：P4 电源管理/suspend-resume；设备恢复后先确认 /sys/power/pm_test=none 与分区哈希未变，再继续安全的 suspend 调查（查 USB gadget/平台 noirq resume/串口）；不能把 pm_test devices PASS 当完整 suspend 验证。
## C-144 [OBSERVED（E-075 离线产物，NOT_RUN）] 已准备与 E-056 仅 cmdline 不同的 signed recovery 调试镜像（no_console_suspend initcall_debug）
 - 主张：用 E-056 signed recovery 作 template（sha256 `bd31e489…`，41,943,040 B，kernel `249b9929…`、ramdisk `aa93ef94…`、recovery_dtbo `67523e7b…` 均不变），以 `pack_bootimg_qin_full.py --append-cmdline 'no_console_suspend initcall_debug'` 生成 unsigned 41,943,040 B（sha256 `bc273ad7…`，new_end 31,225,856，header_diff_offsets 仅 121..154），同 sign.pem/salt 1.3.0 add_hash_footer 签出 `qin2pro-local/E-075/recovery/debug-recovery-signed.img`（41,943,040 B，sha256 `836f636f…`），verify_image RC=0。两镜像 payload 前 31,225,856 B 仅 34 字节不同（cmdline 偏移 121..154）。另确认运行时可写 `/sys/module/printk/parameters/console_suspend`（0644）与 `/sys/power/pm_print_times`（PM_SLEEP_DEBUG=y），可免刷机打开同类诊断。
 - 证据：`research/NOTES-076.md`（6,900 B，sha256 `3e3f26f3…`）；`research/evidence/2026-12-24/e075_debug_recovery_prep.txt`（3,762 B，sha256 `2933bdd0…`）；本地 `qin2pro-local/E-075/logs/{pack.log,sign.log,verify.log}`；源码 `qin2pro-kernel-tree/kernel/printk/printk.c:2137-2147`、`kernel/power/main.c:245-281,666`、`drivers/base/power/main.c:194-220,388-396`、`kernel/power/suspend.c:449,470`。
 - 反证/局限：本轮未刷写、未启动（NOT_RUN）；runtime sysfs 写权限/路径在设备上未验证；pstore console 仅 32 KB，重启后 boot 日志可能覆盖挂死前尾部。
 - 影响范围：E-074/H-081 platform/noirq suspend-resume 取证；恢复设备后优先 clean E-056 + 运行时开关 + marker，必要时才刷本镜像。

## C-145 [OBSERVED（E-076 静态反汇编对比）] E-056 与设备原厂 #2 的 PM noirq 核心函数及 SPRD I2C PM 回调指令逻辑一致
 - 主张：对设备原厂 #2 vmlinux（`b8b9762d…`）与 E-056 Image（`249b9929…`）归一化反汇编：sprd_i2c_suspend_noirq 5/5 指令 ratio 1.000、sprd_i2c_resume_noirq 5/5 1.000、sprd_i2c_runtime_suspend 13/13 1.000、sprd_i2c_runtime_resume 61/61 1.000；pm_runtime_force_suspend 59/59 0.966、pm_runtime_force_resume 66/66 0.955、dpm_suspend_noirq 235/235 0.872、dpm_resume_noirq 220/220 0.895，差异仅结构体偏移/rodata/字符串/符号后缀，控制流一致。源码树 SPRD/ARM64 的 suspend_noirq 回调仅 genpd（domain.c）与 i2c-sprd-v2；运行时 DTS 有 7 个 r8p0-i2c + 1 个 r9p0-i2c，config I2C_SPRD_V2/V3=y、PM=y；E-056 未启用 SPI_SPIDEV、vmlinux.nm 无 mir3da/stk3x3x 符号。
 - 证据：`research/NOTES-077.md`（5,273 B，sha256 `d03a7a8b…`）；`research/evidence/2026-12-24/e076_pm_noirq_static.txt`（3,330 B，sha256 `0fb2e361…`）与 `e076_pm_noirq_disasm_diff.txt`（5,087 B，sha256 `e47b362e…`）；本地 `qin2pro-local/E-076/logs/pm_noirq_disasm_diff.txt`；源码 `qin2pro-kernel-tree/drivers/i2c/busses/i2c-sprd-v2.c:632-652`、`drivers/base/power/domain.c`。
 - 反证/局限：未抓到 i2c_lock_adapter 锁持有/等待现场；static 一致性不排除运行时跨模块/锁竞争；stock #2 同条件 platform 行为未实测。
 - 影响范围：P4 suspend/resume；支持 H-083（vendor 基线/环境共因），但根因仍 INCONCLUSIVE。

## C-146 [OBSERVED（E-078 静态构建/ABI）] 公开 marlin2 SIPC BT/FM 源针对 E-056 构建的模块与 E-056 Module.symvers 完全对齐
 - 主张：`KGVHub/sprd_wcn_sipc` @`9e96d9581881e6bcdbffc27f3076c83b58274ca6` 的 BT/FM 驱动以 E-056 配置/GCC 4.9 构建成功：`sprdbt_tty.ko` 736,848 B sha256 `6fbae4f7…`、`sprd_fm.ko` 658,984 B sha256 `df84fb7a…`；vermagic 均 `4.4.147 SMP preempt mod_unload modversions aarch64`，depends 空；对 E-056 `Module.symvers`（8,272 entries，`module_layout` 0xe76c9f7d）`sprdbt_tty` 70 versions 0 missing/0 mismatch、`sprd_fm` 55 versions 0 missing/0 mismatch；导入符号集与 vendor 模块一致（BT 69 undef 含 start_marlin/stop_marlin/wcn_get_aon_chip_id；FM 54 undef 含 start_marlin/stop_marlin）。
 - 证据：`research/NOTES-078.md`（6,735 B，sha256 `36e695d1…`）；`research/evidence/2026-12-24/e078_bt_fm_build.txt`（6,412 B，sha256 `066ce037…`）；本地 `qin2pro-local/E-078/{sprdbt_tty.ko,sprd_fm.ko,logs/}`；源码 `sprd_wcn_sipc` HEAD 9e96d958。
 - 反证/局限：未上机、未 insmod（设备 offline）；公开源可能为同代 sc9832e marlin2 通用层，probe 依赖 DT/固件/start_marlin；`CONFIG_BT` 未启用；静态对齐不保证运行成功。
 - 影响范围：P4 BT/FM；设备恢复后按 E-078 下一步尝试 insmod 并读 rfkill/ttyBT/fm/dmesg。

## C-147 [OBSERVED（E-079 静态核查）] 自建 BT/FM 模块 probe 所需 DT 属性与 E-056 平台依赖在静态层面齐备
 - 主张：`sprd_wcn_sipc` @9e96d958 的 BT `stty_parse_dt` 必需属性（`sprd,name`、`sprd,dst`、`sprd,channel`、`sprd,tx_bufid`、`sprd,rx_bufid`）与 FM `fm_parse_dt` 必需属性（`sprd,name`、`sprd,dst`、`sprd,tx_channel`、`sprd,rx_channel`、`sprd,tx_bufid`、`sprd,rx_bufid`）在运行时 DT 的 `wcn_bt`/`wcn_fm`（dev_runtime.dts:5878-5895）中全部存在；BT/FM probe 只调用 `sbuf_register_notifier`、`tty_register_driver`/`rfkill_register`/`misc_register`，不在 insmod 时调用 `start_marlin`（BT `rfkill.c:39-48` 的 set_block、FM open 才可能触发）；E-056 配置含 SC23XX=y、SC2342_INTEG=y、WCN_PLATFORM=y、WCN_SIPC=y、SPRD_SIPC_SWCNBLK=y，`start_marlin/stop_marlin/wcn_get_aon_chip_id` 符号存在（`wcn_integrate_boot.c:1025`）。
 - 证据：`research/NOTES-079.md`（5,322 B，sha256 `5322f8d5…`）；`research/evidence/2026-12-24/e079_bt_fm_script_static_review.txt`（4,301 B，sha256 `6f313f4c…`）；`scripts/e079_bt_fm_insmod_test.sh`（3,110 B，sha256 `40eaeb51…`，bash -n RC=0）；源码 `sprd_wcn_sipc/bluetooth/driver/tty-sipc/tty.c:495-655`、`rfkill.c:39-96`、`fm/driver/fm_sipc/fmdrv_ops.c:295-390`；DT `qin2pro-local/work/dts/dev_runtime.dts:5878-5895`。
 - 反证/局限：未实机 insmod（设备 offline）；`sbuf_register_notifier` 依赖 SIPC 运行时初始化；`stty_remove` 未调用 `rfkill_bluetooth_remove`，成功加载后不单独 rmmod sprdbt_tty，恢复 clean 状态以重启为主；FM 缺少 `sprd,lna_gpio`/`sprd,ana_inner` 时驱动忽略返回值、字段保持 0。
- 影响范围：P4 BT/FM；E-079 运行脚本已备，待设备恢复和 clean E-056 platform A/B 之后执行。

## C-148 [OBSERVED（E-080 离线准备，NOT_RUN）] 已准备仅 cmdline 不同的低 loglevel 诊断 recovery 与 E-080 运行时/pstore 脚本，并更正 noirq 候选
 - 主张：以 E-056 signed recovery（41,943,040 B，sha256 `bd31e489…`；kernel `249b9929…`、ramdisk `aa93ef94…`、dtbo `67523e7b…`）为模板，`pack_bootimg_qin_full.py --append-cmdline 'loglevel=0 no_console_suspend initcall_debug'` 生成 unsigned 41,943,040 B（sha256 `4034a1a0…`，new_end 31,225,856；payload 31,225,856 B sha256 `73ab86ae…`；头部仅偏移 121..165 共 45 B cmdline 不同），同 sign.pem/salt 1.3.0 签出 `qin2pro-local/E-080/recovery/diag-recovery-signed.img`（41,943,040 B，sha256 `f5501f04…`），verify_image RC=0。新增 `scripts/e080_platform_diag_pstore.sh`（2,917 B，sha256 `f589cc05…`）与 `scripts/e080_dump_pstore.sh`（754 B，sha256 `86d547e4…`），均 bash -n RC=0。源码确认运行时 `/sys/power/pm_print_times=1` 即走 pm_print_times_enabled 逐设备打印 calling/returned；`console_suspend` 运行时可写；noirq 候选更正为 genpd、i2c-sprd-v2 及 i2c-sprd-v3（v3 无 adapter 锁）。
 - 证据：`research/NOTES-080.md`（Round 62 补充后 sha256 `8c44119b…`；补充前 `75195552…`）；`research/evidence/2026-12-24/e080_diag_prep.txt`（sha256 `db927014…`）；本地 `qin2pro-local/E-080/{recovery,logs}/`；源码 `drivers/base/power/main.c:194-225,388-396,1331-1338`、`kernel/power/main.c:245-281,666`、`kernel/printk/printk.c:2137-2147`。
 - 反证/局限：本轮未刷写/未上机（NOT_RUN）；`loglevel=0` 不阻止 KERN_EMERG 级日志写 ramoops console，32 KB 缓冲仍有覆盖风险；TWRP init 静态不改 loglevel，但运行时 `/proc/sys/kernel/printk` 待上机确认。
 - 影响范围：E-074/H-081 platform/noirq suspend-resume 取证；设备恢复后先 clean E-056 runtime marker A/B，必要时刷 E-080 诊断镜像。

## C-149 [OBSERVED（init/disp 部分）；REFUTED（PMU syscon hwlock busy-wait 候选，E-081 更正）] E-056 TWRP init/init.rc 静态不重置 loglevel；disp_power_off runtime 多次成功；PMU APB syscon hwlock 候选已在 Round 64 更正
 - 主张：E-056 signed recovery ramdisk raw cpio 39,361,912 B 中的 init 2,146,648 B（sha256 `84c407b8…`）与 init.rc 3,152 B（sha256 `dc644a16…`）同 `qin2pro-local/E-052/ramdisk_orig` 完全一致；`init.rc:47-48` 只写 panic_on_oops/max_map_count，`:51` 挂 pstore，全部 `*.rc` 无 printk/klogd/dmesg/loglevel/console/sysctl 调节，init 字符串无 `/proc/sys/kernel/printk`/console_loglevel。`E-052/logs/dmesg_e052.txt:2323,2352-2357` 显示 `disp_power_off: disp power domain off` 在普通 runtime suspend 成功执行（E-046:1771、E-048:1770、E-057:1754、E-059 Android:2447 同），故 display genpd 的 `disp_power_off` 不是必然死锁。另 `dev_runtime.dts:163-169,844-854` PMU APB syscon 使用 `hwlocks=<2 1>`（sprd,hwspinlock-r3p0）；`drivers/mfd/syscon.c:54-60,116-128` 设置 `syscon_lock` 并调 `hwspin_lock_timeout_irqsave(...,~0U,...)` 且不检查返回；`regmap-mmio.c:238-239` fast_io=true → `regmap.c:553-556` spinlock；`hwspinlock_core.c:182-215` 循环 trylock、`sprd_hwspinlock.c:329-331` relax=`ndelay(10)`。若 noirq 期间 hwlock 1 被 remote CP/WCN 或其它上下文持有，disp_power_off 的 regmap_update_bits 可能在 IRQ disabled 下长时间 busy-wait（静态候选）。
 - 证据：`research/evidence/2026-12-24/e080_recovery_env_static.txt`；`research/NOTES-080.md` Round 62 补充；`dev_runtime.dts` 行号与 `qin2pro-local/E-052/logs/dmesg_e052.txt` 行号如上；`qin2pro-local/E-056/logs/resolved.config:3171,3176,3177`。
 - 反证/局限：全为静态/本地证据，未读设备运行时 `/proc/sys/kernel/printk`、hwlock 寄存器或争用现场；disp_power_off 普通 runtime 成功弱化 display genpd 必然挂死假设；hwlock 1 在 E-074 platform 测试时是否被持有 UNKNOWN。
 - 影响范围：P4 suspend/resume/H-081/H-085；设备恢复后先用 E-077/E-080 marker 与 pstore 判 START/RETURNED 及最后 `calling` 设备。
 - Round 64 更正（E-081，2026-12-24）：上述“PMU APB syscon hwlock 在 noirq busy-wait”候选被源码静态否证。`regmap.c:543-547` 复制 `hw_lock`，`:553-557` fast_io 用 spinlock；`regmap_update_bits`（`:2590-2601`）只取 `map->lock`，不调用 `map->hw_lock`；只有显式 `regmap_hwlock_write`（`:1544-1559`）和 `regmap_hwlock_update_bits`（`:2614-2634`）才取硬件锁。`disp_pm_domain_sharkl3.c:61-64` 使用普通 `regmap_update_bits`，不获取 syscon hwlock，故 hwlock busy-wait 不能解释 E-074 挂死。
 - 更正补充：树内确有显式 `regmap_hwlock_update_bits` 使用者（`sound/soc/sprd/include/sprd-audio.h:63,65,130,132`、`global_dsi.c:95,99`、`phy-sprd-sharkl3.c:179`、`phy-snps-usb2.c:80,84,124,134,138,142,147,151,178,182,186`、`sprd_ap_mult_thm.c:282,285`、`sprd_dma.c:254,256`），但不在 `disp_power_off` 或 enabled noirq 回调中；仅保留为未来 hwlock 争用的潜在检查项。
 - 更正后剩余可达 noirq 候选：5 个 active r8p0 `i2c-sprd-v2` adapter（`i2c_lock_adapter` rt_mutex）、1 个 r9p0 `i2c-sprd-v3`（无 adapter 锁）与唯一 display genpd（普通 regmap spinlock + mdelay(10)）；E-080 脚本 `scripts/e080_platform_diag_pstore.sh:42-45` 在 platform 测试前把 printk 设为 `7 4 1 7` 并设 `console_suspend=0`/`pm_print_times=1`，可让 `pr_info` PM 回调行进入 pstore。
 - 更正证据：`research/evidence/2026-12-24/e081_noirq_hwlock_correction.txt`；`research/NOTES-081.md`。

## C-150 [OBSERVED（静态；platform 测试增量面）] platform 测试新增的 PM 路径为 dpm_suspend_late（仅 genpd 壳）、dpm_suspend_noirq（suspend_device_irqs + 可达 noirq 回调）及 5 s 等待与逆序 resume
 - 主张：E-056 `suspend_enter` 中 TEST_PLATFORM 门在 `arch_suspend_disable_irqs()/syscore_suspend()` 之前；platform 比 devices 多 `dpm_suspend_late`、`dpm_suspend_noirq`、快照等待 5 s 与逆序 resume。E-056 在 late 阶段无启用的 SPRD 驱动回调（仅 genpd 壳）。静态可达 noirq 回调仍为 disp genpd、5 个 active r8p0 i2c-sprd-v2（adapter 锁）与 1 个 r9p0 i2c-sprd-v3（无 adapter 锁）。
 - 证据：`research/evidence/2026-12-24/e082_platform_test_scope_static.txt` 第 1 节；`qin2pro-kernel-tree/kernel/power/suspend.c:333-431`（:368 TEST_PLATFORM、:390-393 syscore）；`drivers/soc/sprd/pm.c:96-114`；`drivers/base/power/domain.c:765-776,1493-1496`；`drivers/base/power/generic_ops.c:88-94`；`drivers/base/power/main.c:1105-1154`；`kernel/irq/pm.c:71-136`。
 - 反证/局限：静态扫描，未在设备上执行新的 platform 测试；E-074 结果来自含 `sprdwl_ng.ko` 与 `/vendor` 的运行，存在混杂。
 - 影响范围：E-074/H-081 根因定位；恢复后 clean E-056 A/B 与 pstore 解释仍以实际测试为准。

## C-151 [INFERRED（待运行时验证）] E-074 platform 测试挂死期间 watchdog 仍被 CPU0 kthread 喂狗且未进入 syscore suspend，故不会自动复位
 - 主张：`sprd_wdt_sys.c` 的 sprd,sharkl2-wdt 使用 AP watchdog v2（irq 9s/rst 12s/feed 3s，dmesg 显示 probe OK）；feeder kthread 由 kthreadd 继承 PF_NOFREEZE、绑 CPU0、无 set_freezable，不被 freezer 冻结；platform 测试的 5 s 与返回门在 `arch_suspend_disable_irqs`/`syscore_suspend` 之前，CPU0 可调度、本地 IRQ 开，feeder 每 3 s 喂狗。因此挂死不会触发 watchdog reset，需人工长按电源。更正：watchdog 参数暴露于 `/sys/kernel/debug/sprd_wdt/info`（debugfs），不是 `/proc/sprd_wdt`；feed<=irq、reset<=chip 校验。
 - 证据：`research/evidence/2026-12-24/e082_platform_test_scope_static.txt` 第 2 节；`qin2pro-kernel-tree/drivers/watchdog/sprd_wdt_sys.c:115-120,137-147,189-193,282-314,336-375,436-474,487-518,616-621`；`kernel/kthread.c:508-518`；`kernel/fork.c:1398-1399`；`kernel/freezer.c:49`；`kernel/power/process.c:55-58`；`qin2pro-local/E-056/logs/dmesg_boot2_e056.txt:552-556`。
 - 反证/局限：未运行时读 `/sys/kernel/debug/sprd_wdt/info`、未观测 feeder 调度或 watchdog 寄存器；属源码静态推断。若实际 feeder 被停止或 IRQ 状态不同，结论需修正。
 - 影响范围：解释 E-074 需长按电源及为何不应期待自动 watchdog 复位；后续 suspend 测试需人工恢复。

## C-152 [OBSERVED（cmdline 与 printk 过滤源码）；INFERRED（pstore 保留）] 原厂 boot/recovery cmdline 为 loglevel=1，pstore console 受 console_loglevel 过滤，E-080 的 loglevel=0 镜像非首次 clean 运行必需
 - 主张：设备原厂 cmdline（`qin2pro-local/logs/device/cmdline`）含 `loglevel=1`；`kernel/printk/printk.c:1493,1022` 过滤 level>=console_loglevel 的 console 输出，pstore console 作为 console driver 注册（`fs/pstore/platform.c:378-417,509`）。`scripts/e080_platform_diag_pstore.sh:42-45` 在测试前写 console_suspend=0、pm_print_times=1、printk `7 4 1 7`，使 PM pr_info calling/returned 进入 pstore；Android 重启的 loglevel=1 应少写入 console 环。因此可先在 clean E-056 用该脚本 + 长按重启 + `capture-after-reboot-pstore.sh` 取最后 PM 回调；E-080 diag recovery（cmdline loglevel=0）作为 pstore 空/覆盖后的回退。
 - 证据：同上证据文件第 3-4 节；`qin2pro-kernel-tree/kernel/printk/printk.c:1493,1022`；`fs/pstore/platform.c:378-417,509`；`kernel/panic.c:144`；`fs/pstore/ram.c:300-308`；`scripts/e080_platform_diag_pstore.sh`；`qin2pro-local/logs/device/cmdline`。
 - 反证/局限：pstore 跨长按复位并在 Android 启动后仍保留，尚未实测；运行时 printk/pm_print_times/console_suspend 写入可写性未测；KERN_EMERG 级别日志仍可写入 32 KB console 环。
 - 影响范围：设备恢复后的捕获顺序；若 clean E-056 A/B 仍挂死，优先运行 e080 脚本，不必先刷 E-080 镜像。

## C-153 [OBSERVED（离线工具自检）] E-083 PM pstore/marker 解析器 9/9 单元测试通过；capture 脚本新增 /data/local/tmp marker 抓取
  - 主张：`scripts/e083_parse_pm_pstore.py`（10494 B，sha256 `fe46084b14c89b83acd0d70f26fa2c9de2e4f535fdeccf87881202b831b1760e`）从 console-ramoops + marker 判定 RETURNED / HANG_IN_CALLBACK / HANG_BEFORE_FIRST_CALLBACK / HANG_AFTER_TEST_WAIT_BEFORE_RESUME / UNKNOWN_DEBUG_DISABLED / NO_PM_EVIDENCE；`tests/test_e083_parse_pm_pstore.py`（4347 B，sha256 `0c26b923daf93056149a9c4aa5710c3582df155306c0d58fa5b563dee976c437`）9/9 通过（0.001 s）；`scripts/capture-after-reboot-pstore.sh`（3693 B，sha256 `c8f9bc30db6e81f827f36e183fc643539399e8a3e274e05e990cf1e7d85b18f0`，bash -n RC0）现在会把 `/data/local/tmp/{e074_resume_marker.txt,e077_platform_diag_marker.txt,e080_platform_diag.txt}` 及 `/data/local/tmp/e080_run/{console_suspend_before,pm_print_times_before,printk_before}.txt` 复制到采集目录。
  - 证据：`research/evidence/2026-12-24/e083_pm_pstore_parser_selftest.txt`；`research/NOTES-083.md`；本机 `python tests/test_e083_parse_pm_pstore.py` 输出 `Ran 9 tests in 0.001s — OK`。
  - 反证/局限：未在真实设备 pstore/marker 上运行；解析依赖 E-080/E-077 marker 固定格式和 PM `calling/returned` 行；pstore 32 KB 仍可能被覆盖，E-080/E-059 对照保留。
  - 影响范围：设备恢复后的 E-074/H-081/H-086 取证自动化；不改变设备状态或假设状态。

## C-154 [OBSERVED（离线源码核查与脚本校验）] E-084 诊断脚本按 ConfigFS/UDC（小写 `configured`）与 SysRq 路径校准，capture 脚本补齐 TWRP recovery 自动发现
  - 主张：E-056 内核启用 `CONFIG_USB_CONFIGFS=y`/`CONFIG_USB_F_FS=y`（`resolved.config:2705,2713,2724`）且无 legacy `android_usb`（`init.recovery.usb.rc:1-55`、`dmesg_boot2_e056.txt:1987,1994`）；UDC sysfs `/sys/class/udc/*/state` 输出 `usb_state_string()` 小写 `configured`（`drivers/usb/common/common.c:91`、`udc-core.c:646-654`）；`CONFIG_MAGIC_SYSRQ=y` 且 `write_sysrq_trigger()` 调 `__handle_sysrq(c, false)`（`drivers/tty/sysrq.c:1097`）。新增 `scripts/e084_platform_diag_selfheal.sh`（4087 B，sha256 `7d0031a835f719366233cf82f188b1ceb69131f76a9f59a6cc468405da18fe9e`，`bash -n` RC=0）兼容 E-083 解析器 marker，采集 `sprd_wdt/info`、ConfigFS `g1/UDC`、`sys.usb.*`、`adbd` PID、UDC `state`、`pm_genpd_summary` 与 `dmesg`，并提供默认关闭的可选 `AUTO_REBOOT_SYSRQ=1`；`scripts/capture-after-reboot-pstore.sh`（4154 B，sha256 `da3e09b47aa2e621e3d227ff103a4e3d8a8650083cd49819f230626b5d5c30f3`，`bash -n` RC=0）修复 recovery 自动发现并新增抓取 E-084 产物。
  - 证据：`research/evidence/2026-12-24/e084_platform_diag_selfheal_prep.txt`；`research/NOTES-084.md`；`python tests/test_e083_parse_pm_pstore.py` 9/9 通过。
  - 反证/局限：离线静态核查与语法校验，未上机运行（NOT_RUN）；若内核卡死在 noirq 回调内未返回，`AUTO_REBOOT_SYSRQ=1` 无法到达。
  - 影响范围：设备恢复后的 clean E-056 platform/noirq 诊断与自动采集；不改变设备状态。

## C-155 [OBSERVED（只读盘点）；UNKNOWN（三模块 ABI/使能来源）] GPU/指纹/ALS-PS 依赖 /vendor 预编译模块，基线树与 E-056 配置无对应源码，模块本体未在本地
  - 主张：设备 `/vendor/lib/modules` 含 `pvrsrvkm.ko` 27,806,168 B、`microarray_fp.ko` 472,000 B、`tcs3430.ko` 327,992 B，`/vendor/firmware` 含 `rgx.fw.signed.22.86.104.218` 1,363,968 B、`mafp.elf` 2,294,972 B、`faceid.elf` 74,696 B（`qin2pro-local/logs/device/vendor_modules`）；原厂 Android 9 运行时 `/proc/modules` 已加载 `pvrsrvkm`（refcount 48）、`microarray_fp`、`tcs3430`（`research/evidence/2026-12-19/device_modules.txt:5-8`）。运行时 DT 有 `gpu@60000000`（`sprd,rogue`，okay，phandle 0x186）、`fingerprint@0`（`microarray,afs121`，status=disabled）、`tcs3430@39`（`ams,tcs3430`，status=disabled）、`spi-ir`（`Silead,silead_fp`）；E-056 配置与基线树 `qin2pro-kernel-tree@02656cbf` 无 pvrsrvkm/rogue/microarray/tcs3430/silead 源码或配置项；E-059 stock #2 vmlinux.nm 无这些符号（全部在模块内）。本地仅 `qin2pro-local/E-070/vendor-modules/` 有 WCN 三件，三模块本体不在本地（find 0 命中、无 vendor.img、rescue zip 88 项无 vendor）。公开源：rogue 4.14/5.x `rgx_sprd` 存在（realme_C21Y-AndroidR、jingpad 等），microarray_fp 有 MTK 4.14 源，tcs3430 无公开 C 驱动源。
  - 证据：`research/evidence/2026-12-24/e085_gpu_fp_als_inventory.txt`；`research/NOTES-085.md`；`qin2pro-local/work/dts/dev_runtime.dts:77-81,525-539,633-640,1795-1805,2139-2156,4728-4736,6048,6153,6185,6321-6322`。
  - 反证/局限：三模块 vermagic/__versions/CRC 未核对（本体未在本地）；runtime DT 中 fingerprint/tcs3430 为 disabled 而原厂已加载，使能来源 UNKNOWN；公开 rogue 源为 4.14/5.x 代，与 4.4.147 兼容性未验证。
  - 影响范围：P4 GPU/指纹/ALS；设备恢复后先只读拉取三模块做与 E-070 同流程的 CRC/ABI 核对，再决定自建/移植/放弃路线。

## C-156 [OBSERVED（模块符号/快照静态）；UNKNOWN（实例化与使能来源）] microarray_fp 为 SPI+platform 驱动、tcs3430 为 i2c 驱动，但原厂运行时 sysfs 无对应实例，绑定/使能来源未解
  - 主张：Android 9 运行时 `/proc/kallsyms` 快照（`qin2pro-local/logs/device/kallsyms`，48,960 行，sha256 `e5a5bd99…`）含 `microarray_fp` 123 条、`tcs3430` 137 条模块符号。`microarray_fp` 有 `mas_plat_probe`/`mas_plat_remove`/`mas_finger_set_spi`/`ma_spi_change`/`mas_enable_spi_clock`/`mas_ioctl`/`mas_mmap`/`mas_work`/`mas_interrupt`（`kallsyms:39652-39767`），无 input 子系统符号；`tcs3430` 有 `tcs3430_probe`/`remove`/`suspend`/`resume`/`irq_handler`/`tcs3430_i2c_read.isra.9` 及 `als_*` sysfs 属性（`kallsyms:39510-39645`）。但运行时 `/sys/bus/i2c/devices` 无 `4-0039`（`sys_class:5-14`）、`/sys/bus/platform/drivers` 无 microarray/tcs3430/silead 驱动目录（仅 `pvrsrvkm`，`sys_class:63`），`input_devices` 无指纹设备；`getprop` 显示 `init.svc.vendor.fps_hal=running`、`vendor.face_hal=running`、`vendor.sensors-hal-1-0=running`、`init.svc.gpu=running`（`getprop:89,142,143,146,162`）；`interrupts` 无指纹/ALS 专属 IRQ 行；`dmesg` 仅 13157s 后、`pstore-console` 804 B、`pstore-pmsg` 0 命中。DT `fingerprint@0`（`microarray,afs121`）与 `tcs3430@39`（`ams,tcs3430`）在 runtime DT 中均 `status="disabled"`（`dev_runtime.dts:77-82,525-539`），`spi-ir`（`Silead,silead_fp`）无 status 但内核无 silead 符号且原厂未加载。
  - 证据：`research/evidence/2026-12-24/e086_fp_als_binding_static.txt`（5,910 B，sha256 `bab08ffb…`）；`research/NOTES-086.md`。
  - 反证/局限：快照 `sys_class` 仅 6 段可能不完整；快照为 Android 11 GSI + vendor 9 混合；无模块本体与 `/vendor/etc/init`；使能来源（模块 init 自建 platform/i2c 设备、init rc 操作、或其他注册名）未证实。
  - 影响范围：P4 指纹/ALS；设备恢复后只读拉取模块本体与 `/vendor/etc/init`、按 E-070 流程做 CRC/ABI 核对（H-087/H-088）。

## C-157 [OBSERVED（源码/配置静态复核）；INCONCLUSIVE（运行时挂点未判别）] E-056 platform/noirq 静态增量面收窄至 display genpd、I2C-clk 锁与 musb wakeup IRQ，watchdog feeder 不可冻结解释挂死不复位
  - 主张：核验 `qin2pro-kernel-tree @ 02656cbf` 与 `qin2pro-local/E-056/logs/resolved.config`（`CONFIG_SUSPEND=y:493`、`PM_SLEEP=y:497`、`PM=y:503`、`PM_GENERIC_DOMAINS=y:511`、`I2C_SPRD/V2/V3=y:1716-1718`、`HWSPINLOCK=y:3171`）：①`kernel/power/suspend.c:364,368,390,393,419` 确认 `TEST_PLATFORM` 门在 `arch_suspend_disable_irqs()/syscore_suspend()` 之前；②唯一 genpd `disp-power-domain@402b0058` 的 `disp_power_on/off`（`drivers/video/disp_pw_domain/disp_pm_domain_sharkl3.c:36,42,47,53,59,61,88-89,97-98,105`）仅 `mdelay(10)+regmap_update_bits`，`drivers/base/power/domain.c:30,77,82,132,584,596,785,799,807,818,840` 在 noirq 路径不取 `genpd->lock` 且无 `dev_ops`，`regmap-mmio.c:239`/`regmap.c:556` 用 spinlock 不取 syscon hwlock；③`musb_core.c:2236,2243` 将 USB IRQ 设为 wakeup 源，在 `kernel/irq/pm.c:74,78,134` 触发 `IRQD_WAKEUP_ARMED` 并执行 `synchronize_irq`（`kernel/irq/manage.c:98-113` 等待 hardirq 与 `threads_active` 清零）；④5×r8p0 `i2c-sprd-v2.c:591,632,636,640,643,647,651,654,663` 的 `suspend_noirq/resume_noirq` 取 `i2c_lock_adapter` 并经 `pm_runtime_force_suspend` 调 `clk_disable_unprepare`（`drivers/clk/clk.c:91-98,118` `prepare_lock` 仅同 owner 重入，否则 `mutex_lock`）；⑤`sprd_wdt_sys.c:115-118,336-350,352-376,401,616,623` 的 `sprd_wdt_feeder` 经 `kernel/kthread.c:518` 继承 `PF_NOFREEZE`、每 3 s 喂狗，解释 E-074 platform 挂死后不自动复位。
  - 证据：`research/evidence/2026-12-24/e087_platform_suspend_static_round73.txt`（5,056 B，sha256 `e98cec3a4543fdfbee8d7039ca3b046b9ed60331bd15b54507901b20e8e91827`）；`research/NOTES-087.md`（2,308 B，sha256 `2df344db2cd67bd71fcc2e987d2b401de89e62daf0a19f54c9a595b6353ef2c2`）。
  - 反证/局限：纯静态只读，无运行时 pstore/dmesg；无法在离线状态下区分 I2C/clk 锁争用、musb `synchronize_irq` 等待，或 suspend 已返回但 USB/adbd 未恢复。
  - 影响范围：P4 suspend-resume 故障定位（H-081/H-083/H-089）；设备恢复后按 `capture-after-reboot-pstore.sh` + `e083_parse_pm_pstore.py` → clean E-056 `e084_platform_diag_selfheal.sh` 顺序判别。

## C-158 [OBSERVED（源码静态）] sprd_wdt 无“停喂但保留 watchdog”接口（无法自动复位），saudio PF_NOFREEZE 线程约 1 Hz 刷日志；E-074 GET_DESCRIPTOR 成功 + bulk 超时与 noirq 挂死期间 wakeup IRQ 仍响应、用户态冻结相符
  - 主张：①`drivers/watchdog/sprd_wdt_sys.c:336-350,352-376` 的 `sprd_wdt_feeder` 为 kthread（PF_NOFREEZE，`kernel/kthread.c:518`），`wdt_enabled` 时每 `feed_period`=3 s 喂狗；`:419-465` debugfs `info` 写入 "irq reset feed chip en" 与 `:401`/`:378-400` module param `enabled` 在 en=0 时均置 `wdt_enabled=0` 并 `sprd_wdt_stop()`→`ap_wdt_stop`（`:180-187`）清 CNT_EN|RST_EN|INT_EN（硬件停止不复位）；`:419-465` 约束 `reset_time>chip_time`、`irq_time>reset_time`、`irq_time<feed_time`、`reset_time<feed_time` 返回 -1，不能令 feed_period > reset_timeout；`:488-506` syscore suspend/resume 在 TEST_PLATFORM 门（`suspend.c:368,390-393`）之后，platform 挂死不达 → 无自动复位手段；②`drivers/misc/sprd_audio/saudio/saudio.c:1449-1512,1650` 的 `saudio_ctrl_thread` 由 `kthread_create` 创建（PF_NOFREEZE），`:1237-1268` 循环 `sblock_receive` 失败后 `schedule_timeout_interruptible(1000ms)` + `pr_err`（`:1249-1250`）约 1 Hz 输出，冻结用户态后仍写 console；③`kernel/irq/pm.c:69-105` 对 wakeup-set IRQ（`musb_core.c:2243`）仅置 `IRQD_WAKEUP_ARMED` 不 disable，故 E-074 platform 后 `GET_DESCRIPTOR` 成功（内核 gadget 响应）而 ADB bulk 超时（adbd 已冻结）与 dpm_suspend_noirq/late 段挂死（或 suspend 返回但 adbd 未恢复）均相容。
  - 证据：`research/evidence/2026-12-24/e088_watchdog_autorecovery_saudio.txt`（4,757 B，sha256 `1fcd732cb6ab5efcde599d5daf52f32a869fc4d6548d5be4d8709e22665b10be`）；`research/NOTES-088.md`（2,267 B，sha256 `f49e7a3512a828cdd98c4f56d1c596b6947733a0ea75b604ed7029e7b435e21d`）。
  - 反证/局限：未实测 debugfs 写 en=0 的硬件效果；pstore console 32 KB 覆盖风险未实测；E-074 挂点仍未由运行时 pstore 判别。
  - 影响范围：P4 suspend-resume（H-081/H-089/H-090）；恢复后按 `capture-after-reboot-pstore.sh` + `e083_parse_pm_pstore.py` → clean E-056 `e084_platform_diag_selfheal.sh` 判别。

## C-159 [OBSERVED（源码/日志静态）] saudio/sblock 1 Hz 刷屏约 74 s 覆盖 32 KB ramoops console 环；snd_saudio_remove 的 kthread_stop 永久阻塞（禁止 sysfs unbind saudio）
  - 主张：①E-056 启动 dmesg（`qin2pro-local/E-056/logs/dmesg_boot2_e056.txt`）稳态 t>=2s 段 216 行 / 15,408 B / 35.0 s = 6.17 行/s、440.2 B/s，来自 `saudio.c:479` ETRACE、`saudio.c:1250/1290` pr_err 与 `sblock.c:770` `sblock_receive` pr_err（每线程 1 Hz × 2 线程 × 3 行）；ramoops console zone 0x8000=32,768 B（`dev_runtime.dts:5702`）→ 约 74 s 被覆盖；②`saudio.c:1666-1688` `snd_saudio_remove()` 调 `kthread_stop(saudio->thread_id)`，而 `saudio_ctrl_thread`（L1449-1512）调用的 `saudio_snd_wait_modem_restart()`（L1237-1268）为 `while(1)` 循环且不检查 `kthread_should_stop()` → `kthread_stop` 永不返回；③`include/linux/printk.h:284-292` + `# CONFIG_DYNAMIC_DEBUG is not set`（resolved.config:3737）→ `pr_debug` 为 no_printk。
  - 证据：`research/evidence/2026-12-24/e089_quiet_saudio_diag_recovery.txt`；`research/NOTES-089.md`。
  - 反证/局限：刷屏速率取自 E-056 启动日志，未在挂死现场实测；`snd_saudio_remove` 阻塞为静态推断（未执行 unbind）。
  - 影响范围：E-074 platform 挂死 pstore 取证（H-085/H-091）；禁止 sysfs unbind saudio；E-089 诊断内核以此为依据降级 4 处日志。

## C-160 [OBSERVED（离线构建/签名校验）] E-089 quiet-saudio 诊断 recovery 构建成功、配置与 E-056 完全一致、AVB 签名验证通过（未刷写）
  - 主张：在 VM los-b1 上以 `@02656cbf` + 11 个 E-056 补丁 + quiet-saudio.patch（`saudio.c:479,1250,1290`、`sblock.c:770` pr_err/ETRACE→pr_debug）构建：BUILD_RC=0、WARNINGS=0、ERRORS=0，resolved.config sha256 `affb55c49f262b6062b531710e3bc3deb03c5d0dc230e2aaf67e4ebe5ef887e9` 与 E-056 相同（config_vs_e056.diff 0 B）；Image 17,306,720 B sha256 `9207c36cba831b4e6eeca8d639859d8aefab7b263d552afd75a443b5df774be5`；用 E-056 signed recovery 模板 + `--append-cmdline 'loglevel=0 no_console_suspend initcall_debug'` 打包（ramdisk `aa93ef94…`、dtbo `67523e7b…` 保持），unsigned `cdb75f02…`、payload `0e079402…`、signed 41,943,040 B sha256 `dcebd70555bfafb02250eb13985cd548d7261395c3bd882a275dd54818e17ad4`，`verify_image` RC=0。
  - 证据：`research/evidence/2026-12-24/e089_quiet_saudio_diag_recovery.txt`（含全部产物哈希与日志 sha256）、`e089_quiet-saudio.patch.txt`；`research/NOTES-089.md`。
  - 反证/局限：未刷写、未运行；32 KB pstore 环仍可能被其它周期日志覆盖；进入 recovery 按键组合未验证。
  - 影响范围：E-089 诊断镜像（`qin2pro-local/E-089/recovery/diag-recovery-signed.img`）；设备恢复后先做 E-056 clean platform A/B，必要时再刷 E-089。


## C-161 [OBSERVED（E-056 启动 dmesg 离线统计）] console_loglevel=7 时残余周期打印（深睡检查 + 电池日志）仍会在约 80 s 内覆盖 32 KB ramoops console 环
  - 主张：在 E-056 启动 dmesg（`qin2pro-local/E-056/logs/dmesg_boot2_e056.txt`，2,858 行）中，`sprd_deep_print_thread`（`drivers/soc/sprd/pm-sharkl3.c:715-733`，`PM_PRINT_ENABLE :33`，`print_thread_interval=30 s`、`print_thread_enable` 默认 1 `:80`，debugfs `/sys/kernel/debug/power/print_thread_enable` 0644 `:748`）首轮 dump 112 行 / 7,320 B（`#####Enter Deepsleep  Condition Check!######` 块）另加 3 行 `PM: has wakeup events in progressing` / `active wakeup source: musb-sprd` / `pm_message_wakelock`；电池/充电日志 26 行 / 1,579 B 每 10 s（`sprd_battery.c:2434` `sprdbat_print_battery_log()`，`:2477-2479` `queue_delayed_work(system_power_efficient_wq, &battery_work, cycle*HZ)`；`:3522` `sprdbat_suspend` 只调 `sprdfgu_pm_op(1)` 不取消 work；`kernel/workqueue.c:5359-5360` `WQ_POWER_EFFICIENT` 非 freezable，对比 `:3403` `create_freezable_workqueue`）。⇒ 即使 E-089 静音 saudio/sblock，`console_loglevel=7` 下约 12 KB/30 s，32 KB ramoops console 环（`dev_runtime.dts:5702` pstore@877c0000 reg 0x877c0000 size 0x40000；record/console/pmsg 各 0x8000）约 80 s 被覆盖；运行时写 `print_thread_enable=0` 后仅约 4.7 KB/30 s（约 3.5 min）。
  - 证据：`research/evidence/2026-12-24/e090_pm_err_diag_prep.txt` §1；`research/NOTES-090.md`。
  - 反证/局限：统计来自一次启动 dmesg（t=30.301 首轮），挂死时实际速率未实测；未上机验证。
  - 影响范围：E-089/E-090 诊断策略与 pstore 取证窗口；不能用「静音 saudio」单独保证 PM 行长期留存。

## C-162 [OBSERVED（离线构建/签名/脚本校验）] E-090 PM-at-KERN_ERR 诊断 recovery 构建成功、AVB 验证通过、诊断脚本就绪（未刷写）
  - 主张：以 `@02656cbf` + 11 个 E-056 补丁 + quiet-saudio（`f74b293d7a3d3cd30f8349e32bbe16bba738fa9c455b0a4a828538649c3b7331`）+ pm-print-err（`a7b103f4456a73a5905f983a0f67f7d65978274a03a4f8e25bef0c4b1aa2183f`，`drivers/base/power/main.c:199,218,374` 与 `kernel/power/suspend.c:261,619` 由 `pr_info/KERN_INFO` 改 `pr_err/KERN_ERR`）构建：BUILD_RC=0、WARNINGS=0、ERRORS=0，`resolved.config` sha256 `affb55c49f262b6062b531710e3bc3deb03c5d0dc230e2aaf67e4ebe5ef887e9` 与 E-056 一致（config 差 0 行）；Image 17,306,720 B sha256 `792c2693af5adf5d6ccaccc68e69f6952ed6404b353845fbaeeeb13e74d1e421`。用 E-056 signed recovery（`bd31e489…`）模板 + `--append-cmdline 'loglevel=0 no_console_suspend initcall_debug'` 打包（ramdisk `aa93ef94…`、recovery_dtbo `67523e7b…` 保持，header 差异仅 121-165 与 576-595）：unsigned `2dc42f4ec703b981a3d5b851b9af0ee85ce98ac0dc957413b7fe259ca24caece`、payload 31,225,856 B `20a85a46…`、signed 41,943,040 B sha256 `5980ee2c2840bb2476830738c4e42756da27461a06fdd72b1e5523a4071cd558`，`avbtool verify_image` RC=0。诊断脚本 `scripts/e090_platform_diag_pstore_err.sh`（4,783 B sha256 `6001e479…`）设 `console_suspend=0`、`pm_print_times=1`、`print_thread_enable=0`、`printk 4 4 1 7` 后执行 platform/mem 并全部恢复；`scripts/capture-after-reboot-pstore.sh`（4,689 B sha256 `b32db20d…`）已能抓取 e090 marker 与 e090_run 前后文件。
  - 证据：`research/evidence/2026-12-24/e090_pm_err_diag_prep.txt` §2-§5；`research/NOTES-090.md`；本地 `qin2pro-local/E-090/{build,recovery,logs}`。
  - 反证/局限：未上机；`console_loglevel=4` 仍放行其它 KERN_ERR 打印；脚本与本内核均未在设备执行。

## C-163 [CONFIRMED（E-091 静态 + E-068 运行时）] 音频播放慢速（2.3–2.9k fps）根因是“AON DMA 无 period 中断 + 阻塞型 RW 客户端”，不是 48k 采样时钟/codec 缺陷；MMAP+NOIRQ 客户端实测 99.13% 实时
  - 主张：VBC 播放路径的 PCM 平台（sprd-pcm-audio）把全部 dma 通道绑定到无 `interrupts` 的 AON DMA，故 `sprd_pcm_dma_buf_done`/`snd_pcm_period_elapsed` 永不执行，period 唤醒不存在；传统阻塞 `SNDRV_PCM_IOCTL_WRITEI_FRAMES` 客户端（tinyplay 默认）只能靠外部读 `/proc/asound/.../status` 刷新 hw_ptr，因而被节流到约 2.3–2.9k fps（48k 的 4.8–6.1%）；改用 `PCM_MMAP|PCM_NOIRQ|PCM_MONOTONIC` 且不读 status 的客户端实测 write 4.034968 s 播完 4.000 s WAV（47,584 fps，99.13%），证明硬件 48k 通路本身正常。原厂 HAL 正是 flags 0xb 的 MMAP+NOIRQ 客户端（C-133）。
  - 证据：`research/NOTES-091.md`（4,878 B sha256 `c49fa92a5b6c7b0c7bb6d9a427fdb241a9d4a22e86d763ad1359d1c15d1bb693`）；`research/evidence/2026-12-24/e091_audio_period_wakeup_irq.txt`（6,499 B sha256 `3fc6ee6757554c7bc8434cb6bfe6e8b4dd266cb9d54e80b4998065b1fc259166`）；C-131（运行机制）、C-132（静态链）、C-133/C-134（原厂 HAL）、E-068（NOTES-069.md 与 `research/evidence/2026-12-23/e068_noirq_client.txt`）。
  - 反证/局限：4 s 单次播放、仅 TWRP 环境、无麦克风/人声学测量；未验证给 AON DMA 补 interrupts 的内核路线（AON DMA 的 GIC SPI 编号在本 BSP 全部 dtsi 中均未出现，属未知，禁止试刷）。
  - 影响范围：P4 音频验证方法（必须以 MMAP+NOIRQ 客户端或等价原厂 HAL 判定）；TEST-MATRIX 音频行；不再追查采样率/时钟/codec 配置。
  - 影响范围：E-090 镜像 `qin2pro-local/E-090/recovery/diag-recovery-signed.img`；设备恢复后的第三级对照（clean E-056 → 运行时诊断 → E-090 内核）。

## C-164 [OBSERVED（E-092 本地就绪核查）] 全部诊断/回退镜像、6 个现场脚本与 pstore 解析器在设备恢复前均完好且口径一致；E-090 相对 E-056 仅 kernel 单变量
  - 主张：①5 个 signed 镜像存在且哈希与记录一致：E-056 `bd31e489b3341414989464c9985c6280ba0c36f8cb4e62ee32456cb642b5f65f`、E-059 `00fe6cbfa7faf68f9dcd4d3634d3afc2e6a551cd1942de2c7e8ddd31dffe025f`、E-080 `f5501f04e95c03f58ff7bd889a6be0fcd73159dc23ef3bad14020f54dd8e045d`、E-089 `dcebd70555bfafb02250eb13985cd548d7261395c3bd882a275dd54818e17ad4`、E-090 `5980ee2c2840bb2476830738c4e42756da27461a06fdd72b1e5523a4071cd558`（unsigned 亦在位）；②`bash -n` 通过 capture-after-reboot-pstore.sh / e084_platform_diag_selfheal.sh / e090_platform_diag_pstore_err.sh / e080_platform_diag_pstore.sh / e077_platform_diag_marker.sh / e079_bt_fm_insmod_test.sh；③`tests/test_e083_parse_pm_pstore.py` 9/9 OK，且对合成截断日志判出 `verdict=HANG_IN_CALLBACK, candidate_device=63000000.dispc, calls=4 returns=3 pending=1`；④按 boot v1 头切片，E-056 与 E-090 的 kernel_size=17,306,720、ramdisk_size=13,908,243、recovery_dtbo_size=5,933 全同，内嵌 kernel 分别 `249b9929…` 与 `792c2693af5adf5d6ccaccc68e69f6952ed6404b353845fbaeeeb13e74d1e421`，ramdisk 段均 `a8de379d70e1c051c009d52878ea7b1a3a921c34b0eb1b287788a35117fec669`、dtbo 段均 `b0ea8a1f41b0d4bf…` ⇒ 单变量成立。⑤口径说明：pack 脚本打印的 `aa93ef94…`（ramdisk）/`67523e7b…`（dtbo）是对按页对齐楔形区取哈希，与 header 长度精确切片的 `a8de379d…`/`b0ea8a1f…` 不同，两者在 E-056 与 E-090 上各自稳定，可交叉校验（非漂移）。
  - 证据：`research/NOTES-092.md`（2,938 B sha256 `305328f5c4cb98f14dd5c50b9c890fc65890d262bf9006522b8aae7733c78338`）；`research/evidence/2026-12-24/e092_readiness_gate.txt`（5,974 B sha256 `8a428597a16cb285fb201d209caf3184b86c0ee70b716d67484a414154198346`）；校验脚本 `qin2pro-local/work/e092_verify_img.py`、`e092_verify2.py`，合成用例 `qin2pro-local/work/e092_synth_console.txt`。
  - 反证/局限：解析器功能测试为合成用例，真实 pstore 是否含 PM 行取决于 E-090 的 KERN_ERR+loglevel 与 ramoops 覆盖（C-161/H-092）；`e083_parse_pm_pstore.py` 无 `--help`，参数须按位置传入。
  - 影响范围：设备恢复后的执行 runbook（capture → e083 解析 → clean E-056 A/B → 必要时 E-090 → E-059 对照；回退恒为 E-056 signed）。

## C-165 [OBSERVED（E-093 离线构建实测）] 本树构建“等价可复现”而非逐字节可复现：同输入两次构建只差 __FILE__ 路径串与 20 字节 GNU build-id
  - 主张：在 VM los-b1 上以 `@02656cbf` + 11 个 E-056 补丁 + quiet-saudio（`f74b293d…`）+ pm-print-err（`a7b103f4…`）、defconfig sha256 `2c37de91291fe84e42e39f47e7b35be8a75fc727a7e479bc2803bc06aac9172d`、gcc 4.9.x 20150123、`KBUILD_BUILD_TIMESTAMP='2026-12-24 20:00:00 UTC'`/USER=builder/HOST=qin2pro-build/VERSION=1 做三次构建（E-090 历史 `792c2693…`、E-093 worktree src-e093 `e13d341c…`、E-093B 同路径 src-e090 `722d3ec4…`），均 17,306,720 B、BUILD_RC=0、WARNINGS=0、ERRORS=0、resolved.config `affb55c4…`、kernel-release `9dc2bc9a…`。分块比对：E-093 vs E-090 仅 3 个 1 MiB 块不同、区间内 70 字节/43 run，全部是 `/home/drq-b/projects/qin2pro/src-e090/...` ↔ `src-e093/...` 的 __FILE__ 字符串；E-093B vs E-090 仅 1 块、20 字节单 run（偏移 12,827,280），为 `.note.gnu.build-id`（GNU\0 + 20 字节 SHA1）；其余 17.3 MB 逐字节相同。
  - 证据：`research/evidence/2026-12-24/e093_build_reproducibility.txt`（5,915 B sha256 `b87dbcfb9f0fe94eb8386761eb3f6fea52c9fa32da7774f986348f2a554aeb37`）；`research/NOTES-093.md`（3,307 B sha256 `f4e3fa5eba6ecafa369e95315549b6f0eaaf95a2e0c8d37e38a468f82a8f2837`）；构建脚本 `qin2pro-local/work/e093_repro_build.sh`、`e093b_samepath_build.sh`；本地比对 `work/e093_chunks_local.py`、`e093_diff_region.py`、`e093_diff_blk.py`。
  - 反证/局限：未做第三次重复；未比对 vmlinux 本体（build-id 中间来源未定位）；未验证统一路径 + `--build-id=none` 能否达到 bit-for-bit（H-094）；VM 旧 out-e090 已清理，对照基准为本机 `qin2pro-local/E-090/build/Image`。
  - 影响范围：P5 交付说明（复现到等价镜像的步骤与差异清单）；不改变任何上机镜像哈希记录。
  - 运维教训：VM `/` 194G 曾被旧 out-e046..e090/out-e072-stockcfg/src-e089/e090 用满导致 objcopy `No space left on device`，清理后 28G 可用；defconfig 已固化到 `$ROOT/keep/`；每次构建前先 `df -h`。

## C-166 [OBSERVED（E-094 本地重放/归一化）] E-090 与 E-093B 的 Image 仅差 20 字节 .note.gnu.build-id；清零该 20 字节后两份 sha256 完全相同
  - 主张：把 E-090 Image（`792c2693…`）的 1 MiB 块 [12,582,912,13,631,488) 换成 E-093B 的同块（`qin2pro-local/work/e093b_blk.bin`）后 sha256 = `722d3ec42e2869e2934245fde37b500a068c177a229f7d610e6cf16f16f11519` = E-093B；该块内唯一差异在 12,827,280 起 20 字节（.note.gnu.build-id 的 SHA1）。对两份 Image 均把该 20 字节清零，sha256 同为 `746e9581af02dd36ff2cf64ebce3208e818afe94d21ae23b6c1751d87171ad48` → 统一 worktree 路径 + build-id 清零即得到逐字节一致的规范化 Image。
  - 证据：`research/evidence/2026-12-24/e094_buildid_canonical.txt`（1,964 B sha256 `61882ad890630a2bf9b566846019a83466c4301d9ace076408a7b6aab051a27c`）；`research/NOTES-094.md`（1,515 B sha256 `e8f1188f4d70acd6879cdd18c3876667fbf9b321e5d23eca9ee21a684585b3c9`）；脚本 `qin2pro-local/work/e094_canonical_hash.py`。
  - 反证/局限：未做 `--build-id=none` 的实际重编（H-094 仍为 HYPOTHESIS，部分支持）；清零用硬编码 offset，未通用化 ELF note 解析。
  - 影响范围：P5 复现口径（比较前清零 build-id 或用规范化哈希）；不改变上机镜像哈希。

## C-167 [CONFIRMED（E-095/E-095B 两次独立构建）] 同一 worktree 路径 + `LDFLAGS_BUILD_ID=` 关闭 build-id 后，两次构建的 Image 逐字节相同（bit-for-bit 可复现）
  - 主张：在 VM los-b1 以 src-e090（`@02656cbf` + 11 E-056 补丁 + quiet-saudio + pm-print-err；source.diff `3ebbd0d0…`）与固定 defconfig（`2c37de91…`）、gcc 4.9.x、`KBUILD_BUILD_TIMESTAMP=2026-12-24 20:00:00 UTC`、`LDFLAGS_BUILD_ID=` 构建两次（E-095 `out-e095/E-095`、E-095B `out-e095b/E-095B`）：Image 均 17,306,720 B、sha256 `17b6ad940381d92640594059ff05116d2254a8bd2661511e03d436c03dc8c25e`，Image.gz 均 `4a8f8df34eb6a2855e4a69f6d7fe2e9b6bd037066cb1300c2c312183172a1350`，BUILD_RC=0、0 warning/0 error、resolved.config `affb55c4…`、kernel-release `9dc2bc9a…`、CONFIG_DIFF_LINES=0。相对带 build-id 的 E-093B（`722d3ec4…`）：29 字节差、4 run —— 36 字节 note 区清零（12,827,264..12,827,299）、两处地址字节 0xa4→0x80（-0x24）、一处 section index 0x11→0x10。
  - 证据：`research/evidence/2026-12-24/e095_buildid_none_repro.txt`（3,693 B sha256 `7014350ddb65be44869c52aae332860d475125509535224694c7720042afe31f`）；`research/NOTES-095.md`（1,983 B sha256 `e94a112ef20e46e0b35ebbe0340956208e8d17e3db47ece9265581237a703b7b`）；脚本 `qin2pro-local/work/e095_build_remote.sh`、`e095b_build_remote.sh`。
  - 反证/局限：仅比 Image/Image.gz（未比 vmlinux/.debug）；两次构建非多次统计；E-095 布局与 E-056/E-090 略异（缺 build-id 节）且未签名，仅作可复现性验证，非上机镜像。
  - 影响范围：P5 可复现构建交付说明（两种口径：E-094 规范化哈希 / E-095 `LDFLAGS_BUILD_ID=`）；H-094 CONFIRMED。

## C-168 [OBSERVED（E-096 只读评估，2026-12-24 Round 82）] P5 集成交付门槛当前 NOT_MET：1 MET / 3 PARTIAL / 1 NOT_MET
  - 主张：对照 AGENTS.md §3 P5 五条：①最终固定 commit+配置重建 PARTIAL（@02656cbf + 11 补丁 + defconfig 2c37de91… 固定；E-095 两次 Image `17b6ad94…` 逐字节可复现，但源为 E-090 诊断树，未声明最终交付候选）；②去临时诊断+性能/温度/长期稳定性/多轮 suspend-resume NOT_MET（E-056 候选无诊断补丁，但稳定性/多轮挂起未测）；③功能矩阵 PARTIAL（`tests/TEST-MATRIX.md` 当前状态表 19 条数据行：16 含 PASS、2 含 FAIL、7 含 NOT_TESTED、0 BLOCKED，停在 E-074 未覆盖 E-075..E-095）；④交付文档 NOT_MET（全仓 grep 变更清单/安装前检查/回退说明/已知风险仅 AGENTS.md:135；变更清单/已知风险/安装前检查缺失，回退说明仅 HANDOFF 部分，研究交接文档已有）；⑤不升级大版本 MET（全程 4.4.147）。
  - 证据：`research/NOTES-096.md`；`research/evidence/2026-12-24/e096_p5_readiness_gate.txt`（4,331 B sha256 `3ab2c55f1d83c88c86b6800b580fcfbc066221866f92189ce92764f2cacbadfe`）；README 当前阶段表（Round 82）。
  - 反证/局限：仅仓库文档 grep 与矩阵行计数；未运行设备测试；P5 是流程门槛评估，不改变已有 P4 实测结论。
  - 影响范围：P5 缺口 G1..G6（最终候选声明与 bit-for-bit 重建、诊断路径登记、矩阵刷新、交付文档四件、多轮稳定性、P4 剩余项）；后续轮次按 G1..G4 离线补齐。

## C-169 [OBSERVED（E-097 VM 构建实测，2026-12-25 Round 83）] E-056 生产源加 `LDFLAGS_BUILD_ID=` 两次构建 Image 逐字节相同；默认构建与 E-056 Image 仅差 20 字节 build-id
  - 主张：在 VM los-b1 用 src-e056（@02656cbf + 11 E-056 补丁；source.diff `572189e9eeb874d8979e14a15a561c24e6258a8299b66c72798d7429756b4d50` = E-056 `out-e056/E-056/source.diff` 同值）与 defconfig `2c37de91291fe84e42e39f47e7b35be8a75fc727a7e479bc2803bc06aac9172d`、gcc 4.9.x、`KBUILD_BUILD_TIMESTAMP='2026-12-23 06:00:00 UTC'`/USER=builder/HOST=qin2pro-build/VERSION=1 构建三次：R1（默认）Image `998126d11ee3e45c229b5546a507d2cb7015940cbdc12eaf931e57862ec1604b` / Image.gz `e541333150dd8c9ad7d35f4b02467444d66cfb5a1e0186a53362953858ee6a42`，与 E-056 Image `249b9929…` 逐字节仅差 [12827280,12827300) 20 字节（`.note.gnu.build-id` SHA1）；R2/R3（`LDFLAGS_BUILD_ID=`）Image 均 `0cdfa3fb110e5514835f75f9124e70955becc0449fc52620072179ca403e8da1`、Image.gz 均 `feb81ff620b5f2019b51f3ffd0e98031e2c776656f1f107aff98d4c41e2e7101`，BUILD_RC=0、0 warning/0 error、resolved.config `affb55c4…`、kernel-release `9dc2bc9a…` → bit-for-bit 可复现。以 R2 Image 打包（template E-056 signed `bd31e489…`，new_end 31,225,856，cmdline 不变，ramdisk `aa93ef94…`/dtbo `67523e7b…` 保留）并签名得 `recovery-qin2pro-e097-signed.img` `56a63bd43627db360bf9c3f8b46eb97972b329178ea2fb74d28e26c94c78cfb3`（41,943,040 B，AVB verify RC=0；unsigned `17e25b83…`，pre-sign payload `56d33fa2…`，salt `c3e93496…`）。
  - 证据：`research/evidence/2026-12-24/e097_production_source_repro.txt`（4024 B sha256 `4af79f20e1c6c5879cf842aec24598555d61c61bacdce9a0e3e63a9d4d84d478`）；`research/NOTES-097.md`（sha256 `bf8bffce22001a95a384577687e0cdde87a895bba5a8fc8ce093714348843553`）；本地 `qin2pro-local/E-097/{logs,build,recovery}`；脚本 `qin2pro-local/work/e097_build_remote.sh`、`e097_pack_sign.sh`、`e097_cmp.py`。
  - 反证/局限：未比 vmlinux/.debug；R1 的 build-id 依赖构建路径，故 E-056 signed 的内嵌 `249b9929…` 不可逐位再生；最终候选 `56a63bd4…` 未刷写、未做 runtime。
  - 影响范围：P5 G1 完成（最终候选 Image `0cdfa3fb…` / signed recovery `56a63bd4…`）；H-095 CONFIRMED。
## C-170 [OBSERVED（E-098 只读采集，2026-12-25 Round 83 补充）] 设备从 E-074 platform 挂死后重启回 E-056 TWRP，且未留下新的 PM 挂死 pstore 记录
  - 主张：2026-12-25 01:04 `adb devices -l` 见 `qin2pro recovery`（transport 10342，uname `Linux localhost 4.4.147 #1 SMP PREEMPT 2026-12-23 06:00:00 UTC aarch64`）；分区 recovery `bd31e489…`、boot `e0a0a46c…`、vbmeta `b8e0bf43…` 未变，`/sys/power/pm_test`=[none]，printk `1 4 1 7`。pstore 仅三项：console-ramoops-0 433 B（当前启动尾部，`reboot: Restarting system with command 'recovery'` 等 5 行）、dmesg-ramoops-0 32,732 B（2026-12-22 13:22 旧 Oops#1：`sprd_battery_init+0x18/0x20`→`__platform_driver_register`→`driver_attach`→`bus_for_each_dev`，`Code: bad PC value`）、pmsg-ramoops-0 2,347 B；`/data/local/tmp` 下 e074/e077/e080/e084/e090 marker 均不存在。
  - 证据：`research/evidence/2026-12-24/e098_after_reboot_capture.txt`（sha256 `a025ad1281a99652a161da69225d22f9d6613f9291621c4f5e49105df54ea1bc`）；`research/NOTES-098.md`（sha256 `5e0656c435168113a09c6d301ab4283cc0317d63a0e888b97e13b1c4f3d4afbd`）；采集目录 `qin2pro-local/E-097/logs/after_reboot/`。
  - 反证/局限：marker 缺失使上次测试的结束状态不可判定（只能依赖分区/uptime/pm_test 复原事实）；旧 dmesg-ramoops 与本轮 suspend 目标无关，但其 sprd_battery_init Oops 仍需单独归档核因。
  - 影响范围：支持 C-158/H-090（platform 挂死在 dpm_suspend_noirq/late 段不产生 panic/log 记录，需人工长按）；E-074 根因仍待 clean E-056 platform A/B 或 E-090 诊断镜像（`5980ee2c…`）取证。
## C-171 [OBSERVED（E-079 运行时，2026-12-25 Round 83 补充）] 自建 sprdbt_tty/sprd_fm 模块在 E-056 上 insmod 与平台 probe 成功
  - 主张：E-056 TWRP（4.4.147 #1 2026-12-23 06:00 UTC）上 `insmod sprdbt_tty.ko` 与 `insmod sprd_fm.ko` 均 rc=0；dmesg 见 `stty: after parse device tree, name=ttyBT, dst=3, channel=4, tx_bufid=11, rx_bufid=10` 与 `-->rfkill_bluetooth_init`，`/dev/ttyBT0`(236,0) 创建、`/sys/class/rfkill/rfkill0 name=bluetooth type=bluetooth state=1 soft=0`、ttyBT 绑定 wcn_bt；FM 见 `marlin2 FM driver`、`fm: probe success: 0`、`/dev/fm`(10,22) 创建、sprd-fm 绑定 wcn_fm。无 `start_marlin`/`download_done`，即 insmod 本身不触发 WCN 固件下载。
  - 证据：`research/evidence/2026-12-24/e079_bt_fm_runtime.txt`；`research/NOTES-099.md`；本地副本 `qin2pro-local/E-079/logs/result.txt`（5,437 B sha256 `a092e28a19fedba8fed32c3f5a82f694656457bf387d6e7227767b294f786005`）、`dmesg_filtered.txt`（1,615 B sha256 `01c4e302fea4e25d4a482c141f014b3a1d270eec2df1ce3fee300662ba46dcdc`）。
  - 反证/局限：仅 load-only；未做 rfkill block/unblock、未 open FM、未验证 BT 协议栈/音频；模块保持加载（`stty_remove` 无 rfkill cleanup，需重启清态）；设备端 `grep` SIGSEGV 属工具问题。
  - 影响范围：H-084 CONFIRMED（接口注册层）；P4 BT/FM 由 NOT_TESTED 升为 PASS(load-only)，功能面仍 NOT_TESTED。
## C-172 [CONFIRMED（E-100 实机，2026-12-25 Round 84）] 干净 E-090（功能等同 E-056）上 `pm_test platform` 完整通过；noirq 回调全部微秒级
  - 主张：E-090 诊断 recovery（仅 PM 打印改 KERN_ERR + quiet-saudio，功能路径同 E-056）上 `echo platform > /sys/power/pm_test; echo mem > /sys/power/state` 共 4 次（干净 2 次、加载 sprdwl_ng 但 WCN 未 boot 1 次、WCN 已 boot 1 次）全部返回 rc=0；完整 dmesg：suspend entry 506.564859 → suspend of devices complete 511.970022 (5389.466 ms) → suspend debug Waiting 5 s 512.151866 → noirq resume complete 110.598 ms 517.268530 → early resume 48.922 ms → resume of devices complete 4987.230 ms 522.318788 → suspend exit 522.328241；noirq 段 `63000000.dispc`/`63100000.dsi`/`sprd-gsp`/`gpio-keys`/`40080000.i2c`/`70500000/70600000/70800000/70900000/71500000.i2c` 全部 `returned 0 after 0–70 usecs`。
  - 证据：`research/evidence/2026-12-25/e100_101_platform_noirq.txt`；`research/NOTES-100.md`；本地 `qin2pro-local/E-100/logs/{e090_platform_diag.txt,e090_run/dmesg_after.txt,e090_run2_dmesg_full.txt}`（sha256 `37477e58…`/`e489b7cf…`/`cb53944b…`）；recovery 实测 `5980ee2c…`、boot `e0a0a46c…`、vbmeta `b8e0bf43…`。
  - 反证/局限：E-090 含日志补丁（不改 PM 路径）；仅 recovery 环境（无 Android 用户态）；4 次非统计。
  - 影响范围：H-089（i2c adapter 锁/display genpd 导致 noirq 挂死）REFUTED；H-090（E-074 挂死即 noirq 段挂死）作为一般结论 REFUTED；E-056 suspend/noirq 基础能力 PASS。

## C-173 [OBSERVED（E-101 实机，2026-12-25 Round 84）] 先 `pm_test devices` 再 `platform`（WCN 已 boot、sprdwl_ng 已加载）复现 ADB 失联
  - 主张：02:00:55 以 nohup 运行 `/data/local/tmp/e101_dev_then_platform.sh`（先 devices 后 platform，marker `/data/local/tmp/e101_marker.txt`），02:01:00 起 `adb devices` = `qin2pro offline transport_id:10356`，至 02:04:53 仍 offline（>3 分钟），fastboot 空 → 与 E-074 一致；而单独 platform（Run D，同一 WCN 已 boot 状态）在同一内核返回 rc=0。
  - 证据：`research/evidence/2026-12-25/e100_101_platform_noirq.txt`；`research/NOTES-100.md`；E-101 脚本 `qin2pro-local/E-101_dev_then_platform.sh`；设备端 marker/OUT 待重启采集。
  - 反证/局限：未读 marker，无法判定 devices 或 platform 阶段挂死；多变量未消元；一次复现。
  - 影响范围：H-096 新假设待验证；E-074 归因从“noirq 通用缺陷”改为“特定状态组合”。
## C-174 [CONFIRMED（E-102/E-103 实机，2026-12-25 Round 85）] platform(noirq) suspend 不挂死；ADB 失联源于 FunctionFS gadget unbind，UDC 重绑可软件自愈
  - 主张：E-090 诊断 recovery 上 `pm_test devices`/`platform` 均返回 rc=0（E-101 marker：DEVICES_RETURNED rc=0 uptime=1240.98、PLATFORM_RETURNED rc=0 uptime=1259.13）；设备 uptime 2059→2810 连续无重启。platform 轮 dmesg：`configfs-gadget gadget: unbind function 'Function FS Gadget'` 紧跟 `USB_STATE=DISCONNECTED`，故 host 侧 adb 不可见；执行 `echo '' > /config/usb_gadget/g1/UDC; echo musb-hdrc.0.auto > /config/usb_gadget/g1/UDC` 后 1–3 s 内 `USB_STATE=CONNECTED/CONFIGURED`，host `adb devices` 恢复（E-102：t=2 02:21:44 恢复）。物理重插（VBUS，`musb_sprd_vbus_handler vbus=1`）等效。10×(devices+platform)=20 轮全部 RC=0（E-103，每轮 5.49–5.70 s，温区 32.5–33.3 ℃）。
  - 证据：`research/evidence/2026-12-25/e102_103_udc_selfheal_cycles.txt`；`research/NOTES-101.md`；本地 `qin2pro-local/E-103/logs/{e103_marker.txt 31b5b825…,e102_marker.txt 391da317…,dmesg_usb.txt 03be98f6…,pm_exit_lines.txt edb49a9c…}`。
  - 反证/局限：E-090 含日志补丁；recovery 环境；未在 E-097 候选重复。
  - 影响范围：推翻“必须长按电源 10 s”的操作结论；多轮 suspend/resume（G5）在 E-090 上达成；H-096 REFUTED、H-097 CONFIRMED。

## C-175 [OBSERVED（更正，2026-12-25 Round 85）] E-074 的 platform 结果重判：内核 PASS、ADB 传输层丢失
  - 主张：E-074 当时以「`adb offline` 且 raw bulk 超时」判 platform FAIL（C-143、H-081）。E-102/E-103 证明同源内核 platform 完整返回（rc=0、uptime 连续），且 E-074 观察到 `GET_DESCRIPTOR 0x80/6` 成功（USB 控制面在线）与 gadget unbind/未重枚举一致。故 E-074 platform 在**内核层面 PASS**，失败仅在 USB/ADB 传输层且可用 UDC 重绑恢复。
  - 证据：本条 + `research/evidence/2026-12-25/e102_103_udc_selfheal_cycles.txt`；E-074 原始 `qin2pro-local/E-074/logs/`。
  - 影响范围：G5 suspend/resume 由“FAIL”改“PASS（E-090）”；E-074 不再作为内核挂死证据。
## C-176 [CONFIRMED（E-104/E-105 实机，2026-12-25 Round 88）] platform 后不重绑 UDC 则 ADB 不自愈；最终候选 E-097 多轮 suspend + 冷启动通过
  - 主张：E-090 上 `pm_test platform` 返回 rc=0（uptime 28137→28142）但随后 6×10 s `adb devices` 全为 `qin2pro offline`，`/sys/class/udc/.../state=configured`、`ffs.adb` 存在；`reconnect`/`kill-server` 无效；物理拔插一次即恢复（USB 枚举期间可见 18d1:4ee7）。与 E-102（heal 后 1–3 s 恢复）构成正反对照。最终候选 E-097（recovery `56a63bd4…`，boot/vbmeta 未变、version 2026-12-23 06:00:00 UTC）上 5×(devices+platform)：CYCLE1 devices rc=1（早启动 wakeup 中止），其余 9 次 rc=0、每次 5.70 s、温区 31.0–32.4 ℃；每轮 platform 后 dmesg 均见 `unbind function 'Function FS Gadget'`；两次冷启动 uptime 10.42/9.98 s、recovery sha 稳定。
  - 证据：`research/evidence/2026-12-25/e104_105_noheal_control_candidate_cycles.txt`；`research/NOTES-102.md`；本地 `qin2pro-local/E-104/logs/*`（`dcf7928d…`/`e8680e2a…`）、`qin2pro-local/E-105/logs/*`（`74d77dd8…`/`8c12c0de…`/`f3d2b1d7…`/`a6413d91…`）。
  - 反证/局限：E-105 首轮 rc=1 属早启动状态（需稳定后复测）；recovery 环境；未测 Android 用户态。
  - 影响范围：G5 的“多轮 suspend/resume + 冷启动”在交付候选上成立；E-097 可作为最终交付候选。
## C-177 [OBSERVED（2026-12-25 Round 90 静态 + 脚本复核）] suspend 后 FFS unbind 的守护式自愈已实现并修正起始基线，尚未上机
  - 主张：`scripts/udc_adb_guard.sh`（1,359 B sha256 `706fb127…`）启动时先把当前最后一条 `unbind function 'Function FS Gadget'` 作为基线（避免历史条目触发无谓重绑），之后每 2 s 检测新条目即 `echo '' > /config/usb_gadget/g1/UDC; sleep 1; echo musb-hdrc.0.auto > UDC`；`scripts/e107_guard_cycles.sh`（1,640 B sha256 `94267e9b…`）以 nohup 分离方式跑 N×(devices,platform) 并采集 RC/uptime/UDC/dmesg 供 host 判读。
  - 证据：`research/evidence/2026-12-25/e107_guard_cycles_prep.txt`、`research/NOTES-103.md`；脚本 bash -n 通过。
  - 静态补充：`configfs-gadget gadget: unbind function '%s'/%p` 为 dev_err（`drivers/usb/gadget/configfs.c:1267-1269` `purge_configs_funcs()`），仅由 `configfs.c:1420`（bind 失败）与 `configfs.c:1492`（`configfs_composite_unbind`）调用；`drivers/usb/musb/musb_sprd.c:1321-1325` 只有 runtime PM 回调，未发现 resume 内主动注销 gadget 的内核路径。
  - 反证/局限：守护依赖 dmesg 文本匹配；设备自 10:01 起不在 USB 总线，E-107 未运行（NOT_RUN），恢复延迟与可靠性未实测。
  - 影响范围：若上机通过，可把 E-103/E-105 的“手工 heal”升级为可交付的自动恢复手段，支撑 P4 USB/可达性。
## C-178 [CONFIRMED（E-108，2026-12-25）] 候选 recovery 的打包与 AVB 签名在固定 salt 下逐字节可复现
  - 主张：以 E-097 的 Image `0cdfa3fb…`、模板 `bd31e489…`（ramdisk `aa93ef94…`、dtbo `67523e7b…`）、salt `c3e93496…`、密钥 `keys/sign.pem` 连续执行两次 pack+avbtool，unsigned 两次均 `17e25b83…`，signed 两次均 `56a63bd4…`（41,943,040 B），与 E-105 实际刷入的镜像完全一致；avbtool verify_image RC=0。
  - 证据：`research/NOTES-104.md`、`research/evidence/2026-12-25/e108_pack_sign_repro.txt`；本地 `qin2pro-local/E-108/`。
  - 反证/局限：复现要求沿用首次签名的随机 salt（记录于 E-097/logs/sign.log）；未验证跨主机/跨工具版本一致性。
  - 影响范围：与 C-167/H-094（内核 Image 逐字节可复现）合并，构成 P5“最终固定 commit+配置重建”的完整可复现链：源码→Image→recovery 镜像→签名。
## C-179 [OBSERVED（E-109，2026-12-25）] 内置 UDC/ADB 守护的 recovery 镜像已构建签名，未上机
  - 主张：在 E-097 候选的 ramdisk 中替换 `init.recovery.usb.rc`（末尾追加 `service qin2pro_udc_guard /sbin/udc_adb_guard.sh`，class default、oneshot）并新增 `sbin/udc_adb_guard.sh`（1,353 B，0755，shebang `#!/sbin/sh`），重打包后内核 Image `0cdfa3fb…` 与 dtbo `67523e7b…` 不变；产出 unsigned `508988a3…`、signed `3b152d15…`（41,943,040 B，payload 31,225,856 B），avbtool verify RC=0。
  - 证据：`research/NOTES-105.md`、`research/evidence/2026-12-25/e109_builtin_guard_recovery.txt`；本地 `qin2pro-local/E-109/`。
  - 反证/局限：E-109 未刷写（设备不在 USB 总线）；init oneshot + 永不返回循环、recovery SELinux 是否允许执行 /sbin 脚本均未实测。
  - 影响范围：若上机通过，平台 suspend-resume 后的 ADB 恢复可完全自动化，无需人工写 UDC 或拔插；与 H-100 绑定。
## C-180 [OBSERVED（E-110 复核，2026-12-25）] “suspend 后 ADB 失联=FunctionFS unbind”被否证：对照组全程无 unbind 文案
  - 主张：E-104（platform 后不重绑）marker 显示 UDC 仍 `musb-hdrc.0.auto`、state=configured、ffs.adb 在，t0/t10/t30 持续 30 s；其 300 行 dmesg tail 中不存在 `unbind function 'Function FS Gadget'`。E-102/E-103 中的 unbind 文案系 heal 自身 `echo '' > UDC` 触发 `configfs_composite_unbind` → `purge_configs_funcs()` 打出。故 C-174 中“ADB 失联由 FFS unbind 引起”的因果表述收窄为：platform resume 不挂死内核，且 UDC 重绑/VBUS 重插可在 1–3 s 恢复 ADB；真实断链机制仍 UNKNOWN（H-101 候选：adbd 的 FFS 端点失效）。
  - 证据：`research/NOTES-106.md`、`research/evidence/2026-12-25/e110_adb_loss_rescope.txt`；`qin2pro-local/E-104/logs/e104_marker.txt`、`qin2pro-local/E-104/logs/dmesg_tail.txt`。
  - 局限：300 行 tail 窗口可能漏掉更早条目；E-104 未采 adbd 进程/属性状态。
  - 影响范围：E-109 内置守护仍可作为执行器（重绑确有效），但其触发条件需按 E-110 结果改写为“adbd 不服务且 UDC 已绑定”，不能以 unbind 文案作为根因证据。
## C-181 [OBSERVED（E-111，2026-12-25）] 守护 v2 改为按 `PM: suspend exit` 触发，并重建 recovery 镜像（未刷写）
  - 主张：`scripts/udc_adb_guard.sh` v2（2,160 B sha256 `03c1052d…`）同时跟踪 `PM: suspend exit`（主）与 unbind 文案（备），启动时对两者取基线；E-111 镜像以 E-097 候选为底，ramdisk 换入 v2 守护（`sbin/udc_adb_guard.sh` 0755、`#!/sbin/sh`）与含 `service qin2pro_udc_guard` 的 `init.recovery.usb.rc`；kernel `0cdfa3fb…`、dtbo `67523e7b…` 不变；unsigned `1b729eb8…`、signed `f8736ed4…`（41,943,040 B），avbtool verify RC=0。
  - 证据：`research/NOTES-107.md`、`research/evidence/2026-12-25/e111_guard_v2_recovery.txt`；本地 `qin2pro-local/E-111/`。
  - 反证/局限：未上机（设备不在 USB 总线）；每轮 resume 无条件重绑会带来 2–3 s 短断链；recovery 下 oneshot/SELinux 未实测。
  - 影响范围：若 H-102 成立，P4 可达性可做到“每次 resume 后自动恢复 ADB”，不再依赖人工操作。
## C-182 [OBSERVED（E-112，2026-12-25）] 就绪 platform-resume ADB 判别脚本（未运行）
  - 主张：`scripts/e112_platform_adb_probe.sh`（1,711 B sha256 `dcf64f35…`）在设备端分离执行，记录 BEFORE / AFTER_RESUME / AFTER_REBIND / RESTORED 四个快照（adbd pid、init.svc.adbd、sys.usb.ffs.ready、usb.state、g1/UDC、/dev/usb-ffs/adb、dmesg 过滤），并在 resume 后手工重绑一次 UDC；用于验证 H-101（同一 adbd pid 被 re-ENABLE 复活）。
  - 证据：`research/NOTES-108.md`、`research/evidence/2026-12-25/e112_adb_probe_harness.txt`。
  - 反证/局限：未运行（设备不在 USB 总线）；dmesg 环可能覆盖早期 adbd 行。
  - 影响范围：给 E-111 守护的触发策略提供判据——若 H-101 成立，则 resume 后探测式重绑（仅当 adb 不可用）比无条件重绑更优。
## C-183 [CONFIRMED（E-112，2026-12-25）] platform resume 后 adbd 进程不变，仅需重新 ENABLE 端点
  - 主张：E-112 判别脚本在无守护的 E-097 上记录 BEFORE/AFTER_RESUME/AFTER_REBIND 三次快照，adbd_pid 均为 299，init.svc.adbd=running、sys.usb.ffs.ready=1、usb.state=adb、UDC 绑定；host 在 suspend 期间掉线，手工重绑后 3-5 s 内恢复。
  - 证据：`research/NOTES-109.md`、`research/evidence/2026-12-25/e112_e116_guard_cycles.txt`；本地 marker `qin2pro-local/E-112/logs/marker.txt`。
  - 反证/替代：adbd 进程若退出或 pid 变化则说明崩溃/重启；本次未出现。
  - 影响：确认 E-110 的再定界（suspend 不解绑，端点失效），为守护触发策略提供依据。

## C-184 [CONFIRMED（E-114/E-116，2026-12-25）] recovery 内置守护可在每次 platform resume 后自动恢复 ADB
  - 主张：E-114（guard v4，32ac6aaa…）10 轮 platform 循环全部 rc=0、每轮 5.49-5.56 s，守护恰好 10 次 rebind、无 unbind 自触发循环，host 每轮自动恢复 adb；E-116（guard v5，ced4388f…）3 轮 rc=0、delta_ms=5478/5481/5478、3 次 rebind，host 每轮自动恢复。
  - 证据：同上 NOTES-109 与 evidence；本地 `qin2pro-local/E-114/logs/`、`qin2pro-local/E-116/logs/`。
  - 局限：仅 recovery；每次 rebind 有 2-3 s USB 断链；Android 用户态未验证。
  - 影响：P4 可达性目标达成（recovery-only），E-116 作为候选镜像。

## C-185 [CONFIRMED（E-106，2026-12-25）] stock pvrsrvkm/microarray_fp/tcs3430 无法在 E-056/E-097 内核加载（modversions CRC 失配）
  - 主张：三模块 __versions 与内核 symvers 比对 total/missing/mismatch = 59/0/29、44/0/29、258/0/134；自身 module_layout=0xbcfc8bf4 ≠ 内核 0xe76c9f7d。
  - 证据：research/NOTES-110.md；research/evidence/2026-12-25/e106_gpu_fp_als_abi.txt；本地 qin2pro-local/E-106/。
  - 影响：GPU/指纹/ALS 若要进自研内核，必须自建（config 对齐）或移植源码；stock .ko 不能直接复用。

## C-186 [CONFIRMED（E-117，2026-12-25）] E-116 守护在 20 次 suspend 循环与冷启动下保持 ADB 自动可达
  - 主张：10×(devices+platform) 共 20 轮全部 RC=0（5.49–5.63 s），守护每轮一次 resume 重绑、无自触发循环；reboot recovery 后 init.svc.qin2pro_udc_guard=running，随后 platform 仍恢复。
  - 证据：research/NOTES-111.md；research/evidence/2026-12-25/e117_stability_coldboot.txt。
  - 局限：仅 recovery；每轮 2–4 s USB 断链。

## C-187 [OBSERVED（E-118，2026-12-25）] 原厂 Android 运行态的内核侧硬需求清单
  - 指纹：/dev/silead_fp_dev（major 153 `sileadfp`，由 microarray_fp.ko 提供）；GPU：/dev/dri/{card0,renderD128,controlD64}+/dev/pvr_sync(misc19)+pvrsrvkm(refcount 41)；光感：tcs3430 驱动在 stock 上无 client 绑定，实际由 sensor hub(0-0020 等)提供。
  - 证据：research/NOTES-112.md；research/evidence/2026-12-25/e118_android_hal_baseline.txt。
  - 影响：P4 优先级调整为 指纹 > 传感器/光感 > GPU（GPU 4.4 无源，软件渲染过渡）。

## C-188 [CONFIRMED（E-119，2026-12-25）] 指纹用户态接口是 spi1.0 上的 spidev 节点 /dev/silead_fp_dev
  - 证据：/sys/dev/char/153:0 -> .../70b00000.spi/spi_master/spi1/spi1.0/spidev/silead_fp_dev；uevent MAJOR=153 DEVNAME=silead_fp_dev；/sys/bus/spi/drivers 仅 pmic/spidev；research/evidence/2026-12-25/e119_fingerprint_path.txt。
  - 影响：指纹不依赖 vendor 内核驱动符号，自研内核只需 SPIDEV + DT 匹配。

## C-189 [CONFIRMED（E-119，2026-12-25）] microarray_fp.ko 属 Microarray AFS121，与本机 Silead 指纹无关
  - 构建路径 vendor/sprd/modules/devdrv/input/fingerprint/microarray（madev_tee.c/x86-settings.c）；of alias microarray,afs121；二进制无 silead 字符串；HAL 用 libfprint-x64/x32.so 引用 silead，仅 libfactorylib.so 同时引用 microarray。

## C-190 [OBSERVED（E-120，2026-12-25）] 本机疑似无指纹模组；传感器/背光/电池在自研内核 recovery 下已就位
  - 指纹：fingerprint@0 status=disabled、仅 4 个 input 设备无指纹、microarray_fp refcount 0 → 与用户“无指纹硬件”一致；C-188 降级为“参考设计遗留节点”。
  - 传感器：iio:device1 SPRDSensor 含 in_illuminance_raw；iio:device0 sprd_adc 提供电压/电流；i2c 拓扑与 stock 一致。
  - 背光 max_brightness=255；电池 capacity 94%、Charging、4.202 V。
  - 证据：research/evidence/2026-12-25/e120_sensor_backlight_battery.txt。

## C-191 [OBSERVED] 原厂 Android 只读硬件清单（E-121，2026-12-25）
- 主张：Qin 2 Pro 实际硬件包含加速度计/光感/接近（经 SPRD sensor hub）、1 个相机（SPRD ISP+HAL，无 V4L2 节点）、Wi-Fi(wlan0)、BT、modem(无 SIM)、4 个 ALSA 卡、PowerVR GE8322。
- 证据：research/NOTES-114.md；research/evidence/2026-12-25/e121_android_hw_inventory.txt（sha256 3b98833d…）；dumpsys sensorservice/media.camera/SurfaceFlinger 原始输出；E-056 resolved.config:3467 CONFIG_SPRD_SENSOR_HUB=y。
- 影响：P4 传感器/相机/音频后续验证方向明确；指纹维持搁置（C-190）。
- 下一验证：sensor_hub raw_data 实际读数、camera HAL 出帧、BT 配对。

## C-192 [OBSERVED] recovery 下 sensor hub MCU 处于 boot 模式（E-122，2026-12-25）
- 主张：TWRP recovery 中 `sprd_sensorhub` 的 mcu_mode=0、hwsensor_id 全 0、raw_data/version 读取返回 EPERM；传感器数据只能在 MCU 固件下载后（Android 流程）取得。
- 证据：research/NOTES-115.md；research/evidence/2026-12-25/e122_sensorhub_recovery_mcu.txt（sha256 9d941078…）；shub_core.c:1362-1384、:1096-1147。
- 影响：传感器功能验证排入 P5（自研内核启 Android）；当前不视为 P4 缺陷。

## C-193 [CONFIRMED] 物理按键 evdev 映射（E-123，2026-12-25 实机）
- 主张：音量+/音量−/语音键按下时经 `sprd-gpio-keys`(/dev/input/event1) 上报 KEY_VOLUMEUP(115)/KEY_VOLUMEDOWN(114)/KEY_SOUND(213)，DOWN+UP 成对，配 SYN_REPORT。
- 证据：research/NOTES-116.md；research/evidence/2026-12-25/e123_keys_getevent.txt（sha 89cb1360…）、e123_keys_raw_hex.txt（88776833…，288B=12 条 input_event 解码一致）、e123_keys_interrupts.txt（46dba599…：pmic-eic1 Power Key / irq-ap-eic15 Voice Key / irq-ap-gpio124 Volume Up / gpio76 Volume Down）。
- 影响：H-076 由 HYPOTHESIS 升 CONFIRMED（物理层）；Android 语义层（音量调节/语音助手）仍 NOT_TESTED。

## C-194 [OBSERVED] 相机为单后置 13MP 定焦（E-124，2026-12-25）
- 主张：本机只有一个后置相机，pixelArray 4160×3120（12.98MP）、physicalSize 3.5×2.625 mm、focal 3.75 mm、定焦、带闪光灯、LIMITED/BACK/orientation 90；最可能 sensor 为 OV13853（logcat 亦探测 gc5025n/imx135 模板）。
- 证据：research/NOTES-117.md；research/evidence/2026-12-25/e124_camera_hal_probe.txt（sha256 e88ce1c9…）；dumpsys media.camera 元数据。
- 未验：真实出帧、ISP 管线、闪光灯；sensor 型号为高置信推断而非实测。

### C-195 [OBSERVED] P5 集成就绪度复评 v2（E-125，Round 110）

- 主张：截至 Round 110，AGENTS.md §3 P5 五条门槛为 **3 MET / 2 PARTIAL / 0 NOT_MET**（E-096 时为 1 MET / 3 PARTIAL / 1 NOT_MET）。MET：①最终固定 commit+配置重建并记录哈希（E-097 Image `0cdfa3fb…` 逐字节双次一致；E-108 signed `56a63bd4…` 固定 salt 双次一致）；④交付文档齐备（handoff/CHANGES.md、KNOWN-RISKS.md、PRE-INSTALL-CHECKLIST.md、ROLLBACK.md、DIAGNOSTIC-IMAGES.md、HANDOFF.md）；⑤全程 4.4.147 未升级。PARTIAL：②去临时诊断已成立（候选源不含 quiet-saudio/pm-print-err），多轮 suspend/resume 有 E-103 20 轮与 E-117 20 轮 + 冷启动 40.25 s，但缺 ≥1 h 长稳 soak；③功能矩阵 23 行（purePASS 14 / 含未测 5 / FAIL-only 1 / 仅未测 3 / SHELVED 1 / BLOCKED 0），音频声学、相机出帧、BT 协议栈、modem 驻网仍 NOT_TESTED。
- 证据：`research/NOTES-118.md`（3,810 B sha256 `c664ffbe2b275688a48686f50698cb414e1fb2bf80092d0df4c634617bb79408`）；`research/evidence/2026-12-25/e125_p5_gate_v2.txt`（1,678 B sha256 `60f5c4f6c32b00de772e9625196c3efb8d8619b045867ce651933fe0a02b86f2`）；矩阵计数由 `tests/TEST-MATRIX.md` 当前表程序化统计。
- 反证 / 下一验证：若出现任一 NOT_MET 项则本主张失效；G5 长稳与 G6 余项未做前不得声称 P5 完成。
- 影响：P5 仍为「准备中」；剩余工作集中为长稳 soak、音频声学（窗口内）、相机出帧（需授权）、BT 配对（需对端）、modem（无 SIM）、电源键语义。

### C-196 [CONFIRMED] 1 小时 suspend/resume soak：153 轮全 PASS，guard 153 次自愈，温度 27.7–30.4 ℃（E-126）

- 主张：E-116 recovery 镜像在 17:54:47–18:54:52 的 3605 s 内完成 153 轮 devices+platform 挂起恢复，rc_devices=rc_platform=0 全部 153 轮，内置 guard 153 次 `rebind done: udc_after=musb-hdrc.0.auto`，tz0 27,678→30,414（27.7→30.4 ℃）无持续上升；结束时 pm_test=[none]，三分区哈希不变。
- 证据：`research/NOTES-119.md`；`research/evidence/2026-12-25/e126_soak_final.txt`；原始日志 `/data/local/tmp/e126_soak.log` 308 行 sha256 `a9d8498f8a84cbf9f66799f2d8c6f41420279d671327c4406213a0ed6f39062e`；分析器 `scripts/e126_soak_analyze.py`。
- 影响：补齐 P5 门槛②的「多轮 + 长稳」缺口（G5）；P5 仍余 G6（声学确认、相机出帧、BT 配对、modem、电源键）。

### C-197 [OBSERVED] TWRP 下正确 mixer 路由后扬声器链路走到 aw87339 spk_on，4.19 s 播完 4.000 s 48 kHz WAV（E-127）

- 主张：E-127 v2（19:09:25–19:09:30，窗口内）在 E-116 recovery 上用 11 项正确 mixer 控制 + MMAP+NOIRQ 客户端播 1 kHz WAV：write_fps 47,572.7、overall 45,794.2（95.4% of 48 kHz）、rc=0；dmesg `aw87339 id=0 spk_on=1`/`aw87339_l spk on`；mixer_before 与 mixer_after 均 9,783 B 逐字节相同（MIXER_RESTORED=1）。物理听感待用户确认。
- 证据：`research/NOTES-120.md`；`research/evidence/2026-12-25/e127_audio_acoustic_run.txt`；脚本 `qin2pro-local/E-127/e127_audio_acoustic_v2.sh` sha256 `9052f1a5a4040c1fce3f10688774e383abb28e0deedc54d2200aff6bf01f1bf9`。
- 反证：若用户未听到声音，则听感项 FAIL，需排查 PA 增益/模拟通道。

### C-198 [CONFIRMED] soak 后冷启动：guard 自启、pm_test=none、suspend 循环继续自愈（E-128）

- 主张：E-126 153 轮 soak 结束后执行 `adb reboot recovery`，约 35 s 后 recovery 可用（uptime 34.98 s、4.4.147、`init.svc.qin2pro_udc_guard=running`、pm_test=[none]）；随后 1 轮 devices+platform rc 均 0，guard 日志 `resume detected delta_ms=5685` → `rebind done`，宿主 adb 自动恢复。
- 证据：`research/NOTES-121.md`；`research/evidence/2026-12-25/e128_coldboot_after_soak.txt`。
- 影响：G5（长稳 + 冷启动）两条证据齐备（E-126 + E-128）。

### C-199 [OBSERVED] tinycap 可在设备运行；TWRP recovery 下按 6 项 mixer 控制录音 2.1 s 后 EIO（0 帧）（E-129）

- 主张：静态 tinycap（752,312 B sha256 `330aab48…`）在 E-116 recovery 运行；设置 MIC Bias/Mic Function/MainMIC ADC 开关/Capture Volume 4 后，`tinycap -D 0 -d 0 -c 2 -r 48000 -b 16 -t 3` 返回 rc=1、`Error capturing samples - 5`、0 帧；mixer 复原逐字节一致。
- 证据：`research/NOTES-122.md`；`research/evidence/2026-12-25/e129_tinycap_capture_attempt.txt`。
- 解释：捕获路由/ADC 供电未全开或 TWRP 环境限制；不影响已 PASS 的播放链路（C-197）。

### C-200 [CONFIRMED] E-127 扬声器出声听感确认；E-130 3 短+1 长节拍播放正常（Round 115）

- 主张：用户对 E-127（19:09:25–19:09:30）答复「听到了，但不确定是不是 4 秒」→ 听感确认（H-108 CONFIRMED）。E-130（19:50:07–19:50:11）播放 3×0.25 s 短音 + 1.5 s 长音（3.25 s，156,000 帧）rc=0、write_fps 47,459.4、total 3.44 s，mixer 复原。
- 证据：`research/NOTES-120.md`、`research/NOTES-123.md`、`research/evidence/2026-12-25/e127_audio_acoustic_run.txt`、`e130_pattern_playback.txt`。
- 影响：TEST-MATRIX 音频行升级为 PASS（TWRP 扬声器出声，听感确认）；Android HAL 播放/录音仍 NOT_TESTED。

### C-201 [CONFIRMED] ADC 录音通路正常；E-129 的 -EIO 属无 period 唤醒的阻塞读超时（Round 116）

- 主张：E-132 用原厂 builtin-mic 路由仍 -EIO；E-133 同路由 + 并发读 `pcm0c/sub0/status` 后 rc=0、147,456 帧/3.12 s（47,262 fps）；E-134 播放 1 kHz 时采集 FFT 主峰 996 Hz（900–1100 Hz 能量 6751，其他 ≤361）→ 麦克风声学采集真实可用。
- 证据：`research/NOTES-124.md`、`research/evidence/2026-12-25/e131_e134_capture_path.txt`、`qin2pro-local/E-133/cap.wav`、`E-134/cap.wav`、`E-134/fft.py`。
- 机制：与 C-132 同源，AON DMA 无 interrupts → 无 `snd_pcm_period_elapsed` → `wait_for_avail` 超时返回 -EIO（`kernel/sound/core/pcm_lib.c:1978`）。

### C-202 [OBSERVED] P5 就绪度复评 v3 = 4 MET / 1 PARTIAL / 0 NOT_MET（Round 117，E-135）

- 主张：按 AGENTS.md §3 P5 五条复评：①重建/哈希 MET（E-097/E-108；E-116 内核不变）；②去诊断+长稳/温度/冷启动 MET（recovery 范围：E-126 153 轮 0 失败、tz0 27.7–30.4 ℃、E-128 冷启动）；③功能矩阵 PARTIAL（23 行：pure PASS 14 / PASS+NOT_TESTED 6 / SHELVED 1 / FAIL 1 / P5 1）；④交付文档 MET；⑤不升版本 MET。
- 证据：`research/NOTES-125.md`、`research/evidence/2026-12-25/e135_p5_gate_v3.txt`、`research/NOTES-118.md`（v2）。
- 影响：唯一缺口 G6 需外部条件（相机出帧写 JPEG 授权、BT 对端、SIM、用户听感）。

### C-203 [OBSERVED] 44.1 kHz 录音走 adc_src 重配分支并通过（E-136，Round 118）

- 主张：同 E-132 原厂路由 + 并发 status 轮询，`tinycap -r 44100` rc=0、135,168 帧/3.10 s=43,603 fps（98.9%）；dmesg `do_vbc_adc_src adc_src_rate[48000] vbc_ad_src_idx[0]` → 44100 走重配分支（DT codec-replace-adc-rate=0xbb80）。
- 证据：`research/NOTES-126.md`、`research/evidence/2026-12-25/e136_capture_44100.txt`、`qin2pro-local/E-136/e136_capture_44100.sh`。
### C-204 [OBSERVED] P5 最终验收清点（E-137，Round 119）

- 清点：handoff 7 文档齐、NOTES 126 篇、SHA256SUMS 24日72项+25日61项全OK、矩阵23行、main=2cecafa clean；四镜像本地哈希复测与记录一致（E-097 56a63bd4…、E-116 ced4388f…、E-056 bd31e489…、E-059 00fe6cbf…）。
- 证据：`research/STATUS-2026-12-25-FINAL.md`、`research/evidence/2026-12-25/e137_p5_final_acceptance.txt`。

### C-205 [OBSERVED] 旋律播放（小星星）链路通过（E-137，21:45）

- 主张：48 kHz 立体声 25.26 s 旋律经 e068_noirq_player（MMAP+NOIRQ）播放，PLAYER_RC=0，write 47,917.3 fps、overall 47,622.6 fps（99.2%），无 underrun 错误；听感待用户确认。
- 证据：research/NOTES-127.md、research/evidence/2026-12-25/e137_melody_playback.txt；WAV sha256 3bf1b89b…。

### C-206 [OBSERVED] 用户授权补充（m24931）

- 用户 2026-12-25 确认授权：相机真实出帧（向 /data 写 JPEG）、BT 配对（需对端）、电源键语义测试、Android HAL 音频测试；红线不变：boot/vbmeta/super/userdata/preloader 不写。

### C-207 [OBSERVED] 旋律粗糙感归因：音符边界跳变 + 小喇叭谐波（E-138）

- 旧文件（E-137）相邻样本最大跳变 0.0901、>0.05 跳变 16 处（对应音符结束）；改良文件 0.0364、>0.05 为 0。40 余秒无数字削顶。声学 THD 采集约 -55 dBFS，A/B/C 无法区分增益差异。
- 证据：research/NOTES-128.md、research/evidence/2026-12-25/e138_melody_roughness.txt。

### C-208 [OBSERVED] Android 相机取帧与 HAL 音频被图案锁阻挡（E-139）

- 设备 Android 11 GSI 已设图案凭据（dumpsys lock_settings CredentialType: Pattern），KEYCODE_WAKEUP 后 keyguard 仍在；未猜图案/未清凭据。Camera2 应用与 `device@3.3/legacy/0` HAL 枚举正常，audioserver 与 vendor.audio-hal-2-0 运行、AudioFlinger 输出线程存在但 0 轨；锁屏下 RetroMusic 无法前台播放（media_session state=null）。
- 证据：research/NOTES-129.md、research/evidence/2026-12-25/e139_android_camera_audio_blocked.txt。

### C-209 [OBSERVED] Android 原厂基线：WLAN/BT/显示 runtime PM 正常，系统 STR 被 wakelock 压住（E-140）

- WLAN 已连接 ASUS（RSSI -8 dBm，ch11，65 Mbps，Tx 30131 包），扫描到 11+ AP；BT `enabled:true state:ON` address 10:DF:8B:97:69:61。- `suspend_stats` 单文件 success=0/fail=0；`dmesg` 见 `sprd-adf` panel/dphy/dsi/dispc 四段 suspend OK 与 `[FTS]gesture suspend`；`/sys/power/wake_lock` 活跃 modem_control/nvitem_work/radio-interface → 系统级 STR 未进入。
- 证据：research/NOTES-130.md、research/evidence/2026-12-25/e140_android_p4_baseline.txt。

### C-210 [OBSERVED] Android 环境系统 STR 因 wakeup 事件 EBUSY 中止（E-141）

- system_suspend HAL 运行（android.system.suspend@1.0-service pid709）；Doze force-idle（含飞行模式）下 suspend_stats success 恒 0；`echo mem > /sys/power/state` RC=1、fail=1、last_failed_errno=-16(EBUSY)、last_failed_dev/step 空（abort-on-wakeup）。活跃 wakeup_sources 以 sprd WCN/modem smsg/sbuf AT 通道（mdbg_wake_lock，at+loopcheck ~1s）为主，另有 eventpoll/alarmtimer 与 USB gadget。显示/DSI runtime suspend 不受影响。
- 证据：research/NOTES-131.md、research/evidence/2026-12-25/e141_android_str_ebusy.txt。

### C-211 [OBSERVED] Android 原厂基线：36 传感器真实出数、输入设备映射与面板几何确认（E-142）

- `dumpsys sensorservice` 36 个硬件传感器全 running（Sprd Group Ltd.），Light 传感器 47 条真实值 3.00/4.00/5.00，Proximity 6 条 5.00；活跃 Wake/Pick Gesture 1 ms。- 输入：event0 `fts_ts` POSITION_X max 576 / Y max 1440、SLOT max 9、sysfs `70800000.i2c/i2c-3/3-0038`；event1 `sprd-gpio-keys` KEY 0x72/0x73/0x74(KEY_POWER)/0xd5；event2 Headset Jack SW；event3 Headset Keyboard。
- 证据：research/NOTES-132.md、research/evidence/2026-12-25/e142_android_sensors_input.txt。

### C-212 [OBSERVED] Android 原厂基线：相机静态特性与振动器真实波形（E-143）

- 相机：1 设备，Provider legacy/0 v2.5 + HAL device@3.3/legacy/0 v3.3，99/99 metadata；pixelArray [4160 3120]、physicalSize [3.5 2.625] mm、RGGB、ISO 100-1600、曝光 100us-100ms、maxFrameDuration 30s、orientation 90、maxDigitalZoom 4.0、afAvailableModes [0 1 2 4 3]、jpeg.maxSize 19,468,808 B。- 振动器：dumpsys vibrator 记录 2026-12-25 22:07:13 通知波形 Waveform{[0,100,150,100],[0,255,0,255]} 真实执行。
- 证据：research/NOTES-133.md、research/evidence/2026-12-25/e143_camera_static_vibrator.txt。

### C-213 [CONFIRMED] Android 相机真实出帧链路可用（E-144）

- 解锁后经 Camera2 首启引导（拒绝位置权限）连点快门三次，/sdcard/DCIM/Camera 生成 3 张合法 JPEG：3120×4160、1,478,589–1,514,915 B、sha256 fe5d4544…/ffaa8029…/ec89f64b…；PIL mean 209.2–211.6、std 34.6–35.8，EXIF Model=Phh-Treble vanilla，DateTime 23:24:07/23:27:23/23:27:28；三帧哈希互异。
- 证据：research/NOTES-134.md、research/evidence/2026-12-25/e144_camera_capture.txt。

### C-214 [OBSERVED] Android 原厂基线：modem/RIL、电池、热区与 GPU 可读（E-146）

- baseband FM_BASE_18B_W19.10.2_P25.03|sc9863A_modem|12-09-2019，reference-ril 1.0，vendor.ril-daemon running，dsds；SIM ABSENT → OUT_OF_SERVICE（无卡预期）。电池 level100 4392mV 34.1°C；热区 cpu 56.9/gpu 55.9/board 49.1°C（chg 读 EINVAL），thermal-cpufreq cdev cur0 max4/5，policy power_allocator；GPU PowerVR GE8322 GLES 3.2 1.10@5187610。
- 证据：research/NOTES-135.md、research/evidence/2026-12-25/e146_modem_thermal_gpu.txt。

### C-215 [OBSERVED] 电源键短按语义框架层成立，长按待物理验证（E-145 进行中）

- 注入方 `input keyevent 26`：Awake→Dozing→Awake 可复现；`input keyevent --longpress 26` 未触发 GlobalActions（焦点为 NotificationShade 锁屏），说明注入事件不能替代物理长按。副作用：设备回到图案锁屏，需用户重新解锁。
- 证据：research/NOTES-136.md、research/evidence/2026-12-25/e145_power_key_soft_sim.txt。

### C-216 [UNKNOWN] 系统 STR 二次尝试未取得新证据（E-147）

- Dozing 状态下 su 读 wakeup_count 无输出、echo mem 命令链 120 s 未返回；suspend_stats 仍 success0/fail1/-16 未增，dmesg 无 PM: suspend 行 → 无法区分「suspend 被反复中止阻塞」与「su 链挂起」。
- 证据：research/NOTES-137.md。

### C-217 [OBSERVED] Android 音频 HAL/ALSA 静态基线（E-148）

- 服务 audio/media.audio_flinger/media.audio_policy 已注册，SoundFX 库（dynproc/ldnhncr/downmix/visualizer/reverb）已加载；ALSA 4 卡（card0 sprdphone 6 PCM、card1 alli2s BT SCO、card2 saudiovoip、card3 saudiolte）；system/bin 有 tinycap/tinymix/tinyplay/tinypcminfo；AudioFlinger 存在 AudioIn_16 输入线程（48k/2ch/PCM16，Frames read 0，无录音客户端）。tinycap 直录 -d 0/1/3 得 0 帧、-d 2 报 No such device（dmesg: sprd_pcm_trigger → no trigger）→ 路由未配置，直录 INCONCLUSIVE。
- 证据：research/NOTES-138.md、research/evidence/2026-12-26/e148_audio_hal.txt。

### C-218 [OBSERVED] Android 下 tinycap 直录 0 帧根因为 SIGSEGV（E-149）

- tinymix 全量 139 项可读写；打开 Mic Function/MIC Bias/ADCL·ADCR Mixer MainMIC/VBC ADCL·ADCR DG Switch 6 项后 tinycap -D 0 -d 0/1/3 各采样率仍 Captured 0 frames，dmesg `[ASoC:SC2721] ADC Off` + `init: Untracked pid 11868 received signal 11` → tinycap 崩溃；-d 2 No such device。6 项复原后 tinymix dump 与初始 diff 为空。
- 证据：research/NOTES-139.md、research/evidence/2026-12-26/e149_tinycap_sigsegv.txt。

### C-219 [OBSERVED] 设备图案锁真实序列 = 3-2-6-9-5-1-4-8-7（E-153）

- 用 root `getevent -lt /dev/input/event0` 常驻采集用户真实手指解锁过程，按 BTN_TOUCH DOWN/UP 切分得 2 笔；第 #1 笔 3.49 s / 356 点，点位序列 3,2,6,9,5,1,4,8,7，该笔结束后 `isKeyguardShowing=false`、`mWakefulness=Awake`（解锁成功）。
- 反证/差异：同序列用 `input motionevent` 合成注入时 Gatekeeper 返回 error:1（失败）→ 合成注入与真实触摸在 LockPatternView 上不等价（原因 INFERRED，未定）。据此不得用合成注入验证图案锁。
- 局限：Dozing 息屏下 `screenrecord` 只产出 5847 B 空 mp4，录屏取证必须点亮屏幕。
- 证据：research/NOTES-143.md、research/evidence/2026-12-26/e153_unlock_pattern_ev0.log（sha256 5fd358fd…）、e153_unlock_pattern_summary.txt、e153_home_after_unlock.png。

### C-220 [CONFIRMED] 物理电源键三段语义（E-154）

- event1/sprd-gpio-keys 三组 KEY_POWER：204 ms、175 ms、1123 ms；与 state.log `Awake→Dozing（16:21:57）→Awake（16:21:58）`、logcat 16:22:06 GlobalActionsItem 展开一一对应。
- 结论：短按=灭屏并重新上锁；再短按=亮屏回锁屏；长按 1.1 s=GlobalActions 电源菜单。E-145 的"注入长按无效"仅说明合成输入局限，物理语义正常。
- 证据：research/NOTES-144.md、research/evidence/2026-12-26/e154_power_key_ev1.log、e154_power_key_state.log、e154_power_key_globalactions.txt。

### C-221 [CONFIRMED] sendevent MT-B 单笔注入可解锁图案锁（E-156）

- `su -c sh draw.sh`（slot0/TRACKING_ID 101/TOUCH_MAJOR/PRESSURE/BTN_TOUCH + 逐点 X/Y+SYN + TRACKING_ID 4294967295 收笔）一次通过，keyguard=false。对比 `input motionevent` 同序列 Gatekeeper error:1（E-153）。
- 推论：E-153 图案序列正确；`input motionevent` 失败源于注入语义，不用于图案锁验证。
- 证据：research/NOTES-146.md、scripts/draw-pattern.sh。

### C-222 [OBSERVED] Android 框架音频播放链路完整可播（E-155）

- MediaPlayer→AudioFlinger(AudioOut_D tid10562)→sprd_pcm→VBC→SC2721 DAC→aw87339_l/r（gpio16/15）全链路启停；Frames written 1,428,480（29.76 s @48k stereo）；PCM RUNNING 且 DMA 推进（delay 1840/avail 80），无 xrun。
- 对比 C-216 区间：tinyplay 直写 ALSA 卡死（avail 恒 1920、dma_used_total_cnt 0）→ 必须走框架。
- 人耳可闻性 PENDING（等用户确认）。
- 证据：research/NOTES-145.md、research/evidence/2026-12-26/e155_dmesg_play2.txt。

### C-223 [CONFIRMED] Android 框架录音链路可用（E-157）

- Camera2 VIDEO_CAMERA（MediaRecorder/AudioSource.MIC）录制期间 AudioFlinger 新建 RECORD input thread（AudioIn_26 tid 23945，IO 38，Standby no，44.1 kHz mono PCM16，HAL 1920），录制前后 Standby yes；Frames read 314,880（≈7.14 s）。
- mp4 含 soun trak（mp4a，stsz 265 样本）；内核 dmesg 68136.002 Capture rate [48000] → 68136.108 ADC On → 68143.317 ADC Off（run1 67954.128/67964.588 同型，另见 Set AUX MIC->ADCR Switch On）。
- 对比：tinycap 直写 ALSA root 下 Captured 0 frames、裸 open /dev/snd/pcmC0D0c Permission denied（与 E-151 tinyplay 卡死同型）→ 录音同样必须走框架。
- 证据：research/NOTES-147.md、research/evidence/2026-12-26/e157_framework_record_chain.txt。

### C-224 [CONFIRMED] 麦克风-扬声器声学回环可闻（E-158）

- 播放 E-138 melody（volume stream3=8/15）同时用相机录影：录音 volumedetect mean **-32.8 dB** / max **-11.7 dB**（peak 8548≈26% FS，rms 746.6）；同条件播放暂停对照 mean **-65.7 dB** / max **-36.1 dB**。
- 差值 +32.9 dB（mean）/ +24.4 dB（peak），每 0.5 s RMS 在 31.1–63.7 dB 起伏（音符结构）→ 内置麦确实拾到扬声器输出。
- 局限：每 0.5 s 主峰 414–1678 Hz 跳动、谐波饱和（近场高声压+AGC），基频不可解析，不能据此测音高/THD；INFO：E-155 播放链路的人耳确认仍由用户独立给出。
- 证据：research/NOTES-147.md、research/evidence/2026-12-26/e158_mic_speaker_loopback.txt。

### C-225 [CONFIRMED] 相机真实出帧（stock 内核 + Android Camera2 HAL）（E-159）

- STILL_IMAGE_CAMERA 单次快门产出 IMG_20261226_181452.jpg **2,188,276 B**，SOI ffd8/EOI ffd9 完整，SOF0 **4160x3120**（13 MP），ffmpeg mjpeg Baseline yuvj420p。
- signalstats YMIN 0 / **YAVG 155.729** / YMAX 208 / SATAVG 4.60 → 正常曝光真实场景（非黑帧）。
- 内核日志：sprd,iommuexl3-dcam IOMMU restore → CAM_CORE DCAM fourcc 0x3132564e(NV21) input 4208x3120→output 4160x3120(need_isp 1, scene_mode 1) 与 720x544 预览路径，snapshot is_path_work 0 0 1 0 0/scene_mode 3；SENSOR_CORE mipi open csi successfully；CPP_CORE cpp scale over；sensor id:10 temp 41.7℃。
- 未测：闪光灯、前置、录像 ISP 调优、第三方相机、AE/AWB 标定；sensor 具体型号仍 UNKNOWN（只证明 13 MP 输出）。
- 证据：research/NOTES-148.md、research/evidence/2026-12-26/e159_camera_real_frame.txt、e159_camera_photo_preview.jpg。

### C-226 [CONFIRMED] Android 侧内核 suspend/resume 设备级可用（E-160）

- /sys/power/pm_test=devices + /sys/power/state=mem（root）两轮：suspend entry → freeze(user 0.004 s / tasks 0.002 s) → suspend of devices complete **433.740 / 433.499 ms** → resume of devices complete **35.494 / 35.584 ms** → suspend exit，各 5 s 测试窗自动恢复。
- /proc/uptime 连续（73808.69→74148.08），设备未重启；ADB 在 suspend 期间掉线后 **自动恢复**（无需重插/UDC rebind）。
- 负对照：power 键灭屏仅到 Dozing（stayon 开关两种状态下 uptime 都连续），dmesg 只有 adf/dispc/dsi/dphy/panel resume 与 FTS gesture resume，无 PM suspend entry → USB 在位时 Android 不自动整机 suspend。
- 未测：platform(noirq) 级在 Android（风险同 E-102）、真实长挂起、RTC 唤醒、音频/相机负载下 suspend。
- 证据：research/NOTES-149.md、research/evidence/2026-12-26/e160_android_suspend_resume.txt。

### C-227 [CONFIRMED] Android 侧 platform 级 suspend/resume 通过，ADB 掉线可由 UDC rebind 自愈（E-161）

- pm_test=platform + state=mem：74713.272 suspend entry → devices 434.885 ms → late 3.448 ms → **noirq suspend 12.823 ms** → noirq resume 11.252 ms → early 1.496 ms → devices 34.727 ms → Restarting tasks → 74718.809 suspend exit。
- 触发后 ADB 立即消失，t+3 s 仍无，t+23 s 自动恢复（主机无操作）；预置自愈脚本 `scripts/android-udc-rebind.sh`（sleep 10 → echo > /config/usb_gadget/g1/UDC → echo musb-hdrc.0.auto > UDC）。uptime 连续（74762.51），未重启。
- 与 E-102（recovery）同型：platform 后 ADB 掉线是 USB gadget/FunctionFS 层，不是内核 PM 缺陷。
- 未测：真实长挂起、RTC 唤醒、负载下挂起、连续多轮。
- 证据：research/NOTES-150.md、research/evidence/2026-12-26/e161_android_platform_suspend.txt。

### C-228 [CONFIRMED] 真实 mem 挂起在 USB 在位时 0.62 s 被 mbox/唤醒源打断；RTC alarm 可用（E-162）

- 真实挂起（pm_test=none）：74968.019 entry → devices 432.6 ms → late 3.3 ms → noirq 2.9 ms → **“wake up by mbox_tar_ap（id=5）”** → resume 35.2 ms → exit 74968.643，合计 623.8 ms；uptime 连续。
- 活跃唤醒源：charger_wake_lock、musb-sprd、pm_message_wakelock、sprdwl_keep_wakelock、smsg-3-8、sbuf-5-6-0-rx → 充电器 + USB + WCN + SIPC 在位时无法维持深挂起。
- RTC：/sys/class/rtc/rtc0/wakealarm 可写可清，回读与 /proc/driver/rtc 一致；两次 “RTC ***** interrupt happen”（74979.881/75016.850）证明中断链活着，可作为唤醒源。
- 解释 E-160/E-161：pm_test 5 s 后强制 resume，绕过唤醒源判定，所以能跑完整路径；真实挂起需先解除上述 wakelock/断开 USB。
- 证据：research/NOTES-151.md、research/evidence/2026-12-26/e162_real_suspend_abort_wakeup_sources.txt。
