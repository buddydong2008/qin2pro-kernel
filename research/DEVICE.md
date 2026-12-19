# DEVICE.md — Qin 2 Pro 设备身份与已知事实

> 置信级别见 CLAIMS.md（C-012 起为 2026-12-19 实机只读证据；其它为第三方公开声明）。

## 1. 实机确认（2026-12-19，经 Pi 10.144.144.2 USB adb -d 只读采集）

| 项 | 值 | 证据 |
|---|---|---|
| 产品 / 主板 | DuoQin Qin 2 Pro；board `s9863a1h10`（`ro.boot.hardware=s9863a1h10`）；DT model "Spreadtrum SC9863A Board"、compatible "sprd,sp9863a","sprd,sc9863a" | getprop、dev_dtb.dts、cmdline |
| SoC / CPU | Unisoc SC9863A（SharkL3），ARM64；`/proc/cpuinfo` 8×Cortex-A53 | cpuinfo、DT |
| 内核 | `Linux localhost 4.4.147 #2 SMP PREEMPT Sat Nov 7 11:19:39 CST 2020 armv8l`；编译器 GCC 4.9.x 20150123 (prerelease)，构建主机 `dqbldsvr2@jenkins-4`；kernel sha256 `d8fd3603e968d222fa4d557b5f95a6a36a5c9ed8db5aa07e44b32ac96a53ab39`（来自 raw/small/boot） | uname、/proc/version、bootimg_inspect |
| 系统 | Phh Treble vanilla GSI（`Phh/treble_arm64_bvN/phhgsi_arm64_ab:11/RD2A.211001.002/...:userdebug/test-keys`），Android 11 SDK 30；Magisk 22.0（su uid 0，u:r:magisk:s0）；adb root 不切 uid | getprop、su 采集 |
| Bootloader | 已解锁：cmdline `androidboot.verifiedbootstate=orange androidboot.flash.locked=0`（getprop 的 green/locked=1 为 Magisk 伪装） | /proc/cmdline（su） |
| AVB | 活动 vbmeta（p34）Flags=2（verification disabled）；vbmeta_bak（p35）Flags=0，sha256 `bd46dd13b0472115c2a2893d4fd2af87462a940c07736608f8205f178e25072b` 与 PAC vbmeta 相同；system/vendor/product dm-verity 已关闭 | HANDOVER、vbmeta 检查 |
| 当前 boot | 非原厂：boot v1 + gzip ramdisk（含 .backup/.magisk、init.recovery.s9863a1h10.rc、overlay.d/sbin/magisk*.xz）——recovery+Magisk 修改版；raw/small/boot 36700160 B sha256 `e0a0a46cca7b5aab38b065f78e408ff9fd52cc643e49b2a3ff908e7dc7ee284a` | bootimg_inspect、NOTES-003 §1 |
| 当前内核 cmdline | 含 `lcd_id=ID67191 lcd_name=lcd_rm67191_edo_mipi_fhd lcd_base=9d654000 lcd_size=1440x576 pixel_clock=67000000`、`ltemode=lcsfb rfboard.id=0 rfhw.id=0 crystal=2 32k.less=1 androidboot.mode=apwdgreboot` | /proc/cmdline |
| 显示 | 面板 RM67191（edo_rm67191_mipi_fhd），DT 节点 lcd67191@67191：576×1440，4 lane，24bpp，60fps，clock 979800；背光 sprd_backlight（pwm-backlight，brightness_max 0xf7）；ADF_SPRD + SPRD_GSP 栈 | dev_dtb.dts、dev_runtime.dts、config |
| 触摸 | FocalTech `fts_ts`，i2c-3 地址 0x38（/sys/bus/i2c/devices/3-0038/driver → fts_ts），input0 name fts_ts；DT overlay compatible "focaltech,fts"（reset gpio 0x91, irq gpio 0x90, max-touch 10） | sysfs、input_devices、DTBO |
| 充电/PMIC | fan54015（i2c4@0x6a，fairchild,fan54015_chg）；SC2721 系列（dtb 中 sc2721 节点）；config CHARGER_SC2721/FAN54015/BQ2560X、REGULATOR_SC2721/FAN53555 | config、DTBO、dts |
| 音频 PA | aw87339（i2c5@0x59）与 aw87339_receiver（i2c5@0x58），compatible awinic,aw87339_pa/_receiver；kallsyms 50 条 aw87339_* 符号 | DTBO、kallsyms |
| 指纹 | 运行模块 microarray_fp；DTBO 另有 spi1 Silead,silead_fp 节点但内核无 silead 符号（未加载） | modules、kallsyms、DTBO |
| 按键 | gpio-keys：volumeup gpio 0x7c(code 0x73)、volumedown 0x4c(code 0x72)、voice ap_eic 0x0f(code 0xd5)、power pmic_eic 0x01(code 0x74) | DTBO、input_devices |
| 模块 | sprdwl_ng、sprd_fm、sprdbt_tty（vendor 模块，Wi-Fi/BT/FM）；sprd_vibrator、tcs3430（光线/距离）、microarray_fp、leds_sprd_bltc_rgb、pvrsrvkm | /proc/modules |
| GPU | PowerVR Rogue GE8322（pvrsrvkm，DDK 1.10.5187610 第三方文档；DT gsp "sprd,gsp-r6p0-sharkl3"） | DT、vendor 文档 |
| 存储 | eMMC 64GB：mmcblk0 120,832,000 扇区（61,865,984,000 B）；非 NAND | /sys/block/mmcblk0/size、/proc/partitions（E-004 实测） |
| 分区表 | 36 分区，无 A/B；by-name 路径 `/dev/block/platform/soc/soc:ap-ahb/20600000.sdio/by-name/`（完整表见 §2） | device_sizes.txt、partitions |
| 无线 ADB | 当前 offline；USB `sys.usb.config=adb`；Pi 上另有无关设备 10.144.144.7:5555（PLK110）、10.144.144.11:5555（lineage_chime）→ 必须 `adb -d` | adb devices |
| 设备外壳/型号串 | 序列号、IMEI、MAC 在 `qin2pro-local/Qin2Pro_HANDOVER.md` 与采集日志中，勿入公库 | — |

