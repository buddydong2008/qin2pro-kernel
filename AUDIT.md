# AUDIT.md — 独立审计入口（Qin 2 Pro 内核重建）

- 更新：2026-12-19（E-009：AW87339 v1.3.2 主驱动候选入树构建 0 warning；设备双驱动 sysfs 只读观测；原厂 board hook/receiver 字符串线索；E-008/E-007/E-006/E-005/E-004 结论保持）
- 仓库：https://github.com/buddydong2008/qin2pro-kernel
- 当前 HEAD：见 `git log -1`（E-009 提交；上一提交 `d1b6db6d9cebc4c0351a82369b03a108c1536be4` 为 E-008；此前 70f60ff E-007、52d92be E-006、87971db E-005、51c465c E-004）。
- 当前阶段：**P0 进行中（实机只读证据已取得；两套原厂 Android 9 内容经静态确认：国内 PAC build 251 + q2p 国际版 build 12117；E-006 已完成 AVB 链公钥比对与 ResearchDownload 静态分析：链内公钥 11/11 匹配、full-chain 止于 l_modem，工具配置/字串显示重分区+IMEI 备份风险组合但运行行为未确认；eMMC 整包写入/恢复链/NV 行为未确认）+ P1 条件性通过（候选 A 固定，需适配；E-008 完成 Qin DTS/DTBO 语义重建）+ P2 进行中（E-007 首次构建，E-008 完成 Qin DTS/DTBO、FTS V3 bringup 构建、unsigned boot.img 静态封装；均为构建/静态，未启动/未刷写；E-009 构建 AW87339 主驱动候选，仍为构建/静态）**；**有构建产物与日志（不入公库的大文件/私有产物见 MANIFEST）；无实机刷写、无设备写操作、未重启**。Qin 无线 ADB 已持久化（重启后可用，具体地址不入库）；当前未进行实机写入，无写授权。

## 1. 本轮新事实（E-003，细节见 research/NOTES-003.md）
1. 实机经 Pi 10.144.144.2 USB `adb -d` 在线：Qin 2 Pro s9863a1h10，4.4.147 build #2（Sat Nov 7 11:19:39 CST 2020，GCC 4.9.x），GSI Android 11 + Magisk 22，bootloader 真值 unlocked/orange（cmdline）。
2. 设备当前 boot 分区是 recovery+Magisk 修改版（raw/small/boot sha `e0a0a46c...`），非原厂；`boot-active.img`/`boot-trim.img` 为 adb exec-out 文本膨胀损坏，已弃用。
3. /proc/config.gz 可读（3296 键，enabled 1192，sha `d5cd8a5c...`）：与 Hadenix A1_EU defconfig enabled 对称差 3/26（公共值零不一致），与 sharkl3 差 11/42。
4. 设备运行内核符号（kallsyms，KALLSYMS_ALL=n）与 Hadenix 源码重叠：dsi 188/206、disp adf core 86/217、panel-if 27/54、fan54015 26/42、focaltech_touch_V2_2 75/239、v3 69/256、adaptive-ts 0/125。
5. 触摸实际为 fts_ts（i2c 3-0038，input0 fts_ts）；设备 config 符号是 TOUCHSCREEN_ADAPTIVE/VENDOR_FOCALTECH，但 Hadenix 该符号构建 ats_* 而非 fts_ts ⇒ 符号映射冲突。
6. 面板：设备 DTB lcd67191@67191 为 RM67191 576×1440 定制参数（init-data 10 字节、无 oled-backlight）；Hadenix 同名 dtsi 为 1080×1920 ⇒ 不可复用。
7. 运行时 FDT 281377 B = dev FDT 150305 B + 131072 B 扩容 + DTBO 5933 B（entry 5869 B）合并；overlay 提供 focaltech-touchscreen@38、fan54015_chg、aw87339@59/receiver@58、sprd_backlight、gpio-keys 等。
8. Hadenix 树缺 aw87339 音频 PA 驱动（0 命中）；设备 kallsyms 有 50 条 aw87339_* 符号与 DT overlay 节点；silead 指纹驱动在设备未加载（模块为 microarray_fp）。
9. ~~PAC v1.1.8 by Sillage 为第三方打包、不可整包刷~~ → **E-004 纠正（C-014 REFUTED as stated）**：PAC 内 system/vendor/product 三层 build.prop 一致为 Qin 2 Pro Android 9 build 251 user/release-keys（2020-11-06），无 su/magisk/phh 文件名；镜像有 AVB footer，vbmeta 与设备 vbmeta_bak 完全一致；DTB/DTBO 同源。by_Sillage 仅为 XML 整理者署名。原厂内容身份 CONFIRMED（C-023）；eMMC 整包刷写行为仍 UNKNOWN（C-025/C-026）。
10. U-Boot 日志与 pstore 仅历史残留（rm67191 read id failed、calc DPI_CLK_SRC failed、Internal error 96000010）；当前 dmesg 从 t≈13161 s 开始，无冷启动 probe。

