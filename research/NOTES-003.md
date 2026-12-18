# NOTES-003 — E-003 实机只读取证 + 源码基线匹配（2026-12-19）

> 历史记录：本文件是 E-003 当时结论，其中把 PAC 判为“第三方打包、非原厂”的部分已被 `research/NOTES-004.md` 纠正（C-014 REFUTED as stated；C-023 CONFIRMED 原厂构建 251）。保留原文以便回溯。

```text
实验 ID / 日期 / 当前 commit: E-003 / 2026-12-19 / 主仓库 2609efa + 本文件提交
主假设及可证伪条件: H-001 — 设备当前运行内核（4.4.147）与候选 A（Hadenix 4.4.147，ZTE SharkL3）共享 Unisoc 4.4.147 BSP 主体；若设备 config、kallsyms 文本符号、DT compatible 与 A 无显著重叠，或关键子系统实现完全不同，则反证或改写为不适用
对照组及已知状态: 设备运行内核（build #2, Sat Nov 7 11:19:39 CST 2020, gcc 4.9.x 20150123 prerelease）；候选 A 树 @02656cbf；PAC by Sillage（第三方打包，内核 build #1, Fri Nov 6 14:02:38 CST 2020）
唯一因果变量 / 其余组件是否哈希相同: 不适用（只读取证与静态比对；未构建、未刷写）
原厂/实验镜像 SHA-256 与大小: 设备 raw/small/boot e0a0a46c... 36700160 B；PAC boot ee2bd8c9...；PAC recovery c6ab4836...；PAC dtb 7ef51489...；PAC dtbo 1c433334...；PAC vbmeta bd46dd13...；运行时 FDT 629f055a... 281377 B；设备 config d5cd8a5c... 108482 B（完整清单见 research/MANIFEST.md 与 evidence/2026-12-19/SHA256SUMS）
构建环境、命令、退出码: 未构建。Python 3.14（Windows）跑 scripts/bootimg_inspect.py、scripts/config_diff.py、scripts/symcmp.py，exit 0；Pi 上 dtc 反编译
操作与真实设备身份/分区（脱敏）: 仅只读采集。Qin 2 Pro s9863a1h10，经 Pi（10.144.144.2）USB adb -d 访问；adb shell shell uid 2000，su -c id 经 Magisk 为 uid 0（u:r:magisk:s0）。未写入任何分区、未重启
预期结果: 若 A 是合适基线，设备 config 与 A 的 defconfig 大部分一致；设备 kallsyms 中能命中 A 的显示/DSI/触摸/充电驱动文本符号；板级差异体现在 DTS、面板参数、驱动缺口与配置符号
实际观察与完整日志链接: 见下各节；证据文件位于 research/evidence/2026-12-19/（dev_dtb.dts、dev_dtbo.dts、dev_runtime.dts、pac_dtb.dts、pac_dtbo.dts、uboot_log.printable.txt、pstore-console-ramoops-0.txt、device_sizes.txt、device_modules.txt、device_input_devices.txt）和 kernel/configs/qin2pro-device-4.4.147.config
结论: PASS（只读取证与 P1 基线条件通过；H-001 获支持但需适配；尚未构建/启动）
替代解释 / 局限: dmesg 环缓冲仅 t≈13161 s 之后（2374 行 200623 B），缺冷启动 probe；pstore console 仅 804 B 尾部且栈缺失；kallsyms 只含文本符号（CONFIG_KALLSYMS_ALL=n），未命中的多为数据/结构体，标识符命中率偏低不等于代码不匹配；未对设备内核二进制做反汇编/符号表级比对；无法仅凭版本字符串判断设备 #2 与 PAC #1 哪个更接近原厂
回退结果: 不适用
下一步: 见文末；进入 P2 前先固化构建配置方案、设备 DTB 编译与驱动缺口（aw87339/触摸符号映射）调研
```

## 1. 实机状态与镜像（只读）