## 2. 实机分区表（36 分区，by-name 名称 / mmcblk0pN / 字节）

完整列表（来自 device_sizes.txt / partitions 与 by-name 映射；p36 userdata 取自 /proc/partitions 56467439 KiB×1024 B；2026-12-19 E-004 实测 mmcblk0 总 120,832,000 扇区 = 61,865,984,000 B，64GB eMMC）：
```text
p1  prodnv          5242880     p19 gpsbd            1048576
p2  miscdata        1048576     p20 wcnmodem        10485760
p3  recovery        41943040    p21 persist          2097152
p4  misc            1048576     p22 l_modem         26214400
p5  trustos         6291456     p23 l_deltanv        1048576
p6  trustos_bak     6291456     p24 l_gdsp          10485760
p7  sml             1048576     p25 l_ldsp          20971520
p8  sml_bak         1048576     p26 pm_sys           1048576
p9  uboot           1048576     p27 boot            36700160
p10 uboot_bak       1048576     p28 dtb              8388608
p11 uboot_log       4194304     p29 dtbo             8388608
p12 logo            3145728     p30 system        3145728000
p13 fbootlogo       3145728     p31 cache          157286400
p14 l_fixnv1        2097152     p32 vendor         419430400
p15 l_fixnv2        2097152     p33 product        104857600
p16 l_runtimenv1    2097152     p34 vbmeta           1048576
p17 l_runtimenv2    2097152     p35 vbmeta_bak       1048576
p18 gpsgl           1048576     p36 userdata      57822658048
```
根文件系统 cmdline：`root=/dev/mmcblk0p30 rootfstype=ext4 ro rootwait`。