## 1a. E-004 纠正与新增证据（详情见 research/NOTES-004.md、research/evidence/2026-12-19/pac_identity_static.txt）
- 原厂内容：PAC system 4,294,967,296 B sha `8c717ec1…`、vendor 419,430,400 B sha `f343757f…`、product 104,857,600 B sha `5a68e8f1…`，指纹均 `Qin/s9863a1h10_Natv/s9863a1h10:9/PPR1.180610.011/251:user/release-keys`；build date Fri Nov 6 13:48:52 CST 2020（user/release-keys）；vendor board `sp9863a_1h10`/platform `sp9863a`/first_api_level 28。
- 设备为 64GB eMMC（mmcblk0 120,832,000 扇区 = 61,865,984,000 B）；现网 p30 system 3,145,728,000 B、p12 logo 3,145,728 B、p36 userdata 57,822,658,048 B（DEVICE.md 旧表已修正）。
- PAC XML：`FlashTypeID=1`（0=Nor/1=Nand）、NAND_FDL、YAFFS_IMG2、system 4096 MB、logo 20 MB、userdata 0xFFFFFFFF、NVBackup 块（IMEI use=0、部分校准 use=1）；其余 33 分区同现网。FDL2 二进制含 eMMC 代码路径字符串（`The Emmc partition config was used`、`Find gpt header from user partition,emmc was used`、`The Emmc rpmb partition was used` 等），FDL1 含 vddemmccore/vddsdio ⇒ 不能据 NAND 标签断言不可用于 eMMC。
- 仍 OPEN：ResearchDownload 是否按 XML 重分区到 4GB/20MB、是否自动选择 eMMC 模式、NV backup 是否生效；任何实机写入仍需授权。
- 设备当前 vendor 为 SPRD 品牌指纹构建 12117（2020-03-23），与 PAC build 251 同产品不同构建；E-005 已确认设备当前 vendor/product 内容来自 12117 国际版包（见 1b）。

## 1b. E-005：q2p 国际版包静态核查（详情见 research/NOTES-005.md、research/evidence/2026-12-19/q2p_intl_*.txt）
- 用户上传 `/home/pi/spd-tools/q2p国际版系统.zip`（1,473,412,138 B，sha `5390e279…`）；内含 PAC `s9863a1h10_Natv-user-gms_SHARKL3_9863A_9.pac`（3,551,458,525 B，sha `f3ad3d4e…`）、ResearchDownload R23.19.3301、SPRD USB 驱动 1.4；解包在 Pi `/home/pi/spd-tools/q2p-intl/`。
- 内容是 build 12117：system/vendor/product 三层指纹 `SPRD/s9863a1h10_Natv/s9863a1h10:9/PPR1.180610.011/12117:user/release-keys`，Android 9/SDK 28/user/release-keys，2020-03-23 17:15:59 CST；product `ro.carrier=oversea`、locale en-US；boot/recovery 内核 4.4.147 #1 Mar 23 2020（kernel sha `9b3e411b…`；boot ramdisk=0，recovery ramdisk 8,009,714 B gzip）；分区表 36 项与现网同尺寸（system 3GB）；未见第三方 GSI/Magisk/su 文件名。
- AVB 自校验：boot/recovery/dtb/dtbo hash、system/vendor/product sha1 hashtree、l_gdsp/l_ldsp/pm_sys hash 通过；vbmeta 签名结构通过（14,336 B，SHA256_RSA4096，11 个 chain descriptors）。E-006 已做 full-chain follow 与链公钥逐字节比较：两包 11/11 descriptor 公钥与子镜像内嵌公钥一致；full-chain 在 l_modem 因 digest mismatch 中止；仍未锚定 OEM 根 ⇒ “链内自洽”已证，“full-chain PASS/官方来源”未证（C-031/C-032）。
- 与现机匹配：dtb `6367f216…`、dtbo `64387c31…`、vbmeta `bd46dd13…`、l_modem `92ca9bd8…` 与设备只读备份逐字节相同；设备 vendor/product build.prop 与包内一致；debugfs 展树 product 内容相同，vendor 仅设备侧用户改动（fstab `encryptable` vs 原厂 `fileencryption` + 3 个 2024 文件）。⇒ 当前 vendor 层是 12117 stock，非国内 build 251；国际版包对现机 vendor/硬件层的适配证据优于国内 PAC。
- 已知异常：l_modem 的 AVB hash 描述符不匹配在国际版、国内 PAC、现机备份三处共有（签名通过）；不是国际版独有，原因 UNKNOWN（C-030）。
- IMEI/NV：两版 XML 的 IMEI 项均为 `BackupFlag use=0`（校准项 use=1）；国际包无逐机 l_fixnv/runtimenv，只有通用 VSIM NV（nvitem blob 与国内同哈希 `f3dbb4c2…`，deltanv 不同）。仅靠包不能补设备唯一 IMEI；整包刷写是否导致用户听说的“IMEI 无法识别”未验证、未复现、未建立因果（C-029/H-016）。
- 对 P0 的价值：补齐国内 PAC 缺的 build 12117 stock boot/recovery/system/工具（H-015 CONFIRMED 于材料层面）；不能替代国内 build 251、不能补逐机 NV、不能证明官方发行渠道；未刷写、未运行 ResearchDownload、未重启。