- 连接方式：Pi 10.144.144.2 上 `adb devices -l` 显示 USB 设备 `(no serial number) device ... model:Phh_Treble_vanilla device:phhgsi_arm64_ab`，另有 `10.144.144.11:5555` 与 `10.144.144.7:5555` 两台无关设备 → 一律用 `adb -d`。sys.usb.config=adb。
- 系统：Phh Treble vanilla GSI，Android 11 / SDK 30，userdebug/test-keys；Magisk 22.0（`su -c id` = uid 0）；adb root 不切换 uid。
- 内核：`uname -a` = `Linux localhost 4.4.147 #2 SMP PREEMPT Sat Nov 7 11:19:39 CST 2020 armv8l`；`/proc/version` 编译器 `gcc version 4.9.x 20150123 (prerelease) (GCC)`，构建主机 `dqbldsvr2@jenkins-4`。
- Bootloader：`/proc/cmdline`（su 读取）含 `androidboot.verifiedbootstate=orange androidboot.flash.locked=0 androidboot.mode=apwdgreboot`（getprop 的 green/locked=1 为 Magisk 伪装）；cmdline 同时含 `lcd_id=ID67191 lcd_name=lcd_rm67191_edo_mipi_fhd lcd_base=9d654000 lcd_size=1440x576 pixel_clock=67000000 ltemode=lcsfb rfboard.id=0 rfhw.id=0 crystal=2 32k.less=1`。
- 设备 boot 分区（raw/small/boot，36700160 B，sha256 `e0a0a46c...`）：boot header v1，page 2048，OS version raw 0x12000133；kernel_size 17357464，kernel sha256 `d8fd3603e968d222fa4d557b5f95a6a36a5c9ed8db5aa07e44b32ac96a53ab39`；ramdisk_size 7202610 @17360896（gzip，解压 14300620 B，sha256 `f43e1e85...`，171 个 cpio 项，含 `.backup/.magisk`、`init.recovery.s9863a1h10.rc`、`overlay.d/sbin/magisk*.xz`）→ **设备当前 boot 是 recovery+Magisk 修改版，不是原厂 boot**。
- PAC（`Qin2Pro_Ver1.1.8_by_Sillage.pac`，4,987,432,615 B，sha256 `04c213ec...`）：头 pac_version BP_R2.0.1，35 条（29 type1 + 5 type0 + 1 XML）；头 CRC 0xf8bc 匹配；`unpac check` 的 data_crc 不一致为 unpac 32 位 size 截断 bug（独立 pac_crc.c 重算 0x5e0d 实际匹配）；XML 36 分区 / 34 File / 29 文件 / 4 操作（EraseUBOOT、EraseUBOOTLOG、FLASH_LTE、EraseMisc）。
- PAC 为第三方打包，**不可整包刷**：XML FlashTypeID=1(NAND) 与实机 eMMC 不符；XML system 4096 MB、logo 20 MB，实机 system 3000 MiB（3145728000 B）、logo 3 MiB（3145728 B）；PAC 解出的 system.img 4,227,117,056 B 超过实机 system 分区；NV/IMEI 是另一组号段；prodvn 展开为空 ext4、persist 全零。详见本地 `qin2pro-local/Qin2Pro_HANDOVER.md`（含 IMEI/MAC，私有，不入库）。
- PAC boot kernel（#1, Fri Nov 6 14:02:38 CST 2020，sha256 `2f176076...`）与设备 boot kernel（#2, Sat Nov 7 11:19:39 CST 2020，sha256 `d8fd3603...`）122 字节差异，未逐字节分类；**哪个更接近原厂 Android 9 固件为 UNKNOWN**。PAC boot ramdisk_size=0；PAC recovery ramdisk_size=6728547（gzip，sha256 `13adda79...`），recovery_dtbo_size=5933（与 DTBO FDT 一致）。
- AVB：PAC vbmeta flags=0（sha `bd46dd13...`），实机 p34 活动 vbmeta flags=2（verification disabled），p35 vbmeta_bak flags=0 且与 PAC vbmeta 一致；AVB 离线产物 tos-noavb / tos-noavb-bsp-bypassed 未刷入。

## 2. 损坏备份（反面证据，禁止用于分析）