## 3. 运行配置（/proc/config.gz，sha256 `d5cd8a5c...`，3296 键 / enabled 1192）

- 触摸：`CONFIG_TOUCHSCREEN_ADAPTIVE=y`、`CONFIG_TOUCHSCREEN_ADAPTIVE_VENDOR_FOCALTECH=y`；无 FTS_V2_2/FTS_V3 键（但实际驱动 fts_ts，见 §1 与 NOTES-003 §4/§5）。
- 显示：`ADF=y`、`ADF_SPRD=y`、`SPRD_GSP=y`、`DRM=y`、`DRM_BRIDGE=y`、`BACKLIGHT_PWM=y`、`FB_SPRD=n`；无 DRM_SPRD/DRM_MIPI_DSI。
- 充电/电源：`CHARGER_SC2721=y`、`FAN54015=y`、`BQ2560X=y`、`REGULATOR_SC2721=y`、`FAN53555=y`。
- 无线：`WLAN=n`、`SPRD_SIPC_SWCNBLK=y`（Wi-Fi 为 vendor 模块 sprdwl_ng）；USB_MAC 未设。
- 音频：`SND_SOC_SPRD_R1P0V3_SC2721=y`、`VBC_R1P0V3=y`。
- 工具/调试：`IKCONFIG=y`、`IKCONFIG_PROC=y`、`LOCALVERSION=""`、`PREEMPT=y`、`HZ=250`、`ARM64=y`、`SOC_SHARKL3=y`、`SPRD_DEEPSLEEP_SHARKL3=y`、`KALLSYMS=y`、`KALLSYMS_ALL is not set`、`MODULES=y`、`MODULE_SIG=n`。
- 与 Hadenix 候选 A 的最接近 defconfig 为 sprd_BY_A1_EU_Alpha_sharkl3_defconfig（对称差 enabled 29 项）——不能原样当原厂配置。

## 4. DTB / DTBO 硬件节点（设备本机，作为板级输入）

- 基础 DTB：设备 FDT 150305 B sha `4584d71b...`（`dev_dtb.dts` 6318 行）；PAC FDT 150337 B sha `97cdb5f3...`（差异 2 处：chg-end-cur 0x50 vs 0x78、trickle-timeout 仅 PAC 有）。
- DTBO：entry FDT 5869 B sha `3560bb2b...`（`dev_dtbo.dts` 222 行）；dev 与 PAC 相同。
- 运行时合并 FDT：281377 B sha `629f055a...`（`dev_runtime.dts` 210837 B）。
- 主要节点：`lcd67191@67191`（576×1440 面板）、`sprd_backlight`、`focaltech-touchscreen@38`、`fan54015_chg`、`aw87339@59`/`aw87339_receiver@58`、`aw3641@0`（flash）、`gpio-keys`、`spi-ir`（Silead,silead_fp）、`ddr_dfs`、`sprd,gsp-r6p0-sharkl3`、sc2721 系列节点、`sprd,dsi-controller`（dsi@63100000）、`sprd,dsi-phy`、audio codec 等。

## 5. U-Boot / pstore（历史残留，非当前冷启动证据）

- U-Boot 2015.07（Mar 24 2020）：merge_dtbo offset 0x20 size 0x16ed（5869）；`rm67191 read id failed!`；`calc DPI_CLK_SRC failed, use default`；`lcd start init time:1392ms`；`lcd init consume:302ms`；backlight on 1694ms；fan54015 i2c4 init；RPMB 4194304。
- pstore console-ramoops-0 804 B：sysdump 开关记录 + 尾部 `Internal error: : 96000010 [#1] PREEMPT SMP`（11786.031237，无栈）。
- 当前 dmesg 仅 t≈13161 s 之后 2374 行（200623 B），冷启动 probe 日志缺失。

## 6. 第三方公开声明（未全部由本机复核，仅作线索）