## 1c. E-006：AVB 链与 ResearchDownload 静态分析（详情见 research/NOTES-006.md；证据 research/evidence/2026-12-19/avb_chain_*.json、chain_*_verify.log、rd_*.txt）
- **AVB 完整 follow**：两包 `avbtool verify_image --follow_chain_partitions` 均通过 vbmeta、boot（17,360,896 B）、system（sha1 hashtree intl 3,096,010,752 B / domestic 4,227,117,056 B）、vendor（412,729,344 B）、product（103,116,800 B）、dtbo（5,933 B）、recovery（intl 25,376,768 B / domestic 24,096,768 B），随后在 l_modem 报 `sha256 digest of l_modem.img does not match digest in descriptor` 中止；国内剩余 l_ldsp/l_gdsp/pm_sys/dtb 单独 verify 通过（国际版对应四项 E-005 已通过）。l_modem mismatch 三处共有（C-030），原因 UNKNOWN。
- **链公钥比对（新增 scripts/avb_chain_check.py）**：`avbtool --follow_chain_partitions` 不比较父 chain descriptor 与子镜像内嵌公钥；脚本逐字节比较两包 11/11 全部 `key_match=true`（C-032）。顶层公钥 sha256 `7728e30f50bfa5cea165f473175a08803f6a8346642b5aa10913e9d9e6defef6` 未锚定已知 OEM 根（C-031）。
- **ResearchDownload.ini**：国际版 ZIP 条目 `q2p/ResearchDownload_R23.19.3301/ResearchDownload.ini` 22,619 B sha `74223bff…` CRC32 0x5f5f8636 与解包文件字节一致；保存 `Repartition=1`、`Reset=1`、`EraseAll=0`、`[NV] SaveToLocalFlag=0`、`FileNameWithSN=1`；[Download_Packet] 指向国际版 PAC。
- **XML 与 PE 字串**：两包 `NVBackup backup=1`、IMEI `BackupFlag use=0`、多项校准 `use=1`；exe UTF-16LE 明确警告未选备份 IMEI 则 IMEI 被擦除需重写、Erase All Flash 会清校准/IMEI，且有 `Selected repartition,but not any NV item to backup;`；BMAFrame9.dll 含 XML 标签，BMPlatform9.dll 含 `Repartition`/`ForceRepartitionByID`/`RepartitionByID`/`EraseFlash*`/`CheckEmmcPartition`/`NAND_FDL` 等。eMMC 路径字串存在，不能仅凭 XML NAND 标签判不可用（C-025/C-033）。
- **边界**：纯静态、只读；未运行任何 Windows 工具/ResearchDownload、未反汇编到调用路径、未刷写、未重启；IMEI 丢失因果未证实，H-016 仍 OPEN；eMMC 重分区/NV 保留 UNKNOWN。

