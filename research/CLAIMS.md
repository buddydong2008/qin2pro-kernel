# CLAIMS.md — 可追踪主张

状态：OBSERVED（直接观测）/ INFERRED（推断）/ HYPOTHESIS（假设）/ CONFIRMED / REFUTED / UNKNOWN。
CONFIRMED 仅用于与主张匹配的直接证据。2026-12-19 更新：已取得 Qin 实机只读证据、第三方 PAC 解包物证与设备 /proc/config.gz，见 C-012 起。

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

## C-014 [OBSERVED] PAC v1.1.8（by Sillage）为第三方打包，与实机不匹配处多处；不能整包刷
- 主张：PAC 头 CRC 0xf8bc MATCH（unpac data_crc 不一致为 32 位截断 bug，独立重算 0x5e0d MATCH）；XML FlashTypeID=1(NAND) vs 实机 eMMC；XML system 4096 MB / logo 20 MB vs 实机 system 3000 MiB / logo 3 MiB；system.img 4,227,117,056 B > 实机 system 分区 3,145,728,000 B；prodvn 为空 ext4、persist 全零；NV/IMEI 为另一号段；含 SPLoader Block id splloader 不在 XML 分区表。PAC boot kernel #1（sha `2f176076...`）与设备 boot kernel #2（`d8fd3603...`）差 122 字节。
- 证据：本地 `qin2pro-local/Qin2Pro_HANDOVER.md`（私有，不入库）§PAC；`qin2pro-local/logs/device/uboot_log.printable.txt`；`qin2pro-local/work/dts/pac_dtb.dts` 与 dev_dtb.dts 差异。
- 反证/替代：PAC 的 vbmeta（sha bd46dd13...）与设备 vbmeta_bak 一致、DTBO 前 5933 B 一致、boot header 字段与设备形式一致 → 可作部分组件参考，但不是可刷的原厂整包。哪个 kernel（#1 vs #2）更接近原厂 Android 9 为 UNKNOWN。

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