| 项 | 值 | 来源 |
|---|---|---|
| 出厂系统 | Android 9（PPR1.180610.011 等） | twrpdtgen 分支名、社区 |
| 分区（第三方声明） | 与实机一致：boot 36700160、recovery 41943040、system 3145728000、cache/vendor/product 等 | KevinXu07 BoardConfig.mk:76-90 |
| boot 封装 | header v1，base 0x0，kernel_offset 0x8000，ramdisk_offset 0x05400000，second_offset 0x00f00000，tags_offset 0x100，pagesize 2048 | KevinXu07 BoardConfig（与设备 boot 解析一致） |
| 硬件端口 | 触摸 tap-to-wake sysfs 节点 .../i2c-3/3-0038/fts_gesture_mode | Kscope BoardConfig.mk:44（已实机证实驱动名 fts_ts） |
| GPU | PowerVR GE8322，DDK 1.10.5187610 | KevinXu07 文档（第三方） |
| 原厂 4.4.147 recovery44 | KevinXu07 称保留原厂 recovery 通道 | kx_README_qin.md（未验证） |

## 7. 已否证 / 不可用
- `nos1609/qin2pro_devicetree_recovery` 实为 Realme RMX3231/RMX3235 树（C-006）。
- KevinXu07 BoardConfig 的 `TARGET_BOARD_PLATFORM_GPU := mali-g8mp2` 与 PowerVR 冲突，不采用（C-005）。
- `device-backup/boot-active.img`/`boot-trim.img`/`dtb-active`/`dtb-trim` 由 adb exec-out 文本模式损坏，禁止作为证据（C-013）；2026-12-19 E-012 已改用 base64 流式只读重拉当前 boot 为 `boot-current-readonly.img`（sha `e0a0a46c…`，见 §10），旧文件仍禁用。

## 8. UNKNOWN（下一步需材料/操作）
- 原厂 Android 9 内容已确认两套：PAC v1.1.8 为 Qin 2 Pro build 251（2020-11-06，user/release-keys，C-023）；q2p 国际版包为 SPRD build 12117（2020-03-23，user/release-keys，C-027），后者与设备当前 vendor/product 内容、dtb/dtbo/vbmeta/l_modem 一致（C-028）。两者是不同构建，不能混用；设备当前内核 #2（2020-11-07）与两套原厂 kernel 的关系未明；整套包在 eMMC 现网分区下如何/能否写入（重分区、NV 备份、ResearchDownload 行为）未验证（C-025/C-026）。
- 冷启动 probe 日志（dmesg 早期/串口/pstore）——需用户授权后只读重启或串口抓取。
- focaltech_touch V2_2 与 V3 哪个与设备二进制一致（需差异符号/反汇编/固件版本）。
- aw87339 驱动源码来源（Hadenix 缺失）；指纹 silead 是否在其它 SKU 使用。
- pstore `Internal error 96000010` 的完整调用栈与触发原因（历史残留）。
- 刷机/救砖协议：仅知 Spreadtrum PAC 通用流程；针对本机由解锁状态经 fastboot 写 boot/dtbo 等可行性、以及 ResearchDownload 仅 eMMC/正确 XML 的恢复方案需另行确认（默认不写实机）。E-012 后恢复链仍未确认，P3 写 boot 请求见 `handoff/P3-REQUEST.md`；未写、未重启。