## 1d. E-007：云端 GCC 4.9 首次可重复构建（详情见 research/NOTES-007.md；证据 research/evidence/2026-12-19/e007_*、logs/E-007/）
- **环境**：用户授权 Windows gcloud 的 johnsmith02439xxxx@gmail.com（项目 cloud-engine-4999，zone us-central1-a），按全局规则经 `cloud-idle/project-build.sh --project qin2pro` 在 los-b1（Ubuntu 22.04 x86_64，8 vCPU，31GiB）隔离目录 `/home/drq-b/projects/qin2pro/{src,out}` 构建；未改默认 gcloud 配置，hold 自动释放。
- **源码/工具链**：Hadenix 4.4.147 @02656cbf；LineageOS `android_prebuilts_gcc_linux-x86_aarch64_aarch64-linux-android-4.9` branch lineage-19.1 commit `5e030eafe024784a73cdf47e6936ac0dbfc763dc`（GCC 4.9.x 20150123 prerelease，`-dumpmachine=aarch64-linux-android`，与两版原厂 banner 一致）；其 `bin/aarch64-linux-android-gcc`/`g++` 仅 shebang 改 `#!/usr/bin/python3`。Ubuntu GCC 11.4.0 首次失败（退出码 2：panic.o/arch/arm64/include/asm/cmpxchg.h:38 -Werror=array-bounds；kernel/fork.c:1594/1678/1690 -Werror=stringop-overflow；mm/swap_state.c:62 -Werror=array-bounds），归因新编译器告警被 4.4 -Werror 放大，未采用其产物（logs/E-007/build-gcc11.log）。
- **配置**：`kernel/configs/qin2pro_stock_defconfig`（= 原厂/设备 config，sha `d5cd8a5c…`，108,482 B）；olddefconfig 后 1,256→1,257 键、1,190→1,191 y，逐键 `onlyB=[CONFIG_SECURITY_SELINUX_POLICYPROC]`、`changed=[]`，其余为 disabled 新符号/改名（67 行 diff）；C-034 确认国内 PAC 内核、国际版内核与设备 /proc/config.gz 的 IKCONFIG 完全一致（文本 d5cd8a5c…，gzip aaec4b21…）。
- **结果**：`make O=... LOCALVERSION= -j$(nproc) Image`、`modules` 退出码 0、0 warning；Image 17,080,928 B sha `0f83a8988a330546366088abfa7d8c9c8b62d10112b38eda955259277d1a7934`（release 4.4.147；内嵌 config 文本 sha `c05ec54a…` 与 `.config` 逐字节相同）；`leds-sprd-bltc-rgb.ko` 266,240 B sha `7ee91716…`、`sprd_vibrator.ko` 234,168 B sha `df1900ff…`，vermagic `4.4.147 SMP preempt mod_unload modversions aarch64`。首次未加 LOCALVERSION= 的 v1 因浅克隆无 tag 得 `4.4.147+`，未采用（sha ab4a871b…）。
- **静态核验**：新增 `scripts/kernel_image_check.py`；E-007 Image magic ARMd@0x38、text_offset=524288、header_image_size=19124224、flags=10、linux_version `4.4.147 ... gcc 4.9.x 20150123 ... #2 SMP PREEMPT Sat Dec 19 04:26:56 UTC 2026`（公开证据脱敏 `<user>@los-b1`）；输出文件 `research/evidence/2026-12-19/e007_build_summary.txt`、`e007_kernel_image_check.txt`。
- **边界**：仅构建层面 PASS（Image+2 模块、静态自洽）；未编译设备 DTS/DTBO/boot.img，未解决触摸映射（H-010）与 aw87339（H-009），未启动/未刷写/未操作设备；Image 字节含时间/用户/主机，未做固定 KBUILD_BUILD_TIMESTAMP 的逐字节复现；P2 门槛未整体通过（H-011 仍 OPEN）。