- `device-backup/boot-active.img`（36,781,224 B）与 `boot-trim.img`（36,700,160 B），以及 dtb-active/dtb-trim 等单拉副本，由 `adb exec-out su -c cat` 造成 0x0A→0x0D0A 文本模式膨胀（+81,064 B）而损坏；ramdisk 头为 `ff 00...` 而非 gzip。
- 唯一有效备份：Pi 上 `device-backup/q2small.tgz`（31 分区 + sizes.txt，57,109,282 B，sha256 `63ff1f08...`），本地提取为 `qin2pro-local/device-backup/raw/small/*`。所有二进制取证通过 tar 传输而非 adb 文本管道。

## 3. 分区表（实测，36 分区）

见 research/evidence/2026-12-19/device_sizes.txt 与 research/DEVICE.md 表。摘录：boot 36700160 B（mmcblk0p27）、dtb 8388608 B（p28）、dtbo 8388608 B（p29）、system 3145728000 B（p30）、cache 157286400 B（p31）、vendor 419430400 B（p32）、product 104857600 B（p33）、vbmeta 1048576 B（p34）、vbmeta_bak 1048576 B（p35）、userdata（p36）。by-name 位于 `/dev/block/platform/soc/soc:ap-ahb/20600000.sdio/by-name/`。分区无 A/B 槽位命名。

## 4. 运行 config 与 Hadenix defconfig 比对

配置原文：`kernel/configs/qin2pro-device-4.4.147.config`（/proc/config.gz 解压；108482 B，4156 行，sha256 `d5cd8a5c0e3d24513a83f77650dd8690b38d6b047a0450482f700f8931bb0169`）；3296 个 CONFIG 键，enabled(y/m)=1192（y=1190，m=2），not set 2040 行。

复现命令（Windows Python 3.14，exit 0）：
```text
python scripts/config_diff.py kernel/configs/qin2pro-device-4.4.147.config research/evidence/2026-12-19/hx_defconfig_A1_EU
python scripts/config_diff.py kernel/configs/qin2pro-device-4.4.147.config research/evidence/2026-12-19/hx_defconfig_sharkl3
```

| 对照 defconfig | 对照 enabled | 设备 enabled 独有 | 对照 enabled 独有 | 公共 enabled 值不一致 |
|---|---|---|---|---|
| sprd_BY_A1_EU_Alpha_sharkl3_defconfig | 1215 | 3 | 26 | 0 |
| sprd_sharkl3_defconfig | 1223 | 11 | 42 | 0 |

- 设备独有（vs A1_EU，3 项）：`CONFIG_CPU_FREQ_TIMES`、`CONFIG_TOUCHSCREEN_ADAPTIVE`、`CONFIG_TOUCHSCREEN_ADAPTIVE_VENDOR_FOCALTECH`。
- A1_EU 独有（26 项 enabled，节选）：ZTE 专属 `BATTERY_CAPACITY_LEARNING`、`HMX_DB`、`PN5XX_NFC`、`SECURITY_SELINUX_POLICYPROC`、`TOUCHSCREEN_HIMAX_*`、`TOUCHSCREEN_SYNAPTICS_DSX_*`、`USB_MAC`、`VENDOR_CONFIG_HELPER`、`ZTE_LCD_*`（14 项）、`ZTE_TOUCHSCREEN`。
- A1_EU defconfig 原文：:1516 `# CONFIG_TOUCHSCREEN_ADAPTIVE is not set`；:1533 `# CONFIG_TOUCHSCREEN_FTS_V3 is not set`；:1534 `# CONFIG_TOUCHSCREEN_FTS_V2_2 is not set`。sharkl3 defconfig 原文 :1506-1508 ADAPTIVE=y / ADAPTIVE_VENDOR_FOCALTECH=y / MSTAR=n。
- 设备 config 中触摸仅 `CONFIG_TOUCHSCREEN_ADAPTIVE=y`、`CONFIG_TOUCHSCREEN_ADAPTIVE_VENDOR_FOCALTECH=y`，没有 FTS_V2_2 / FTS_V3 键；但运行内核的实际驱动是 `fts_ts`（见 §5）。Hadenix 树 `adaptive-ts/Kconfig:5 config TOUCHSCREEN_ADAPTIVE`、`adaptive-ts/Makefile:2-5` 编译的是 `ats_*.o`，`zte_touchscreen/Kconfig:18 config TOUCHSCREEN_FTS_V2_2` / `Makefile:6` 才编译 `focaltech_touch_V2_2/`。⇒ **Qin 原厂 config 的符号映射不等同 Hadenix 树；直接拿设备 config 在 Hadenix 树上构建会选错触摸驱动**。
- 显示栈设备 config：`CONFIG_ADF=y`、`CONFIG_ADF_SPRD=y`、`CONFIG_SPRD_GSP=y`、`CONFIG_DRM=y`、`CONFIG_DRM_BRIDGE=y`、`CONFIG_BACKLIGHT_PWM=y`，无 DRM_SPRD/DRM_MIPI_DSI，FB_SPRD=n；与 Hadenix A1 Alpha 一致。
- 结论（OBSERVED）：候选 A（A1_EU 或 sharkl3）与设备 config 在 enabled 集上最接近 A1_EU（对称差 29），但不能原样当原厂 config；须以设备 config 为目标做适配（touch → FTS_V2_2/FTS_V3 与 ADAPTIVE 选项的取舍、移除 ZTE 专属项等）。