## 9. E-005：q2p 国际版固件包（build 12117）与设备匹配（2026-12-19）
- 私有包：Pi `/home/pi/spd-tools/q2p国际版系统.zip`（1,473,412,138 B，sha `5390e279…`），含 `q2p/s9863a1h10_Natv-user-gms_SHARKL3_9863A_9.pac`（3,551,458,525 B，sha `f3ad3d4e…`）、ResearchDownload R23.19.3301、SPRD_NPI_USBDriver_1.4；解包在 `/home/pi/spd-tools/q2p-intl/`。
- 身份：system/vendor/product 三层指纹 `SPRD/s9863a1h10_Natv/s9863a1h10:9/PPR1.180610.011/12117:user/release-keys`，Android 9/SDK 28/user/release-keys，构建 2020-03-23 17:15:59 CST；product `ro.carrier=oversea`，locale en-US；boot/recovery kernel 4.4.147 #1 Mar 23 2020（sha `9b3e411b…`）。
- 与现机：dtb `6367f216…`、dtbo `64387c31…`、vbmeta `bd46dd13…`、l_modem `92ca9bd8…` 与设备只读备份逐字节相同；设备 vendor/product build.prop 与包内一致。展树：product 内容相同；vendor 仅设备侧修改 `fstab.s9863a1h10`（`encryptable=aes-256-xts` vs 原厂 `fileencryption=aes-256-xts`，2024-06 改动）并多 3 个用户文件（去 Data 加密挂载 zip、test.txt、v2rayNG apk）。⇒ 当前 vendor 层是 build 12117 stock、非国内 build 251。
- 风险线索（未验证）：两版 XML 的 IMEI 项均为 `BackupFlag use=0`，校准项 use=1；包内无逐机 l_fixnv/l_runtimenv，只有通用 VSIM NV。仅靠包不能恢复设备唯一 IMEI；整包写入的 NV/IMEI 行为 UNKNOWN，未运行工具、未刷写。
- 已知异常：l_modem 的 AVB hash 描述符不匹配在国际版、国内 PAC、现机备份三处共有（签名结构通过），不能当作国际版独有篡改或 IMEI bug 归因（C-030）。

## 10. E-012：当前 boot 只读备份与 P3 候选静态封装（2026-12-19）
- 当前 boot：经 Pi ssh → 无线 adb → `su -c` 只读读取 `/dev/block/by-name/boot`，设备端 `blockdev --getsize64`=36,700,160，`sha256sum`=`e0a0a46cca7b5aab38b065f78e408ff9fd52cc643e49b2a3ff908e7dc7ee284a`；以 `base64` 流式拉取（50,221,274 B）并在本地解码为 `boot-current-readonly.img`（36,700,160 B，sha 一致；与既有 raw/small/boot 哈希一致），副本在本地 `device-backup/` 与 Pi `/home/pi/spd-tools/qin2pro/device-backup/`。
- Header/载荷：boot v1/page 2048/header 1648；kernel_size 17,357,464（inner sha `d8fd3603…`，banner 4.4.147 #2 Sat Nov 7 11:19:39 CST 2020）；ramdisk_size 7,202,610（sha `05a40aad…`，gzip 有效，解压 14,300,620 B，含 Magisk 文件）；recovery_dtbo_size 5,933（sha `67523e7b…`）；cmdline `console=ttyS1,115200n8 buildvariant=user`；末尾 64 B AVBf footer（original_image_size 24,569,856、vbmeta_offset 24,571,904、vbmeta_size 2,112）。active vbmeta 备份 flags=2（verification disabled），bootloader 曾观测 unlocked/orange；unsigned boot 是否被接受 UNKNOWN。
- E-012 P3 候选（仅 boot，私有）：`qin2pro-local/E-012/boot/boot-qin2pro-e012-e010kernel-unsigned.img`，36,700,160 B，sha256 `109eb4b1a476ac53430189279e7a488b88ec3685531d74e630342936edc51c00`；仅替换 kernel 为 E-010 Image（17,304,800 B，sha `a9e0c502…`），重算 ramdisk/recovery_dtbo 偏移（17,307,648 / 24,510,464），保留 ramdisk 与 recovery_dtbo 哈希，去除嵌入 vbmeta/AVB footer，保留 stock header id；未刷写/未重启/未启动（C-048/C-049、H-023）。
- 恢复链：fastboot/下载模式可用性、仅写 boot 的回退方式、ResearchDownload NV/IMEI 行为均未确认；等待用户回复 `handoff/P3-REQUEST.md`（A/B/C）；当前无写/重启授权。