## 1e. E-008：Qin 板级 DTS/DTBO 语义重建、FTS V3 构建与 unsigned boot.img（详情见 research/NOTES-008.md；证据 e008_*、logs/E-008/）
- **板级 DTS/DTBO**：新增独立 `device/dts/sp9863a-1h10-qin2pro-native.dts`（sha `cb3f07c6…`）与 `...-overlay.dts`（sha `aebe9fe4…`），补丁 `kernel/patches/0001-arm64-dts-sprd-qin2pro-board-and-touch-config.patch`（sha `1a0191a3…`，5222 行）含 `sprd/Makefile`、`sharkl3.dtsi`（`pwms` 从 `pwm@40260020` 改为设备实际 `pwm@40260000`）及两份 DTS/bringup defconfig。`scripts/dts_diff.py` 语义差分（忽略 phandle 数值重编号）：`dev_dtb.fdt` vs `qin_native.dtb`（150,305 B，sha `570e2add…`）653 nodes/653、467 phandles、3421 props、**real_diffs=0**、4 phandle-only；`dev_dtbo.fdt` vs `qin_overlay.dtbo`（5,869 B，sha `6704c44d…`）32 nodes、5 phandles、84 props、**real_diffs=0**。`fdtoverlay` 合并 `qin_merged.dtb`（153,901 B，sha `7a82b573…`）；与设备 runtime FDT 的差异（7 个 `/scproc@f000` 动态子节点、`iq-mem@98100000`、chosen bootargs/initrd、memory/scproc reg）归因 bootloader 动态填充（diff 文件已脱敏 serialno）。覆盖值全部来自设备 `dev_dtb.dts`/`dev_dtbo.dts`，不是 Hadenix 的板级值。
- **触摸 FTS V3**：设备 kallsyms 含 V3-only `fts_crc16_calc_host`/`fts_ft8006p_*`（V2_2 源码 0 次/V3 有），无 `ats_*`；原厂 config 的 ADAPTIVE 键与运行时 fts_ts 矛盾，以 kallsyms+RUNTIME DT 为准。`kernel/configs/qin2pro_bringup_defconfig`（stock 仅改触摸 8 行：关闭 `TOUCHSCREEN_ADAPTIVE`/`ADAPTIVE_VENDOR_FOCALTECH`；`ZTE_TOUCHSCREEN=y`、`TS_FIRMWARE="firmware_default"`、`TOUCHSCREEN_FTS_V2_2=n`、`TOUCHSCREEN_FTS_V3=y`、`TOUCHSCREEN_FTS_DIRECTORY="focaltech_touch"`）经 GCC 4.9 构建：`make Image modules`/`make Image.gz` 退出码 0、0 warning；Image 17,287,520 B sha `04d68891…`、Image.gz 6,991,795 B sha `ca31058f…`；模块 `leds-sprd-bltc-rgb.ko` `f8b81dcd…`、`sprd_vibrator.ko` `4ff29dc7…`；vmlinux 出现 `fts_crc16_calc_host`/`fts_ft8006p_get_hlic_ver`/`fts_ft8006p_upgrade_mode`，`ats_probe` 未命中；Image header/version/IKCONFIG 静态核验通过（IKCONFIG 文本 sha `2784187e…`）。olddefconfig 后 3296→3313 键、1192→1193 enabled；唯一 value mismatch `TOUCHSCREEN_ADAPTIVE y→n`；新增 enabled 含 `SECURITY_SELINUX_POLICYPROC=y`（olddefconfig 引入，E-007 已知项）。
- **boot.img 静态封装**：模板 stock 国内 PAC `extracted/boot.img`（36,700,160 B，sha `ee2bd8c9…`；header v1/page 2048/header_size 1648；kernel raw ARM64 Image，非 gzip；ramdisk/second/recovery_dtbo=0；尾部 AVB footer）。`scripts/pack_bootimg_qin.py` 仅替换 kernel 并改 offset 8 的 `kernel_size`（17,357,464→17,287,520），输出 `boot-qin2pro-e008-unsigned.img` 36,700,160 B sha `20a3b350…`：header diff 仅 offset [8,9,10]、载荷哈希与 Image 相同、尾部 64 B 全零、avbtool kind None（无 AVB footer）。**异常**：stock header id `6ac71db7…` 不等于试算 sha1(kernel) 等约定，vendor id 算法 UNKNOWN，打包器保留 stock id；输出 unsigned，不能用 stock vbmeta 验证，bootloader 是否接受未测。
- **边界**：全部构建/静态证据；无设备操作、无刷写/重启；未验证启动、触摸 probe/IRQ/坐标、aw87339、AVB 签名。P2 门槛待审计，P3/P4 NOT_TESTED。

## 1f. E-009：AW87339 主驱动候选构建、设备双驱动观测与板级 hook 线索（详情见 research/NOTES-009.md；证据 e009_*、logs/E-009/）
- **候选驱动**：目前唯一公开的同函数族源为 MTK 4.14 的 AWINIC AW87339 v1.3.2 驱动（Hadenix/kernel_umidigi_f2_mt6771_4.14@5917019，blob b3712d88…，compatible `awinic,aw87339_pa`）；设备主驱动 `aw87339_pa`（i2c 5-0059）的 kallsyms 函数集和 sysfs 属性集（hwen/reg/update/mode）与候选对应。将其加入 4.4.147 树并新增 `qin2pro_aw87339_defconfig`（bringup 配置 + `CONFIG_SND_SOC_AW87339=y`），GCC 4.9 构建 exit 0、0 warning；Image 17,288,160 B sha `5da4d8bc…`、Image.gz 6,995,915 B sha `81f726a1…`；resolved 配置 3314 项/1194 enabled，仅新增 AW87339 一项；符号含主驱动全套，不含 `_receiver` 函数。
- **设备只读观测（不改设备）**：i2c 5-0059 绑定 `aw87339_pa`，5-0058 绑定 `aw87339_pa_receiver`；两者 hwen=0、reg 0x00..0x0a 均 0xfb；`/sys/kernel/extpa/select_mode`=0；`/vendor/firmware` 无 aw87339 文件，dmesg grep aw87339 为空。设备 stock kallsyms 同时含主/副两套函数，且原厂内核（国内 build 251 与国际版 build 12117）strings 均含 52 条 AW87339/extpa 相关串，包括 `[ASoC:BOARD] select_mode=%d headset_status=%d left_pa_status=%d`、`aw87339_l/r spk on/off`、`aw87339_l receiver on/off` 与 `aw87339_audio_*_receiver`；Hadenix 4.4.147 源码中的 `sprd-asoc-card-utils-hook.c` 仅有 GPIO 脉冲 `hook_spk_aw87xx`，不含这些调用与日志。
- **公开源检索**：GitHub 精确代码搜索与 Sourcegraph 对 `aw87339_pa_receiver`、`aw87339_audio_off_receiver`、`aw87339_l receiver on`、`left_pa_status` 等均 0 命中（检索式与 URL 见 NOTES-009 §检索记录）。
- **边界**：仅构建/静态与只读 sysfs；未运行候选驱动、未测音频、未反汇编 stock 函数调用点、未启动/未刷写；/vendor/firmware 缺固件时行为 NOT_TESTED（H-020/H-021 OPEN）。