## 5. 驱动符号匹配（kallsyms vs Hadenix 源码）

设备 kallsyms：`qin2pro-local/logs/device/kallsyms`，48809 个 t/T；`CONFIG_KALLSYMS=y` 但 `KALLSYMS_ALL` 未设（无数据符号）。复现命令：`python scripts/symcmp.py <kallsyms> C:/Users/drq-b/dsh/qin2pro-kernel-tree <label> <glob> <prefixes>`。

| 驱动（Hadenix 路径） | 源文件数 | 源标识符 | 命中 kallsyms | 备注 |
|---|---|---|---|---|
| focaltech_touch_V2_2（zte_touchscreen/focaltech_touch_V2_2） | 16 | 239 | 75 | 命中 fts_create_sysfs、fts_driverinfo_show、fts_dumpreg_store、fts_ex_mode_*、fts_flash_*、fts_pram_init、fts_crc16_calc_host、fts_fwupg_check_fw_valid 等 |
| focaltech_touch_v3（zte_touchscreen/focaltech_touch_v3） | 14 | 256 | 69 | 与 V2_2 大量同名函数；未命中多为变量/结构体 |
| adaptive-ts（drivers/input/touchscreen/adaptive-ts） | 12 | 125 | 0 | ats_*、ts_probe、ts_i2c_* 无任何命中 |
| panel-if（adf/sprd/drv/panel-if 等） | 13 | 54 | 27 | mipi_dsi_dcs_write/read、mipi_dsi_send_cmds、mipi_dsi_set_work_mode、mipi_dphy_* 等命中 |
| dsi（adf/sprd/drv/dsi） | 12 | 206 | 188 | dsi_bta_en、dsi_cmd_mode、dsi_core_register、dsi_dpi_* 等 |
| disp adf core（adf/sprd/core + dispc/*.c） | 24 | 217 | 86 | adf_*、adf_hotplug_notify_connected、dispc_bg_color 等 |
| fan54015（drivers/power/fan54015*.c） | 2 | 42 | 26 | fan54015_probe、enable_chg、get_chg_status、otg_enable、resume 等 |

- 设备 sysfs：`/sys/bus/i2c/devices/3-0038/driver -> .../bus/i2c/drivers/fts_ts`；`/proc/bus/input/devices` input0 name `fts_ts`（event0），另有 sprd-gpio-keys（event1）、sprdphone Headset Jack/Keyboard（event2/3）。
- 设备 kallsyms 有大量 `fts_*` 与 `fts_ts_probe/interrupt/init/remove`，无任何 `ats_*`；触摸实际实现属于 focaltech_touch 系（V2_2 还是 V3 待进一步用差异符号/反汇编判定，两者符号重叠高，仅凭文本符号未能区分）。
- 设备 kallsyms 无 silead 符号；指纹内核模块为 `microarray_fp`（/proc/modules）。DTBO 中虽有 `Silead,silead_fp` spi 节点，运行内核未绑定该驱动。
- **驱动缺口**：Hadenix 整树 `aw87339` 0 命中，而设备 kallsyms 有约 50 个 `aw87339_*` 符号（如 aw87339_probe 类）且 DT overlay 有 `awinic,aw87339_pa`（i2c5@0x59, reset 0x09）与 `awinic,aw87339_pa_receiver`（i2c5@0x58, reset 0x21）。需从其他 SPRD 4.4/4.9 树寻找可移植实现（下一检索任务）。
- 其他加载模块（设备 /proc/modules）：sprdwl_ng、sprd_fm、sprdbt_tty、sprd_vibrator、tcs3430、microarray_fp、leds_sprd_bltc_rgb、pvrsrvkm。

## 6. DTB / DTBO / 运行时 FDT

- `dtb.img`（8388608 B，sha `7ef51489...`）：容器首 4 字节 "SPRD"，FDT 位于 0x800。设备 DTB FDT 150305 B，sha `4584d71bed4dad1c89f70cc017eb61620b8e00247fc5f6f0a7536e69bfccafca`（反编译 `dev_dtb.dts`，205123 B）；PAC dtb FDT 150337 B，sha `97cdb5f34068472a2de150c5a8454846ab110ac9748b7a3eca7ecd9242359214`（`pac_dtb.dts`）。两者仅 2 处差异：充电节点 `chg-end-cur` 设备 0x50 / PAC 0x78；PAC 有 `trickle-timeout=0x1e0` 而设备没有。
- `dtbo.img`（8388608 B，sha `1c433334...`）：DTBO header magic d7b7ab1e，table total 5933（hsize 32, esize 32, cnt 1），entry size 5869 off 64 id 0 rev 0；payload FDT sha `3560bb2b2db030ad36d77d4d469b6ca65d0e8b3815877539bc8596de0ec95c39`（`dev_dtbo.dts`，6421 B）；设备与 PAC 前 5933 B 完全相同。
- 运行时 FDT：`/sys/firmware/fdt` 281377 B，sha `629f055a24fcfb85d28c518cef401447c7ce875f7d82148cdf13164d29157607`，= 150305 + 131072(0x20000) 扩容；反编译为 `dev_runtime.dts`（210837 B）。已合并全部 overlay 节点：sprd_backlight（pwm-backlight，brightness-levels 0x02..0xf7，default 0x21）、aw3641 flash、gpio-keys（volumeup/volumedown/voice/power）、focaltech-touchscreen@38（compatible "focaltech,fts"，reg 0x38，reset-gpio 0x91，irq-gpio 0x90，display-coords 576x1440，max-touch 10）、fan54015_chg（i2c4@0x6a，"fairchild,fan54015_chg"）、aw87339@59 / aw87339_receiver@58（"awinic,aw87339_pa" / "awinic,aw87339_pa_receiver"）、Silead,silead_fp（spi1，en_gpio 0x07）、ddr_dfs 场景频率等。
- 面板节点 `lcd67191@67191`（dev_dtb.dts:4728-4757，dev_runtime.dts:4845）：panel-name "edo_rm67191_mipi_fhd"，4 lane，24 bpp，60 fps，width 68 / height 121 mm，hactive 576，vactive 1440，clock 979800，hbp 25，hfp 45，vbp 50，vfp 180，hsync 14，vsync 6；power-on-seq <0x83 01 05 32 01 05 32 00 05 32 01 0x14>，power-off <0x83 01 05 32 01 05>；init-data 仅 10 字节 [13 78 00 01 11 13 0a 00 01 29]；sleep-in [13 0a 00 01 28 13 78 00 01 10 39 00 00 03 41 5a 0e 23 00 00 02 80 70 39 00 00 03 41 00 2f]；sleep-out [13 78 00 01 11 13 64 00 01 29]；无 oled-backlight。
- 对照：Hadenix `arch/arm64/boot/dts/sprd/lcd/lcd_rm67191_mipi_fhd.dtsi` 同名 panel 但 1080x1920、clock 979800、hbp 36 / hfp 169 / vbp 32 / vfp 32 / hsync 2 / vsync 4，init-data 约 130 条长序列且有 oled-backlight ⇒ **不能直接使用 Hadenix 的面板 dtsi，必须用设备 DTB 作为板级输入**。
- U-Boot log（证据 `uboot_log.printable.txt`，来自设备 uboot_log 分区备份 4194304 B，非零 31602 B）：行 514 `U-Boot 2015.07 (Mar 24 2020 - 11:01:37 +0800)sharkl3`；多次 `fan54015 ...` i2c4 init；`merge_dtbo : offset = 0x20 size=0x16ed`（=5869，与 DTBO FDT 一致）；`[sprdfb][rm67191_readid] rm67191 read id failed!`；`[sprdfb][calc_dpi_clk_src] calc DPI_CLK_SRC failed, use default`；`lcd start init time:1392ms`；`uboot consume time:1265ms, lcd init consume:302ms, backlight on time:1694ms`；`splashimage addr ... fb size 0xcc800`；`uboot_set_rpmb_size: rpmb size 4194304`；`init_log_partition_hdr(): init log partition header sucess!`。
- pstore：`/sys/fs/pstore/console-ramoops-0` 804 B（sha `7724d09e...`，13 行）：sysdump paddr 0x85500000 / vaddr ffffffc005500000；`sprd_wdt_probe ANA_REG_GLB_POR_RST_MONITOR=0` ... `=f0`；`sprd_sysdump_write: start!!!` ... `sprd_sysdump_write: end!!!`；最后一行 `11786.031237 c0 6097 Internal error: : 96000010 [#1] PREEMPT SMP`（无调用栈）。pmsg-ramoops-0 32756 B 为二进制日志流。当前 dmesg 仅覆盖 t≈13161 s 之后（200623 B，2374 行），无冷启动 probe/touch/panel 行。
- U-Boot 日志与 pstore 里 `rm67191 read id failed`、`calc DPI_CLK_SRC failed`、`Internal error 96000010` 是**历史残留**（来自之前启动/崩溃），不能据此判断当前启动失败或成功。

## 7. 对基线与 P2 的影响

1. 候选 A 固定为工作基线（Hadenix 4.4.147 @02656cbf）——显示 ADF/DSI/dispc、触摸 focaltech、充电 fan54015 的文本符号在设备运行内核中大量命中，config 与 A1_EU 高度接近；H-001 获支持。**没有任何构建或启动验证**。
2. 不能直接使用 Hadenix 任何 sharkl3 defconfig 作为构建配置：须以设备 `/proc/config.gz` 为唯一目标配置，并解决符号映射差异（Hadenix 树中 ADAPTIVE=y 编的是 ats_*，而设备实际是 fts_ts；需确定 Qin 原厂 config 中的 ADAPTIVE 符号语义，或改用 FTS_V2_2/FTS_V3 并验证）。
3. 不能直接使用 Hadenix 的任何板级 DTS/面板 dtsi；板级输入必须是设备本机 DTB（或由 dev_dtb.dts + dev_dtbo.dts + dev_runtime.dts 整理的 DTS）。
4. 驱动缺口：aw87339 音频 PA 驱动在 Hadenix 树缺失（设备有 ~50 个符号）；需在其他 SPRD 4.4/4.9 内核树检索并移植（记入 HYPOTHESES H-009）。
5. 设备当前 boot 分区是第三方的 recovery/Magisk 启动镜像；无原厂 Android 9 boot/recovery/完整 PAC 作为对照。PAC by Sillage 是第三方打包且整包不可刷，只能作为部分镜像/配置的参考。

## 8. 下一步（最小动作）

- Agent（无需实机）：搜索 aw87339 驱动来源（Sourcegraph/其他 SPRD 4.4 树）；确认 focaltech V2_2 vs V3 差异符号；以设备 config + Hadenix 树准备 P2 隔离构建（先不刷机）。
- 用户：提供原厂 Android 9 固件（真正的原厂 PAC/OTA 或 boot/recovery/dtb/vbmeta）；如需冷启动 dmesg/pstore（当前只有历史尾部），授权一次只读冷重启/串口抓取（默认只读，不擅自重启）。