## 2. 请审计方重点核对
1. **基线判定**：以 E-003 证据把 Hadenix 4.4.147 固定为工作基线（P1 条件性通过）是否成立？是否有更接近 Qin 原厂的公开 4.4.147 树（DuoQin/Unisoc/ODM）被遗漏？
2. **触摸符号矛盾（E-008 已给静态结论）**：设备原厂 config 的 TOUCHSCREEN_ADAPTIVE/_VENDOR_FOCALTECH 与运行内核实际 fts_ts 驱动不一致；E-008 依据 kallsyms V3-only 符号（fts_crc16_calc_host/fts_ft8006p_*）与 bringup vmlinux 符号判为 Hadenix focaltech_touch_v3，关闭 adaptive。请核对该判定是否成立、是否仍需反汇编/固件版本证据；运行时 probe/IRQ/坐标验证留待 P3/P4。
3. **aw87339 驱动**：设备 `aw87339_pa` 与 `aw87339_pa_receiver` 两节点/两套 kallsyms 符号/双 sysfs 属性集已观测；候选 `Hadenix/kernel_umidigi_f2_mt6771_4.14@5917019:aw87339_audio.c` 与设备主驱动符号/属性集完全匹配（E-009 构建通过）；receiver 版与 SPRD 板级 hook（`[ASoC:BOARD]` 日志、`board_ext_hook`、`select_mode`、`hook_spk_aw87xx`）是否可从 stock 内核反汇编补齐，或存在可复用公开 SPRD 源码？设备 `/vendor/firmware` 无 aw87339 firmware 文件，运行时行为如何（H-020/H-021）？
4. **DTS 输入（E-008 已落地）**：已按设备 DTB/DTBO 建立独立 Qin native/overlay DTS（不改 Hadenix 设备值），base/overlay 语义差分 0；请核对该输入是否可接受为 P2 板级输入、覆盖范围/补丁是否最小、runtime 动态差异解释是否恰当。
5. **P0 缺口**：原厂 Android 9 固件（原厂 PAC/OTA/boot/recovery）如何取得与核验？在只有第三方 PAC + 实机 Magisk recovery boot 的情况下，最小启动实验（P3）前提是否足够？
6. **kallsyms 比对局限**：KALLSYMS_ALL=n 下 symcmp 命中率解释是否合理？是否需要反汇编/`__ksymtab` 级证据区分 V2_2/V3 与 BSP 版本？
7. **PAC 原厂身份**：E-004 用 build.prop（system/vendor/product 三层）+ AVB footer + vbmeta 与设备 vbmeta_bak 哈希一致 + DTB/DTBO 同源，判定 PAC 内容为原厂 Android 9 build 251、by_Sillage 仅为整理者，是否成立？是否需要对 AVB 公钥链/RSA 签名做进一步离线校验？
8. **eMMC 适配**：XML 的 NAND 标签与 FDL2 的 eMMC 字符串并存；ResearchDownload 是否会自动按 eMMC 处理并按 XML 重分区 system 3GB→4GB、logo 3MB→20MB？NVBackup 是否可靠？请指出最小无实机写入的验证路径。
9. **E-005 国际版来源身份**：build 12117 三层指纹一致、AVB 自校验通过、与现机 vendor/product/dtb/dtbo/vbmeta/l_modem 匹配，是否足以称为“原厂生产签名固件（内容）”？“DuoQin 官方国际版”如何从外部来源/公钥锚定证明，还是应保持 UNKNOWN？
10. **IMEI 风险与最小验证**：XML `IMEI BackupFlag use=0` 与包内无逐机 NV，是否足以解释“IMEI 无法识别”传闻？请指出 ResearchDownload R23.19.3301 的 NV 备份/恢复语义、eMMC 模式与最小无实机写入验证方法；l_modem AVB hash mismatch 三处共有应如何登记/排查？
11. **E-006 AVB 表述**：C-031 记为 INCONCLUSIVE（顶层/链内公钥自洽，但 full-chain 止于 l_modem、OEM 根未锚定）、C-032 记 11/11 公钥匹配，是否恰当？是否还有可在无实机条件推进的链/根锚定核验？
12. **E-006 ResearchDownload 静态证据**：INI `Repartition=1`/`EraseAll=0`/`SaveToLocalFlag=0`、XML IMEI use=0、exe 警告字串是否足以提高“整包刷写擦除 IMEI”风险？还缺哪条最小证据可闭合（反汇编调用点、官方文档、受控机实验）？
13. **E-007 构建与下一步**：E-007 以原厂 config 拷贝在 Hadenix 树上构建成功，olddefconfig 唯一 enabled 增量 `CONFIG_SECURITY_SELINUX_POLICYPROC=y`（原厂无此符号），此增量对后续启动/SELinux 是否应在本阶段关闭？GCC 4.9 预编译包装脚本仅改 shebang 是否可接受为固定工具链记录？E-008 已完成设备 DTB/DTBO 的独立 Qin DTS/overlay 重建、FTS V3 静态/构建判定与 unsigned boot.img 封装（见 1e 与第14条），请一并核对。
14. **E-008 板级适配/触摸/boot 封装**：DTS 覆盖值是否全部来自设备（尤其 battery/lcd67191/lcd98814/sound/headset/aw3641 等）、pwms 修正到 `pwm@40260000` 是否合理？FTS V3-only 符号与 bringup 配置是否足以在静态层判定 V3（运行时仍需实测）？`kernel_size` 唯一 header 差异、无 AVB footer 的 unsigned boot.img 静态封装是否可接受为 P2 产物？stock header id `6ac71db7…`（不等于 sha1(kernel) 等）应如何解释，是否需要进一步分析 vendor boot header id 约定后才考虑 P3？
15. **E-009 证据边界**：AW87339 候选驱动只完成编译与静态符号检查，未在设备运行；将设备 5-0059/5-0058 sysfs 已有驱动视为“原厂功能正常”之前需先确认是否加载的是原厂内核模块/内置；stock 内核 strings 定位到 board hook 字符串但未反汇编调用点，是否足以断言“仅补驱动不能恢复音频”请审计（当前表述为 H-020/H-021 待验证，不写已证实缺陷）。

## 3. 未决主张
见 [research/CLAIMS.md](research/CLAIMS.md)：C-001..C-040（C-014 改为 REFUTED as stated；C-037 Qin DTB 语义 0 diff CONFIRMED；C-038 Qin overlay 语义 0 diff CONFIRMED；C-039 FTS V3 bringup 构建 CONFIRMED（静态）；C-040 unsigned boot.img 静态封装 CONFIRMED（静态）；C-023 国内 PAC 原厂构建 251 CONFIRMED；C-024 64GB eMMC 现网分区 CONFIRMED；C-025/C-026 工具 eMMC/重分区/NV 行为 UNKNOWN；C-027 q2p 国际版=build 12117 内容 CONFIRMED；C-028 设备 vendor/product 与 12117 一致 CONFIRMED；C-029 IMEI/NV 风险 UNKNOWN；C-030 l_modem hash mismatch 三处共有；C-031 完整 AVB 链 INCONCLUSIVE（OEM 根 UNKNOWN）；C-032 两包 11/11 chain 公钥匹配 CONFIRMED；C-033 ResearchDownload 静态配置/字串显示重分区+IMEI 风险组合，IMEI 因果 UNKNOWN；C-034 三处 IKCONFIG 完全一致 CONFIRMED；C-035 候选 A GCC 4.9 构建 Image+2 模块 CONFIRMED（仅构建/静态）；C-036 olddefconfig 唯一 enabled 增量 POLICYPROC OBSERVED；H-007 CONFIRMED（构建层面）；H-010 CONFIRMED（V3，静态/构建）；H-017/H-018 CONFIRMED（静态）；H-009/H-011/H-013/H-016 OPEN）。
- E-009 更新：C-041..C-043；H-009 保持 OPEN（公开 MTK 4.14 主驱动候选编译通过，receiver/board hook 仍缺）；H-019..H-021 见 HYPOTHESES。

## 4. 已否证 / 降级
- C-006：nos1609/qin2pro_devicetree_recovery 实为 Realme RMX3231/RMX3235。
- KevinXu07 BoardConfig GPU mali-g8mp2 与 PowerVR GE8322 冲突，不采用。
- 「PAC v1.1.8 为第三方非原厂内容」→ 否证（C-014 改为 REFUTED as stated；C-023 原厂构建 251）。「PAC 可整包直刷」→ 仍 UNKNOWN（C-026），未验证不等于否证。
- Hadenix adaptive-ts = Qin 触摸 → 否证（C-016）。
- Hadenix rm67191 面板 dtsi 可直接用于 Qin → 否证（C-018）。
- boot-active/boot-trim/dtb-active/dtb-trim 作为设备备份 → 否证（exec-out 文本膨胀损坏，C-013）。
- 「AVB 子镜像公钥与顶层 chain descriptor 不一致」→ 否证：两包 11/11 key_match=true（C-032）。
- 「NAND 标签足以否定工具支持 eMMC」「静态警告字串已证明该包必然擦除 IMEI」→ 不成立为结论：eMMC 路径字串存在但运行未验证；IMEI 警告存在但未运行/未反汇编调用路径（C-033，H-016 OPEN）。

- 「触摸只能在 V2_2/adaptive 中二选一」→ E-008 已判定设备与自编 V3 符号对应（kallsyms V3-only + bringup vmlinux）；V2_2 源码无 `fts_crc16_calc_host`/`fts_ft8006p_*`，H-010 状态改为 CONFIRMED（V3，静态/构建），运行时仍未测。

## 5. 最小材料包（本轮）
- 本仓库 HEAD + research/NOTES-003.md..research/NOTES-008.md、research/DEVICE.md、research/CLAIMS.md、research/MANIFEST.md、research/HYPOTHESES.md、research/LANDMINES.md、kernel/configs/qin2pro-device-4.4.147.config、kernel/configs/qin2pro_stock_defconfig、kernel/configs/qin2pro_bringup_defconfig、kernel/patches/0001-arm64-dts-sprd-qin2pro-board-and-touch-config.patch、device/dts/（两份 Qin DTS）、scripts/（含 avb_inspect.py、avb_chain_check.py、kernel_image_check.py、dts_diff.py、pack_bootimg_qin.py）、logs/E-007/ 与 logs/E-008/（脱敏构建日志/配置 diff/工具链记录）、research/evidence/2026-12-19/（含 SHA256SUMS 与新增 e008_*；此前 e007_*、 dev_*.dts、uboot_log、pstore、sizes、modules、input_devices、pac_identity_static.txt、q2p_intl_*、avb_chain_*、chain_*_verify.log、rd_* 保持）。
- E-007 私有产物：本机 `qin2pro-local/E-007/artifacts/{Image,Image.gz,leds-sprd-bltc-rgb.ko,sprd_vibrator.ko}` 与 `E-007/config/{build-gcc49.config,embedded.config,compile.h}`（哈希见 MANIFEST §4c；不入公库）；云端源树/工具链/输出在 VM `/home/drq-b/projects/qin2pro/`。
- E-008 私有产物：本机 `qin2pro-local/E-008/{artifacts,config,boot}`（Image、Image.gz、两模块、unsigned boot.img；哈希见 MANIFEST §4d）；VM `/home/drq-b/projects/qin2pro/out/E-008/` 与 `build-bringup`；公库不含二进制。
- E-009 新增：`kernel/patches/0002-sound-soc-codecs-add-aw87339-driver.patch`、`kernel/configs/qin2pro_aw87339_defconfig`、`logs/E-009/`、`e009_*`、`NOTES-009.md`；私有产物 `qin2pro-local/E-009/{artifacts,logs}`（Image/Image.gz；哈希见 MANIFEST §4e）；VM `/home/drq-b/projects/qin2pro/out/E-009/` 与 `build-aw87339`。
- E-004/E-005 私有原件的 SHA-256 见 MANIFEST.md §4/§4a（PAC、system/vendor/product/boot/recovery/dtb/dtbo/vbmeta/XML；q2p 国际版 ZIP/PAC/镜像；原件不入公库）。
- 私有原件位置与哈希见 MANIFEST.md §4（不入公库，含 IMEI/MAC/serial）。
- 已有 E-007/E-008 构建日志、Image/模块、Qin DTB/DTBO 与 unsigned boot.img 静态封装证据；尚无 recovery.img/签名 boot.img/启动日志。

## 6. 需要用户做什么
- 原厂 Android 9 固件内容已具备两套（PAC build 251 E-004；q2p 国际版 build 12117 E-005）；无需再索取固件，但“DuoQin 官方国际版”来源证明与 ResearchDownload NV 行为如审计方有线索请指出。
- 当前无需用户设备操作：Qin 2 Pro 无线 ADB 已持久化（重启后 TCP 5555 可用）；E-009 仅只读 sysfs 查询、未操作设备。如后续需要冷启动 dmesg/串口日志或 P3 实机测试，需用户明确授权（默认只读规则下不擅自重启/写入）。
- 恢复链确认前不刷写任何分区（本机无任何写授权；AGENTS 默认只读）；尤其 IMEI/NV 保全方案未验证前不整包刷写。P2 云构建已获用户授权并已使用（Windows gcloud，johnsmith 账号，E-007/E-008/E-009 成功）；P3 实机启动需用户明确授权与恢复链确认。
