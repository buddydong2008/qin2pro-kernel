# Qin 2 Pro（s9863a1h10）内核重建 — 项目工作区

> 工程规范：[AGENTS.md](AGENTS.md)（v1.0，原件 sha256 `f5568fa2c9a406f66f4b407435996813f6888279e45ac8528d0c9b9fb0a2e5f2`，218 行，未改动）。
> 本文件 = 项目现状 / 目标 / 入口 / 下一步；每次实质进展同步更新。
> 仓库：https://github.com/buddydong2008/qin2pro-kernel （main）。研究/文档在 main；内核实验改动走独立工作分支。
> 最近更新：2026-12-21 E-032（见下方 E-032 节；以下保留 E-031 及更早记录）。E-032：补丁 0010（579 B LF-only sha `c7fdb1ea…`）仅将 FTS V2_2 `focaltech_flash.c:143` 的 `msleep(20)` 改为 `msleep(1)` 单变量；clean-e032（Hadenix `02656cbf` + 0001..0010）、`qin2pro_fts_v22_defconfig`、GCC 4.9 `BUILD_RC=0 WARNINGS=0 ERRORS=0`；resolved config 109,171 B sha `281b6eab…` 同 E-029，`vmlinux.nm` 93,513 个唯一符号 name/address/type 0 差；`fts_pram_write_init` 仅 `ffffff800861d1e4` 从 `52800280 (mov w0,#0x14)`→`52800020 (mov w0,#0x1)`；Image 17,269,088 B sha `7c0c8222…`，与 E-029 `cmp -l` 122 字节差（2 B 立即数 + 100 B 路径字符串 50 对 + 20 B build-id）；`fts_*` 153；仅构建/静态，runtime NOT_TESTED，未操作设备（C-086/C-087/H-043，`research/NOTES-032.md`）。
> 此前更新：2026-12-21 E-031（见下方 E-031 节；以下保留 E-030 及更早记录）。E-031：升级入口链静态反汇编对照（无新构建）——`fts_fwupg_enter_into_boot` stock 78 vs 候选 57 ins，stock 独有 `fts_fwupg_check_state`/`fts_fwupg_reset_in_boot`；FT8006P byte@0x44=0 且 pramboot_supported=1（stock@0x46/候选@0x41）两侧都进入 `fts_pram_write_init`；后者 365/365 mnemonic 全同、68 调用序相同，7 处字面差（地址重定位/struct 标志偏移/msleep 1 vs 20）；ECC 轮询（cmd 0xCE、100 次）候选 msleep(20) vs stock 1 ms，20× 时序差，runtime NOT_TESTED（C-084/C-085/H-042，`research/NOTES-031.md`）。
> 此前更新：2026-12-21 E-030（见下方 E-030 节；以下保留 E-029 及更早记录）。E-030：对 E-029 候选 vmlinux（sha `5fd6ac67…`）与 stock 12117 ELF 做静态反汇编对照——5 个 FT8006P 函数指令数均与 stock 相同（679/52/52/145/44）；`upgrade_mode` 679/679 全等，`lic_upgrade` 145/145、`get_hlic_ver` 44/44 全等，`upgrade`/`param_upgrade` 各仅 1 条 struct 页立即数差（mask 后 52/52 全等）；E-029 报告的 696 vs 679 是 E-025 旧读数。boot-id 0x7f VALID/INVALID 集合与 stock 相等（VALID {8622}、INVALID {8622,86a2}）；struct `pramboot_supported` stock@0x46 vs V2_2@0x41 差异保留 UNKNOWN；无新构建，runtime NOT_TESTED，未操作设备（C-082/C-083/H-041，`research/NOTES-030.md`）。
> 此前更新：2026-12-21 E-029（见下方 E-029 节；以下保留 E-028/E-027/E-026/E-025 记录）。E-029：补丁 0009 将 V2_2 FT8006P pramboot 从 V3 V1.5 3,682 B 替换为公开 Volla V1.3 3,576 B 表（公开 .i 18,103 B sha `136caef0…` 解析为 3,576 B sha `c26b1a67…`，与 stock 12117 逐字节一致）；clean-e029（Hadenix 02656cbf + 0001..0009）GCC 4.9 `BUILD_RC=0 WARNINGS=0 ERRORS=0`，resolved config 109,171 B sha `281b6eab…` 同 E-026/E-028；Image 17,269,088 B sha `f8634798…`、Image.gz `2e6373e3…`、vmlinux `5fd6ac67…`；候选 `pb_file_ft8006p` 0xdf8 sha `c26b1a67…` 与 stock 相同；地址范围反汇编 `fts_get_chip_types.isra.3` @ `ffffff8008619418` 显示 19×16 table copy，rodata entry 0x11 = `86 22 86 22 86 a2 00 00`；`fts_*` 153、设备/stock 82 missing 0/extra 71；升级模式/struct 差异与硬件 probe/升级/runtime NOT_TESTED；未操作设备（C-079/C-080/C-081/H-040，`research/NOTES-029.md`）。E-028：补丁 0008 增加 FTS V2_2 `_FT8006P=0x86220811`、`FTS_CHIP_TYPE _FT8006P` 与 mapping type 0x11；clean-e028（Hadenix 02656cbf + 0001..0008）、`qin2pro_fts_v22_defconfig`、GCC 4.9 `BUILD_RC=0 WARNINGS=0 ERRORS=0`，resolved.config 109,171 B sha `281b6eab…` 与 E-026 逐字节相同；`fts_*` 153，设备/stock 82 个 missing 0、candidate_only 71；Image 17,269,216 B sha `159dfd64…`、Image.gz `6d2f0010…`、vmlinux `d0268956…`；未做 `fts_get_chip_types` 机器码验证（objdump 4.9 不支持 `--disassemble=<sym>`）、boot-id/pramboot 未对齐、runtime NOT_TESTED；未操作设备（C-078/H-039，`research/NOTES-028.md`）。此前 E-027：stock probe 硬编码 FT8006P `0x86/0x22`+type 0x11，V2_2 `_FT3427` 配置/mapping 无 type 0x11；stock `upgrade_func_ft8006p` pramboot 3576 B 与 V3 3682/V2_2 4568/2880 表不一致；静态 PASS，未构建/未操作设备（C-077/H-039，`research/NOTES-027.md`）。此前 E-025：FTS V2_2 新增补丁 `kernel/patches/0006-fts-v22-add-ft8006p-support-and-export-crc16.patch`（LF-only，28,887 B，sha `7b6da210…`）——按 stock client 模型改写 V2_2 `focaltech_upgrade_ft8006p.c`（897 行）、注册 `upgrade_func_ft8006p`（ctype 0x11、newmode=true、fwveroff 0x210E、fwcfgoff 0x1F80、appoff 0x2000、paramcfgoff 0x12000、pramboot 引用基线 V3 `FT8006P_Pramboot_V1.5_20181119.i` 3682 B），将 `fts_pram_ecc_calc_host` 改名导出为 `fts_crc16_calc_host`，头文件加 `FTS_CMD_APP_DATA_LEN_INCELL 0x7A` 与 flash Makefile 项；clean baseline+0001..0006、`qin2pro_fts_v22_defconfig`、GCC 4.9 `BUILD_RC=0 WARNINGS=0 ERRORS=0`，resolved.config 与 E-024 逐字节相同（109,171 B sha `281b6eab…`）；`fts_*` 150→156（新增 `fts_crc16_calc_host` + 5 个 `fts_ft8006p_*`），设备 82 个中缺 7→1（仅 `fts_resume_work`）、多 75；stock vs E-025 反汇编：5 函数指令数/助记符相同但 normalized 28–115/117，`fts_ft8006p_upgrade_mode` 679/696 ins（mnemonic 93/normalized 23）非等价；pramboot 3682 B/首字节 `020bbf22…` vs stock 3576 B/`020b5b22…` 未对齐。Image 17,302,112 B sha `b9383078…`、Image.gz 6,999,210 B sha `5c6e8007…`、vmlinux sha `f6d9bf73…`、模块 leds `8f127b04…`/vibrator `9fad15d9…`。仅构建/静态，未加载模块/未运行/未写/刷写/重启设备，runtime/触摸/LIC 升级 NOT_TESTED（C-075/H-037，`research/NOTES-025.md`）。此前 E-024：FTS V2_2 仅开启 `FTS_AUTO_LIC_UPGRADE_EN=1`（补丁 `kernel/patches/0005-fts-v22-enable-auto-lic-upgrade.patch`）单变量构建成功——clean baseline+0001..0005、`qin2pro_fts_v22_defconfig`、GCC 4.9 `BUILD_RC=0 WARNINGS=0 ERRORS=0`，resolved config 与 E-022 逐字节相同（109,171 B sha `281b6eab…`）；`fts_*` 文本符号仅新增 `fts_lic_upgrade` 1 个（149→150），设备 82 个中缺 8→7（仍缺 `fts_crc16_calc_host`、`fts_ft8006p_*` 5 个、`fts_resume_work`）、多 75；stock vs E-024 `fts_lic_upgrade` 反汇编 202/215 条、助记符相同 68、归一化相同 58（loose 59），非指令等价。Image 17,298,272 B sha `fd8a1090…`、Image.gz 6,997,238 B sha `a4da6634…`、vmlinux sha `1b483f78…`、模块 leds `bc783d1c…`/vibrator `66d7d77d…`。仅构建/静态，未加载模块/未运行/未写/刷写/重启设备，runtime NOT_TESTED（C-074/H-036，`research/NOTES-024.md`）。此前 E-023：V2_2 缺失的 8 个 `fts_*` 符号完成静态来源定位——`fts_lic_upgrade` 被 `FTS_AUTO_LIC_UPGRADE_EN=0`（`focaltech_flash.c:1174-1360`）编译关闭；5 个 `fts_ft8006p_*` 是 V2_2 不含的 FT8006P 支持（列表只有 ft8006/ft8006u）；`fts_crc16_calc_host` 与 V2_2 `static fts_pram_ecc_calc_host` 同族（INFERRED）；`fts_resume_work` 是 GPIO 复位实现、与 V2_2 `fts_tpd_resume_work_callback` 不同。stock FT8006P 函数带 `client` 参数，与 V2_2 FT8006 同族：`get_hlic_ver` 44/44 条指令、归一化 42 同、仅 `[2]/[3]` 字节序两处交换；V3 无 client 版本（679 vs 751 ins）不能直接照搬。仅静态/反汇编，未改源码、未构建补齐版、未运行、未写设备（C-072/C-073/H-035，`research/NOTES-023.md`、`scripts/fts_gap_compare.py`、`research/evidence/2026-12-21/e023_fts_gap_analysis.txt`）。此前 E-022：FTS 血统判定推翻 E-008 的 V3 选型——设备/stock 12117 的 82 个 `fts_*` 文本符号双向差集 0，核心为 `focaltech_touch_V2_2` legacy 命名（`fts_ts_interrupt`/`fts_i2c_*`）；V2_2 隔离构建（GCC 4.9，clean baseline+0001..0004，`qin2pro_fts_v22_defconfig`）得 149 个 `fts_*` 符号，缺 8（`fts_crc16_calc_host`、`fts_ft8006p_*` 5 个、`fts_lic_upgrade`、`fts_resume_work`）、多 75；`fts_i2c_read_reg` 54/54 助记符相同，其余函数差异大；`ADAPTIVE=y` 与二进制矛盾机制 UNKNOWN。仅构建/静态，runtime NOT_TESTED；未写/刷写/重启设备（C-069..C-071/H-034，`research/NOTES-022.md`）。此前 E-021：Windows 端 adb 37.0.0 看不到 Qin 的根因是 USB gadget 序列号为空（`/config/usb_gadget/g1/strings/0x409/serialnumber` 仅 1 B 换行）：MTP/ADB interface PnP 正常，但 adb trace `cannot get serial number: 参数错误。 (87)` 后清理设备；Linux adb 容忍并显示 `(no serial number)`。root 把 `ro.serialno` 写入 configfs 后 Windows 弹授权并上线（长度 20 B），属运行时修复、重启持久性未验证（C-065/H-032）。同时以 `sign.pem` 为 E-019 recovery 加 AVB footer，并重签 vbmeta（仅 recovery chain 公钥由 `29dc6574…` 换为 `2597c218…`，其余 10 个 chain descriptor 逐字节保持；发现并重建 vbmeta 末尾 DHTB trailer），静态产物 signed recovery `80a13671…`（41,943,040 B）与 vbmeta `b8e0bf43…`（1,048,576 B），`avbtool verify_image`（11/11 descriptors + recovery）RC=0；展讯 bootloader 接受性、实机写入恢复链、TWRP USB 运行时均未验证，未写/刷写/重启/进 fastboot（C-066..C-068/H-033，`research/NOTES-021.md`）。此前 E-020：Pi 4 的 VL805 xHCI 在 2026-12-19 约 18:29:20 UTC 记录 `WARNING: Host System Error`，随后 `Abort failed to stop command ring: -110`、`xHCI host controller not responding, assume dead`、`HC died; cleaning up`，所有 USB 设备消失；`usbfs usb_submit_urb returned -19` 均晚于 HSE 是结果。用户 m05323 同意后于 2026-12-20 00:05:49 UTC 重启 Pi（SSH 14 s 恢复，控制器/内部 hub/无线 ADB 恢复）；但 88.7 s 起 8 个端口累计 265 行 `over-current change`、Qin/Redmi 反复断开，`vcgencmd get_throttled=0x0` 不监控 VBUS 端口过流。机制为控制器级 HSE，供电/过流是最强候选，具体部件未替换隔离（INCONCLUSIVE）；仅重启 Pi 一次，未写/刷写/重启 Qin。刷写前必须在 Pi 确认 dmesg 无 over-current 且设备稳定（详见 `research/NOTES-020.md`、`research/evidence/2026-12-20/e020_pi_vl805_crash.txt`）。此前 E-019：TWRP USB 故障静态定位为旧版 legacy android_usb init 与 stock 4.4.147 内核仅启用 `CONFIG_USB_CONFIGFS=y` 不匹配；已从公开 depesh1977/Xiaomi-Qin-2 重建 Qin 2 Pro TWRP 设备树 overlay，并静态生成仅替换 ramdisk 的 ConfigFS ADB 候选（unsigned，`dd55fa68…`，无 AVB footer，尚未实机验证/未刷写/未重启）。此前 E-018：sign.pem 经静态验证等同 AOSP external/avb testkey_rsa4096（RSA-4096，AVB pubkey sha256 `7728e30f…`），只匹配当前/PAC 顶层 vbmeta 公钥，不匹配 boot/recovery chain 公钥 `64ed81bb…`；因此不能单靠它为 recovery 签名并保持 active vbmeta 不变。dis_avb 工具链（spd_dump dis_avb / dis_avb_ex）与 Pi 上未刷入的 tos-noavb-bsp-bypassed 产物已只读盘点，未实机验证、未写设备/未重启。用户 m04627 已授权仅写 recovery 做内核调试，且禁止无签名候选（除非经用户同意的 dis_avb 处理）；先等待恢复链签名路径选择。此前更新：2026-12-19 E-017：新增 LF-only 补丁 `kernel/patches/0004-aw87339-restore-chained-firmware-loading.patch`（main+receiver 四阶段固件回调链 kspk→drcv→abrcv→rcvspk），在 clean-e017 @Hadenix `02656cbf` 上 0001→0004 全部 APPLIED；GCC 4.9 构建 `BUILD_RC=0 WARNINGS=0 ERRORS=0`，resolved config 与 E-013 相同（diff 0 B），vmlinux 有 8 个回调符号（main+receiver 各 4）与 4 个固件名，Image 17,304,800 B sha `a0310ac0…`、Image.gz 6,999,620 B sha `d2281861…`、模块 leds `26bf7fe5…`/vibrator `baca6d7e…`（均 GNU 工具链固定环境）；仅构建/静态/符号，未加载模块、未运行/启动、未刷写/重启，未重封 P3 boot（P3 候选仍是 E-015/E-010）。此前 E-016：设备 built-in 文本符号（36,869）与 stock 12117 nm 完全相等（可作 oracle）；候选 E-010 相对设备 built-in 缺 220（20 clone-suffix + 200 base-absent）/多 3,056；分组 FTS 26、MIR3DA 56、STK 65、SPIDEV 12、IR 9、F2FS 6、NSA 4、HEADSET 4、I2C 4、AW87339 3、VMA 2、未分类 9。FTS 完整符号集与设备不一致（device 82/candidate 155/common 56/missing 26/extra 99；含缺 fts_ts_interrupt/fts_i2c_*/fts_gesture_*），H-010 降级 INCONCLUSIVE/PARTIAL；E-010 补丁 0003 删除 0002 的 aw87339_abrcv/drcv/rcvspk_cfg_loaded 三个 firmware override 回调（stock 有、候选缺，音频运行时未测）；设备 built-in 有 12 个 spidev_* 而 config 为 SPI_SPIDEV=n，机制 UNKNOWN。仅离线静态/源审，未构建/运行/刷写。此前 E-015/E-014：E-015 按 AOSP 公式重算 boot v1 header id（E-012 `109eb4b1…` → E-015 `6946c6ef…`；仅 header id 20 B 不同，unsigned/无 AVB footer，未刷写/未启动）；E-014 仅以 make 命令行 `LDFLAGS_BUILD_ID=` 为单变量，两个全新 O 目录的 Image 17,304,800 B sha `46e4ddbd…` 与 Image.gz 6,998,063 B sha `4dd463a0…` 逐字节一致，vmlinux/模块仅剩调试信息 O 路径差异（strip-debug 后一致）；仅构建/静态，runtime NOT_TESTED。此前 E-013（补丁 0003 重新生成为 LF-only 2,111 行/57,878 B/sha `94c7e137…`；clean worktree 从 Hadenix `02656cbf` 依次应用 0001+0002+0003 全部 CLEAN APPLY；四次 GCC 4.9 构建（跨 O 两目录 + 同 O 两轮）均 exit 0、0 warning/error，resolved config 与 E-010 完全相同 3314/1194 sha `2758461e…`，关键符号保持（ats_probe=0）；同 O 路径两次清洁构建逐字节一致：Image 17,304,800 B sha `d32d0096…`、Image.gz `e189e293…`、vmlinux `5c22b4d6…`、两模块哈希一致；跨 O 仅 20 B GNU build-id note 差异；仅构建/静态，未启动/未刷写，runtime NOT_TESTED）。此前 E-012 为 P3 单变量候选 boot.img 静态封装（36,700,160 B sha `109eb4b1…`，保留当前 ramdisk/recovery_dtbo，去 AVB footer/vbmeta；未刷写/未重启，恢复链与授权见 `handoff/P3-REQUEST.md`）；E-011 stock 12117/251 AW87339+hook 指令级静态对照（差异 0）；E-010 按 stock 251 反汇编重建主/副驱动与 board hook 并构建（0 warning）；E-008 Qin DTS/DTBO、FTS V3 构建与 unsigned boot.img。证据：research/NOTES-017.md、logs/E-017/、research/evidence/2026-12-19/e017_*；此前见 NOTES-016.md、NOTES-013.md、NOTES-012.md、NOTES-011.md、NOTES-010.md。

## 当前阶段（2026-12-21 E-032 后）

| 阶段 | 状态 | 摘要 |
|---|---|---|
| P0 材料与恢复链 | **进行中** | 实机只读采集完成（曾通过 Pi USB `adb -d`）：uname 4.4.147 #2、/proc/config.gz、DTB/DTBO/runtime FDT、kallsyms、分区表、pstore、U-Boot log；2026-12-19 已修复 Pi 的无线 ADB（ASUS Wi-Fi 重连后 0% loss，USB 线可拔下；具体地址与设备标识不入库）。原厂 Android 9 内容两套：① PAC v1.1.8 = Qin build 251（2020-11-06，system 4GB，E-004）；② q2p 国际版包 = SPRD build 12117（2020-03-23，system 3GB，E-005），与现机 vendor/product 内容、dtb/dtbo/vbmeta/l_modem 一致（vendor 仅用户改动）。E-006：两包 11/11 chain 公钥与子镜像内嵌公钥一致；full-chain 在 l_modem 因 digest mismatch 中止，OEM 根未锚定；包内 ResearchDownload.ini 保存 Repartition=1/EraseAll=0/SaveToLocalFlag=0，XML IMEI BackupFlag use=0，exe 警告未备份 IMEI 将被擦除，eMMC/重分区字串存在；运行/反汇编未验证。两套构建不能混用，整包写入/重分区/NV 行为未确认；IMEI 风险未证实；恢复链、冷启动 dmesg 仍缺；用户 m04627 授权仅写 recovery（禁止无签名），m04849 后选择方案 B（仅 recovery+vbmeta，boot 不动）并要求写前先完成 recovery→Android 重启循环确认；截至 E-021 未写/未重启/未进 fastboot；Windows adb 根因见 E-021 |
| P1 源码寻访与基线评分 | **条件性通过** | 基线固定：Hadenix 4.4.147 @02656cbf（`C:/Users/drq-b/dsh/qin2pro-kernel-tree`，56050 files）。E-003 证据：config 与 A1_EU enabled 差 3/26；符号命中 DSI 188/206、ADF 86/217、fan54015 26/42、focaltech 75/239；adaptive-ts 0/125。E-007 补充：设备 /proc/config.gz 与两版原厂 boot 内嵌 IKCONFIG 完全一致（C-034，sha `d5cd8a5c…`）。适配缺口：触摸符号映射（E-016：FTS 完整符号集不一致，缺 26/多 99；**E-022：设备/stock 属 V2_2 血统，V3 选型 SUPERSEDED，V2_2 构建仍缺 8 符号，C-069/C-070**）、aw87339 缺失（E-010 补丁删除三 cfg_loaded 回调）、设备 DTB 需作板级源、ZTE 专属项剔除。见 research/BASELINE.md |
| P2 可重复构建 | **进行中（构建/静态主要项通过，待审计；未启动）** | 在 E-007 可构造 Image+2 模块、E-008 Qin DTS/DTBO 语义 0 diff + FTS V3 构建 + unsigned boot.img、E-009 AW87339 主驱动候选（Image `5da4d8bc…`）基础上，E-010 按 stock 251 反汇编重写主驱动、新增 `aw87339_pa_receiver` 实例并还原 SPRD board hook（`select_mode_store`/`hook_spk_aw87xx`/`hook_rcv_switch_ctrl` 直接调用 AW87339，ready=0 走 GPIO 55 fallback），并在 `sprd-headset-sc2721.c` 导出 `sprd_headset_get_status()`；GCC 4.9 `BUILD_RC=0`、0 warning/error，Image 17,304,800 B sha `a9e0c502…`、Image.gz 6,997,906 B sha `52bd4626…`，resolved config 与 E-009 完全一致（3314/1194）；vmlinux 双驱动符号、双 initcall、hook 与 getter 均在，无 `ats_probe`。**未运行/未启动/未刷写；E-011 已完成 12117 与 251 函数级指令等价静态对照（main 1773/receiver 1757/hook 699 条归一化差异 0）**。E-013 进一步完成补丁 LF-only 修正、clean baseline 三步重放与四次确定性构建验证（同 O 路径逐字节一致；跨 O 仅 20 B build-id 差异；config/符号与 E-010 一致）。E-014 单变量验证：仅 `LDFLAGS_BUILD_ID=` 即可令两个全新 O 目录的 Image 17,304,800 B sha `46e4ddbd…` 与 Image.gz 6,998,063 B sha `4dd463a0…` 逐字节一致（vmlinux/模块跨 O 仍因调试 O 路径不同，strip-debug 后一致）。E-016 离线符号审计：stock 12117 nm == 设备 built-in 文本符号集合（36,869，双向差集 0）；候选 E-010 缺 220/多 3,056，其中 20 为 clone-suffix、200 base-absent（FTS 26/MIR3DA 56/STK 65/SPIDEV 12/IR 9/F2FS 6/NSA 4/HEADSET 4/I2C 4/AW87339 3/VMA 2/未分类 9）；FTS 集合不一致、AW87339 三回调被 0003 删除、SPIDEV config/符号矛盾（C-053..C-056）；仅静态，未构建/运行。**E-017**：新增 0004 恢复 AW87339 main+receiver 四阶段固件回调链（kspk→drcv→abrcv→rcvspk），clean-e017 上 0001→0004 全部 APPLIED；GCC 4.9 构建 `BUILD_RC=0 WARNINGS=0 ERRORS=0`，resolved config 与 E-013 完全相同（diff 0 B），vmlinux 含 8 个回调符号与 4 个固件名，Image 17,304,800 B sha `a0310ac0…`、Image.gz 6,999,620 B sha `d2281861…`；未复刻 stock 全局 BSS 写/日志细节，运行时/音频/固件加载 NOT_TESTED（C-057/C-058，H-028）。**E-022**：FTS 代际判定改判为 V2_2 血统；clean baseline+0001..0004、`qin2pro_fts_v22_defconfig`、GCC 4.9 构建 0 warning/0 error，resolved config 109,171 B sha `281b6eab…`（与 E-017 仅 3 行触摸配置差异），Image 17,298,272 B sha `ce276591…`、Image.gz `59db833f…`；V2_2 149 个 `fts_*`，缺 8/多 75，`fts_i2c_read_reg` 54/54 助记符一致；runtime NOT_TESTED（C-069/C-070/H-034）。**E-023**：8 个缺失符号静态定位（lic 配置关闭、5 个 FT8006P 缺失、crc helper 同族、resume 不同实现；stock get_hlic_ver 44/44、归一化 42 同仅字节序交换；client API 对 V3 无 client），未改源码/未构建补齐版/未运行（C-072/C-073/H-035）。**E-024**：仅开 `FTS_AUTO_LIC_UPGRADE_EN=1`（补丁 0005）单变量构建，0 warning/0 error，config 同 E-022；`fts_*` 仅新增 `fts_lic_upgrade`，缺 8→7/多 75；stock vs 候选 202/215 ins、助记符 68、归一化 58（loose 59），非等价；runtime NOT_TESTED（C-074/H-036）。 |
| P3 最小启动 | **方案 B 静态候选就绪，待恢复链确认与操作窗口** | E-012/E-015 的 boot 候选（`6946c6ef…`）仍备但 boot 不写。用户 m04627 授权仅写 recovery（禁止无签名），m04849 改选方案 B（recovery+vbmeta，boot 不动）并要求实际刷机前先完成 recovery→Android 重启循环确认；E-021 已静态生成 scheme B：signed recovery `80a13671…`（41,943,040 B，pubkey `2597c218…`）与 vbmeta `b8e0bf43…`（1,048,576 B，仅 recovery chain 公钥变化、重建 DHTB trailer），avbtool verify（11/11 descriptors + recovery）RC=0；**展讯 bootloader 接受性、实机写入恢复链、重启循环、TWRP USB 运行时均 NOT_TESTED；未写/刷写/重启/进 fastboot**。Windows 端 adb 已可用（E-021） |
| P4 子系统恢复 | 预研（无实机写） | E-010 已按 stock 251 反汇编静态重建主/副驱动与 board hook 并构建（H-020 静态确认；H-021 部分支持/OPEN）；E-017 在源码级恢复 AW87339 main+receiver 四阶段固件回调链并构建/符号验证（C-057/C-058；运行时仍 NOT_TESTED）；运行时音频/I2C/GPIO/缺固件行为与触摸运行时验证均 NOT_TESTED；12117 函数级对照已静态完成（E-011，H-022）；E-012 为 P3 启动实测准备候选（E-015 已按 AOSP 公式重算 header id；仅静态）；E-016 静态显示设备/候选 FTS 完整符号集不一致（缺 26/多 99）、AW87339 三 cfg_loaded 回调删除风险、设备 SPIDEV 12 符号/config n 矛盾；E-022 进一步改判 FTS 为 V2_2 血统（V3 选型 SUPERSEDED，仍缺 8 个符号）；E-024 开启 LIC 后仍缺 7 个触摸符号且非等价（C-074/H-036）；E-025 补齐 6 个符号后仍缺 `fts_resume_work` 1 个，`upgrade_mode` 非等价且 pramboot 3682 vs 3576 B 未对齐（C-075/H-037）；E-027 静态显示 stock probe 硬编码 FT8006P (0x86/0x22, type 0x11)，V2_2 `_FT3427` 配置/mapping 无 type 0x11，E-026 候选仍缺识别/升级选择路径，stock pramboot 3576 B 与源码表不一致（C-077/H-039）；仍需授权后 P3 启动与 P4 实测 |
| P5 集成交付 | 未开始 | — |

- E-032 更新（2026-12-21）：P2 单变量构建/反汇编再增一项——补丁 `0010`（579 B LF-only sha `c7fdb1ea…`）仅改 `focaltech_flash.c:143 msleep(20)→msleep(1)`；clean-e032 GCC 4.9 0 warning/0 error，resolved config 同 E-029（sha `281b6eab…`），`fts_*` 153、`vmlinux.nm` 93,513 符号 name/address/type 0 差；`fts_pram_write_init` @ `ffffff800861ce30` size `0x5b4`，唯一指令差 `ffffff800861d1e4` `52800280 (mov w0,#0x14)`→`52800020 (mov w0,#0x1)`，随后 `bl msleep` 相同；Image 17,269,088 B sha `7c0c8222…`，与 E-029 Image `cmp -l` 122 字节差全归因（2 B 指令立即数 + 50 对路径字符串 100 B + 20 B GNU build-id）；未加载/运行/启动、未测触摸/ECC/pramboot/LIC 升级、未重封 boot、未操作设备，runtime NOT_TESTED（C-086/C-087/H-043，`logs/E-032/`）。
- E-031 更新（2026-12-21）：P2 静态再增一项——无新构建；`scripts/upgrade_entry_compare.py` 对照 stock/E-029 候选 `.dis` 与 E-030 struct hexdump：enter_into_boot 78 vs 57 ins 的额外保护分支对 FT8006P 默认路径不可达；pram_write_init 365/365 mnemonic 与 68 调用序列相同，7 处字面差（5 地址重定位 + 1 struct flag + 1 msleep）；ECC 轮询 msleep(20) vs stock 1 ms 为真实 20× 时序差，未实机验证，runtime NOT_TESTED（C-084/C-085/H-042）。
- E-030 更新（2026-12-21）：静态反汇编对照（无新构建）——E-029 候选 5 个 FT8006P 函数与 stock 指令级一致（upgrade_mode 679/679；upgrade/param 仅 1 条 struct 页立即数差，mask 后全等）；E-029 的 696 vs 679 是 E-025 旧读数；boot-id 0x7f VALID/INVALID 集合静态相等；struct bool 偏移差异（stock 0x46 vs V2_2 0x41）UNKNOWN；残差 `fts_fwupg_enter_into_boot` 78 vs 57 ins 未深究；runtime NOT_TESTED（C-082/C-083/H-041）。
- E-029 更新（2026-12-21）：P2 构建/静态再增一项——补丁 0009（19,641 B LF-only sha `32dfd4e0…`）把 V2_2 FT8006P pramboot 替换为与 stock 12117 逐字节一致的公开 Volla V1.3 表；clean-e029 0 warning/0 error，resolved config 同 E-026/E-028（sha `281b6eab…`），Image sha `f8634798…`；候选 `pb_file_ft8006p` 3,576 B sha `c26b1a67…` == stock；`fts_get_chip_types.isra.3` 地址范围反汇编/rodata 验证 type 0x11 mapping；`fts_*` 153，missing 0/extra 71；升级模式 696 vs 679 ins、struct 布局与硬件 probe/升级/runtime NOT_TESTED（C-079/C-080/C-081/H-040）。
- E-028 更新（2026-12-21）：P2 构建/静态再增一项——补丁 0008（1,829 B LF-only sha `63ced193…`）为 V2_2 增加 `_FT8006P` 配置与 type 0x11 mapping；clean-e028 构建 0 warning/0 error，resolved config 同 E-026（sha `281b6eab…`），Image sha `159dfd64…`；设备/stock 82 个 `fts_*` missing 0；但 `fts_get_chip_types` 机器码未验（objdump 4.9 不支持 `--disassemble=<sym>`）、boot-id 0x7f/pramboot 3576 vs 3682 B 未解决，runtime NOT_TESTED（C-078/H-039）。

### E-032：FTS V2_2 ECC 轮询延迟对齐 stock（msleep 20→1）单变量构建与反汇编验证（2026-12-21，仅云端构建/静态；未操作设备）
- 输入/单变量：`kernel/patches/0010-fts-v22-align-ecc-poll-delay-with-stock.patch`（579 B LF-only/0 CRLF sha `c7fdb1eae27a537f552b4ac71fef06b9b20f3767c8b57f8a03b74a17c79e273b`）仅改 `focaltech_touch_V2_2/focaltech_flash.c:143` `msleep(20)`→`msleep(1)`；clean-e032（Hadenix `02656cbf` + 0001..0010）、`qin2pro_fts_v22_defconfig`、GCC 4.9，`BUILD_RC=0 WARNINGS=0 ERRORS=0`，kernel release 4.4.147。
- 产物/配置：Image 17,269,088 B sha `7c0c822235d1b2992052982e7540fd9520611c076a2de33195fa436b50ccf992`、Image.gz 6,981,023 B sha `fdbe419cb94cc2c1f69dd4ffd145b0bf1e3d910b3642d9c4be843435f84ce723`、vmlinux 192,648,880 B sha `62b7ae4e65a4f1068fc62981ba3a651b31ac098da65ffaac06b6c0ee3d357fec`；模块 leds 266,344 B sha `4f4b5ef2…`、vibrator 234,272 B sha `cf51bf98…`；resolved config 109,171 B sha `281b6eab…` 与 E-029 逐字节相同；`fts_*` 文本符号 153。
- 静态验证：E-029/E-032 `vmlinux.nm` 各 95,682 行、93,513 个唯一符号 name/address/type 双向差 0；`fts_pram_write_init` 双侧 @ `ffffff800861ce30` size `0x5b4`，仅 `ffffff800861d1e4` 从 `52800280 (mov w0,#0x14 // #20)` 变为 `52800020 (mov w0,#0x1 // #1)`，循环 `subs w20,w20,#0x1` @ `ffffff800861d1dc` 与 `ffffff800861d1e8 bl msleep` 不变；`cmp -l` Image 122 字节差：偏移 5,886,437..5,886,438（2 B 指令立即数字节）、11,449,742..12,325,359（100 B = 50 对 ASCII `2,9`→`3,2`，`clean-e029`→`clean-e032` 路径）、12,790,417..12,790,436（20 B GNU build-id），无其他差异。
- 边界：仅构建/静态/反汇编，未加载模块/未运行/启动、未测触摸 probe/IRQ/坐标或 ECC/pramboot/LIC 升级、未重封 boot、未连接/写/刷写/重启设备，runtime NOT_TESTED（C-086/C-087/H-043，`research/NOTES-032.md`、`research/evidence/2026-12-21/e032_*`、`logs/E-032/`）。
### E-031：FT8006P 升级入口链（enter_into_boot / pram_write_init）静态对照（2026-12-21，仅 ELF/反汇编/源码；无新构建、未操作设备）
- 输入：stock 12117 ELF（私有 `qin2pro-local/work/e027/stock_12117_vmlinux.elf`，sha `57468574…`）与 E-029 候选 vmlinux（sha `5fd6ac67…`）；`logs/E-031/` 4 个 `.dis`，脚本 `scripts/upgrade_entry_compare.py`（5,356 B sha `bdf42a6b…`）。
- 结论：`fts_fwupg_enter_into_boot` stock 78 / 候选 57 ins，stock 独有调用 `fts_fwupg_check_state`、`fts_fwupg_reset_in_boot`；源码 `focaltech_flash.c:662-702`（`fts_fwupg_check_state` 在 `#if 0`）。stock fwvalid 失败路径检查 struct byte@0x44（FT8006P=0 跳过），check_state 仅在 `pramboot_supported=0` 的 else 分支；FT8006P 两侧 pramboot_supported=1（stock@0x46/候选@0x41），都进入 `fts_pram_write_init`。`fts_pram_write_init` 两侧 365 ins、mnemonic 365/365、addr_norm 358/365、imm_norm 365/365、68 调用序列相同；7 处字面差（ins#10/37/58/97/121 全局地址偏移 #3952 vs #4064；ins#21 [x0,#70] vs [x0,#65]；ins#238 mov #1 vs #0x14）。
- 新发现：ECC 完成轮询 `focaltech_flash.c:141-152`（cmd 0xCE、100 次、`msleep(20)`、时间约 2 s 上限）vs stock msleep(1)/100 ms 上限，20× 时序差；未实机验证，不推断是否导致升级失败。
- 边界：仅静态/源码/反汇编，无新构建、无补丁、无设备操作；未加载/运行/启动/测 pramboot/LIC 升级、未重封 boot，runtime NOT_TESTED（C-084/C-085/H-042，`research/NOTES-031.md`、`research/evidence/2026-12-21/e031_upgrade_entry_compare.txt`）。
### E-030：FT8006P upgrade/struct/boot-id 静态对照（2026-12-21，仅 ELF 反汇编/静态；无新构建、未操作设备）
- 输入：stock 12117 vmlinux ELF（私有 `qin2pro-local/work/e027/stock_12117_vmlinux.elf`）与 E-029 候选 vmlinux（sha `5fd6ac67…`）；GCC 4.9 nm -S + objdump 地址范围反汇编；脚本 `scripts/ft8006p_upgrade_compare.py`（5,313 B sha `04c19ecb…`）。
- 结论：5 个 FT8006P 函数指令数 679/52/52/145/44 与 stock 相同；`upgrade_mode` 679/679 全等，`lic_upgrade` 145/145、`get_hlic_ver` 44/44 全等，`upgrade`/`param_upgrade` 各仅 1 条 struct 页立即数差（mask 后 52/52 全等）；E-029 的 696 vs 679 是 E-025 旧候选读数。
- boot-id/struct：stock invalid 路径 `(id_l&0x7f)==0x22` 与候选 mapping type 0x11 的 VALID {8622}/INVALID {8622,86a2} 集合相等；stock `upgrade_func_ft8006p` @ `ffffff80090a7850` `pramboot_supported`@0x46（0x41..0x45 全 0）vs V2_2 @ `ffffff8009091da0` @0x41，差异字段名/语义 UNKNOWN，候选自洽；残差 `fts_fwupg_enter_into_boot` stock 0x138/78 vs cand 0xe4/57 ins 未深究。
- 证据：`research/NOTES-030.md`、`research/evidence/2026-12-21/e030_ft8006p_static_compare.txt`、`logs/E-030/`（14 文件+SHA256SUMS）；仅静态，未加载/运行/启动/触摸/升级、未重封 boot、未连接/写/刷写/重启设备，runtime NOT_TESTED（C-082/C-083/H-041）。
### E-029：FT8006P pramboot 对齐与 `fts_get_chip_types` 范围反汇编（2026-12-21，仅云端构建/静态；未操作设备）
- 公开源表：`HelloVolla/android_kernel_volla_mt6763` @ `e14904901fe526651e09c85acee63401bc445024`（2023-11-29T20:55:56Z）路径 `drivers/input/touchscreen/mediatek/focaltech_touch/include/pramboot/FT8006P_Pramboot_V1.3_20180921.i`（18,103 B sha `136caef0…`，父驱动 GPL-2.0）解析为 3,576 B sha `c26b1a67…`，与 stock 12117 pramboot（`qin2pro-local/work/e027/stock_pramboot_ft8006p.bin`）逐字节一致（differing_bytes=0）。
- 唯一变量：`kernel/patches/0009-fts-v22-use-stock-match-ft8006p-pramboot-v1-3.patch`（19,641 B，LF-only/0 CRLF，sha `32dfd4e0…`）修改 V2_2 `focaltech_upgrade_ft8006p.c` 第 42 行 include 为 `../include/pramboot/FT8006P_Pramboot_V1.3_20180921.i` 并新增该表；新增 `scripts/pramboot_compare.py`（sha `32b0c5ed…`）。
- 构建：clean-e029（Hadenix `02656cbf` + 0001..0009）、`qin2pro_fts_v22_defconfig`、GCC 4.9 `BUILD_RC=0 WARNINGS=0 ERRORS=0`；resolved.config 109,171 B sha `281b6eab…` 同 E-026/E-028。
- 产物（VM `out/E-029/`、`out/e029-pramboot`，大二进制不入公库）：Image 17,269,088 B sha `f8634798d948103895a3f8c2cb2603c930513ee095b9ce9bf2e1507a10c934f9`；Image.gz 6,981,025 B sha `2e6373e3c729e62ec49554bb1de0ed7b3fd5e5244a8318f89f8ee5277071fc93`；vmlinux 192,649,048 B sha `5fd6ac677b9cf39571d29dad40ba6bd31e390352e6e3c0d48d513ba6283f1fb3`；模块 leds `16f8106f…`、vibrator `5fdf8694…`。
- 关键验证：候选 nm `pb_file_ft8006p` @ `ffffff8009091e28` size `0xdf8`（3,576），提取字节 sha `c26b1a67…` 与 stock/公开 V1.3 相同；`fts_get_chip_types.isra.3` @ `ffffff8008619418` 地址范围反汇编见 `logs/E-029/chip_types_disasm_range.txt`（`mov x2,#0x130`、`__memcpy`、`cmp w1,#0x13`），rodata 表 `0xffffff8008a429f8..b28` entry 0x11 @ `ffffff8008a42af8` = `11000000 00000000 86228622 86a20000`（mapping `86 22 86 22 86 a2 00 00`）；`fts_*` 153，设备/stock 82 个 missing 0/extra 71；全量 built-in missing 190（clone 19 + base-absent 171）。
- 证据：`research/NOTES-029.md`、`research/evidence/2026-12-21/e029_*`（4 文件，目录 SHA256SUMS 更新）、`logs/E-029/`（22 文件+SHA256SUMS）、`kernel/patches/0009-...patch`、`scripts/pramboot_compare.py`。
- 边界：仅构建/静态/反汇编；“`upgrade_mode` 696 vs 679 ins”为当时遗留读数，已由 E-030（FTS_DEBUG 关闭后的 E-029 候选 679/679 全等）纠正；`upgrade_func_ft8006p` bool 布局差异、boot-id 0x7f/0x86A2 兼容性见 E-030；未加载/未运行/未测触摸 probe/IRQ/坐标/LIC 升级/pramboot 进入、未重封 boot、未连接/写/刷写/重启设备；runtime NOT_TESTED（C-079/C-080/C-081/H-040）。

### E-028：FTS V2_2 增加 FT8006P 配置与 mapping（2026-12-21，仅云端构建/静态；未操作设备）
- 唯一变量：`kernel/patches/0008-fts-v22-add-ft8006p-chip-config-and-mapping.patch`（1,829 B，LF-only，0 CRLF，sha `63ced193…`）——V2_2 `focaltech_config.h` 增加 `#define _FT8006P 0x86220811`（line 49）并将 `FTS_CHIP_TYPE` 从 `_FT3427` 改为 `_FT8006P`（line 105）；`focaltech_common.h` line 74 增加 mapping type 0x11 `{0x11,86,22,86,22,86,A2,0,0}`。
- 构建：clean-e028（Hadenix `02656cbf` + 0001..0008）全部 APPLIED，`qin2pro_fts_v22_defconfig`，GCC 4.9 固定 KBUILD 环境，`BUILD_RC=0 WARNINGS=0 ERRORS=0`；resolved.config 109,171 B sha `281b6eab…` 与 E-026 逐字节相同（FTS_V2_2=y、FTS_V3=n、ADAPTIVE=n）。
- 产物：Image 17,269,216 B sha `159dfd642de3bf8bc78ff808df176b4ae33a92ed90053c1dcf24ee5e737c075e`；Image.gz 6,981,016 B sha `6d2f0010384af52408ffc4108d8cbb295dacf7beff38f29ebf57add0f1d21140`；vmlinux 192,649,040 B sha `d02689560e494892ba47c4f3118cb6a02c7282afec7a6ca7aa92f3c48de611d4`；模块 leds 266,344 B sha `d8e62815…`、vibrator 234,272 B sha `24d6af55…`；vermagic `4.4.147 SMP preempt mod_unload modversions aarch64`。
- 符号/静态检查：`fts_*` 文本 153，设备/stock 82 个 `missing_in_candidate=0`、`candidate_only=71`；nm 含 `pb_file_ft8006p`、`upgrade_func_ft8006p`、`fts_ft8006p_upgrade_mode` 等；chip-config-after line49 `_FT8006P 0x86220811`/line105 `FTS_CHIP_TYPE _FT8006P`，chip-mapping-after line74 0x11；source-diff-stat 12 files +177/-49（0001..0008 累积）。
- 证据：`research/NOTES-028.md`、`research/evidence/2026-12-21/e028_build_summary.txt`、`e028_symbol_diff.txt`、`e028_chip_config_mapping.txt`、`logs/E-028/`（20 文件+SHA256SUMS）、`kernel/patches/0008-...patch`。
- 边界：GCC 4.9 objdump 不支持 `--disassemble=<sym>`（`option '--disassemble' doesn't allow an argument`），`fts_get_chip_types` 机器码级可达性未验，空 `candidate_get_chip_types.dis` 不是构建失败；boot-id `id_l&0x7f`/0x86A2、硬件 chip-id、pramboot 3576 vs 3682 B 未验/未对齐；未加载模块、未运行/启动、未测触摸 probe/IRQ/坐标/LIC 升级、未重封 boot、未连接/写/刷写/重启设备；runtime NOT_TESTED（C-078/H-039）。
### E-027：stock FT8006P 芯片识别/pramboot 数据对齐（2026-12-21，仅静态 ELF/源码对照；未构建、未操作设备）
- 静态结论（PASS）：stock 12117 ELF（sha256 `57468574…`，19,019,574 B）`fts_ts_probe` 正常路径 `0xffffff8008613d48..3da4` 直接比较 id `0x86/0x22`，命中写 type `0x11` 与 ids `86,22,86,22,86,A2,0,0`；boot-id 路径 `0xffffff8008613f78..400c` 要求 `id_h==0x86` 且 `id_l & 0x7f == 0x22`，写同一 type/ids；probe 在 `0xffffff8008613cf4..3d0c` 写 `is_incell=1`、`hid_supported=0`。
- V2_2 基线 `focaltech_config.h:104` 为 `_FT3427`（0x34270402，IDC=0/HID=1），无 `_FT8006P`；`focaltech_common.h:57-76` mapping 无 type 0x11；`fts_get_chip_types`（core:286-315）未命中 `-ENODATA`，`flash.c:1858,1886-1905` 按 `ids.type` 选升级函数，故 0006 的 `upgrade_func_ft8006p`（ctype 0x11）在 E-026 候选配置下不可达（静态）。V3 有 `_FT8006P=0x86220811`（config:48,:117）与 mapping 0x11（common:72）。
- stock `upgrade_func_ft8006p` @ `0xffffff80090a7850`（struct sha `32d7725e…`）：ctype[0]=0x11、newmode=1、fwveroff=0x210e、fwcfgoff=0x1f80、appoff=0x2000、licoff=0、paramcfgoff=0x12000、paramcfgveroff=0x12004；pramboot_ptr=`0xffffff80090a78d8`、pb_length=3576（0xdf8），数据 sha `c26b1a67…`，首32 `020b5b22…`；与 V3 FT8006P v1.5 3682 B（min 中 2157 B 不同、prefix=2）、V2_2 FT8006 v1.4 4568 B（3529 不同）、FT8006U v0.6 2880 B（2776 不同）均不一致；私有提取件 `qin2pro-local/work/e027/stock_pramboot_ft8006p.bin` 不入公共仓库。
- 结构边界：stock struct bool 区 offset 0x40..0x47 为 `0000000000000100`（byte 0x46=1），与 V2_2 `struct upgrade_func`（hid@0x40,pramboot@0x41）不同，原因 UNKNOWN；数值偏移到 0x3c、指针@0x48、pb_length@0x50、回调@0x60..0x78 与 V2_2 兼容。
- 证据：`research/NOTES-027.md`、`research/evidence/2026-12-21/e027_stock_probe_chipid.txt`（sha `c226628e…`）、`e027_chip_mapping_source.txt`（sha `a6c34560…`）、`e027_stock_ft8006p_struct.txt`（sha `288b9b5a…`）、`scripts/stock_ft8006p_inspect.py`（sha `fe6b66c0…`）；私有 stock ELF/pramboot 在 `qin2pro-local/work/e027/`。
- 边界：仅静态 ELF/源码；未构建、未加载/运行/重启/写设备，未测触摸 probe/IRQ/坐标/LIC 升级；boot-id 0x7f 掩码与 V2_2 INVALID 精确匹配兼容性未验证；runtime NOT_TESTED（C-077/H-039）。
### E-026：FTS V2_2 `fts_resume_work` 与 feature 开关对齐（2026-12-21，仅云端构建/本地静态反汇编；未操作设备）
- 唯一变量：补丁 `kernel/patches/0007-fts-v22-align-stock-resume-work-and-features.patch`（4,406 B，LF-only，0 CRLF，sha `e8913a18…`）——将 V2_2 `fts_tpd_resume_work_callback` 改为 stock 风格 `fts_resume_work`（FTS_INFO/`irq_set_irq_type(...,IRQ_TYPE_EDGE_FALLING)`/GPIO reset 0→msleep(5)→1/`fts_release_all_finger`/`!is_incell` 时 `fts_reset_proc(200)`/`fts_tp_state_recovery`/清 `fb_tpd_suspend_flag`/`fts_gesture_resume` 或 `fts_irq_enable`，两处 INIT_WORK 改绑），static `fts_ts_resume` 原型与定义加 `#ifdef CONFIG_HAS_EARLYSUSPEND` 以避免 `-Werror=unused-function`；`focaltech_config.h` 将 `FTS_DEBUG_EN`/`FTS_PINCTRL_EN`/`FTS_POWER_SOURCE_CUST_EN` 1→0（`FTS_AUTO_UPGRADE_EN=1`/`FTS_AUTO_LIC_UPGRADE_EN=1` 不变）。
- 构建：clean-e026（Hadenix `02656cbf` + 0001..0007）、`qin2pro_fts_v22_defconfig`、GCC 4.9 `BUILD_RC=0 WARNINGS=0 ERRORS=0`；resolved.config 109,171 B sha `281b6eab…` 与 E-024/E-025 逐字节相同。
- 符号：`fts_*` 文本符号 153；设备/stock 82 个 `missing_in_candidate=0`、`candidate_only=71`（E-025 为 75）；`fts_resume_work` @ `ffffff800861afec` 0x160（352 B，88 指令）；nm 无 `fts_ts_resume`/`fts_power_source_ctrl`/`fts_pinctrl_select_normal`。全量 built-in 符号 missing 190（clone 19 + base-absent 171，无 FTS 组）。
- 反汇编：stock `fts_resume_work` @ `ffffff8008614dac` 0x160/88 ins vs E-026 @ `ffffff800861afec` 0x160/88 ins，归一化序列比 0.8864；关键调用序列一致，但 container_of/FB 偏移与 ldurb/sturb 不同，候选多一条清 `fb_tpd_suspend_flag`（stock 无）⇒ 非指令等价。
- 产物（VM `out/E-026/` 与 `out/e026-resume/`，大二进制不入公库）：Image 17,302,112 B sha `e0a0bbbc…`、Image.gz 6,997,888 B sha `f392b4f5…`、vmlinux 192,727,096 B sha `cd111840…`；模块 leds `846f4c81…`/vibrator `efdb3002…`；vermagic `4.4.147 SMP preempt mod_unload modversions aarch64`。
- 证据：`research/NOTES-026.md`、`kernel/patches/0007-fts-v22-align-stock-resume-work-and-features.patch`、`research/evidence/2026-12-21/e026_*`（4 文件，目录 SHA256SUMS 15 项）、`logs/E-026/`（21 文件+SHA256SUMS）。
- 边界：仅构建/静态/反汇编；未加载模块、未运行/启动、未测触摸 probe/IRQ/坐标/suspend-resume/LIC 升级、未重封 boot、未连接/写/刷写/重启设备；runtime NOT_TESTED（C-076/H-038）。
### E-025：FTS V2_2 FT8006P 支持与 `fts_crc16_calc_host` 导出（2026-12-21，仅云端构建/本地静态反汇编；未操作设备）
- 补丁 `kernel/patches/0006-fts-v22-add-ft8006p-support-and-export-crc16.patch`（28,887 B，LF-only，sha `7b6da210…`）：新增 V2_2 `focaltech_flash/focaltech_upgrade_ft8006p.c`（897 行，由 V3 文件按 stock/V2_2 `struct i2c_client *` API 改写：get_hlic_ver 用 `(hlic_buf[3]<<8)+hlic_buf[2]`；upgrade_mode 用 `fts_fwupg_enter_into_boot`/`fts_i2c_write`/0x7A 数据长度/`fts_fwupg_erase`/`fts_flash_write_buf`/`fts_fwupg_ecc_cal`/`fts_fwupg_reset_in_boot`/msleep(400)），注册 `upgrade_func_ft8006p`（ctype `{0x11}`、newmode=true、fwveroff 0x210E、fwcfgoff 0x1F80、appoff 0x2000、paramcfgoff 0x12000、paramcfgveroff 0x12004、pramboot 引用基线 V3 `FT8006P_Pramboot_V1.5_20181119.i` 3682 B），将 `static fts_pram_ecc_calc_host` 改名导出为 `u16 fts_crc16_calc_host` 并更新调用，focaltech_flash.h 加 `FTS_CMD_APP_DATA_LEN_INCELL 0x7A`/extern/原型，flash Makefile 加 `focaltech_upgrade_ft8006p.o`（原文件 EOF 无换行）。
- 构建：clean-e025（Hadenix `02656cbf` + 0001..0006）、`qin2pro_fts_v22_defconfig`、GCC 4.9 `BUILD_RC=0 WARNINGS=0 ERRORS=0`，resolved.config 109,171 B sha `281b6eab…` 与 E-024 逐字节相同。
- 符号：`fts_*` 文本符号 150→156（+6：`fts_crc16_calc_host` + 5 个 `fts_ft8006p_*`），设备 82 个中 missing 7→1（仅 `fts_resume_work`）、候选多 75；device/stock 双向差集 0。
- 反汇编：stock vs E-025 `fts_crc16_calc_host` 117/117（mnemonic 117、normalized 115）、`fts_ft8006p_get_hlic_ver` 44/44（44/28）、`fts_ft8006p_upgrade` 52/52（52/26）、`fts_ft8006p_param_upgrade` 52/52（52/26）、`fts_ft8006p_lic_upgrade` 145/145（145/76）、`fts_ft8006p_upgrade_mode` 679/696（mnemonic 93、normalized 23）。5 函数同指令数/助记符不等于等价；候选保留独立 `replace_3gamma`、日志/错误路径/寄存器差，候选树同时编入其他 IC 导致 helper 多份；pramboot 3682 B/首字节 `020bbf22…` vs stock 3576 B/`020b5b22…` 不一致，未解决。
- 产物（VM `out/E-025/` 与 `out/e025-ft8006p/`，大二进制不入公库）：Image 17,302,112 B sha `b9383078a61201e4030f8a2df2cd0a334d203f0a96c2c554971246da3bb74717`、Image.gz 6,999,210 B sha `5c6e8007aeb430dc2bd8a122a368f11dd6cfaf0287a45b0571b3cb7f8296a94b`、vmlinux `f6d9bf73…`；模块 leds `8f127b04…`/vibrator `9fad15d9…`；vermagic `4.4.147 SMP preempt mod_unload modversions aarch64`。
- 证据：`research/NOTES-025.md`、`kernel/patches/0006-fts-v22-add-ft8006p-support-and-export-crc16.patch`、`research/evidence/2026-12-21/e025_*`（3 文件，目录 SHA256SUMS 11 项）、`logs/E-025/`（28 文件+SHA256SUMS）。
- 边界：仅构建/静态/反汇编；未加载模块、未运行/启动、未连接/写/刷写/重启设备；runtime/触摸 probe/IRQ/坐标/LIC 固件升级/重封 boot NOT_TESTED（C-075/H-037）。

### E-024：FTS V2_2 单变量开启 LIC 升级构建（2026-12-21，仅云端构建/本地静态反汇编；未操作设备）
- 唯一变量：补丁 0005 将 `focaltech_touch_V2_2/.../firmware_default/focaltech_config.h` 的 `FTS_AUTO_LIC_UPGRADE_EN` 0→1；其余同 E-022（clean baseline 02656cbf + 0001..0005、`qin2pro_fts_v22_defconfig`、GCC 4.9、固定 KBUILD 环境）。`BUILD_RC=0 WARNINGS=0 ERRORS=0`，resolved.config 与 E-022 逐字节相同（sha `281b6eab…`）。
- 符号：`fts_*` 文本符号 150 个（E-022 149 + `fts_lic_upgrade`）；设备 82 个中缺 7（`fts_crc16_calc_host`、5 个 `fts_ft8006p_*`、`fts_resume_work`）、候选多 75。
- 反汇编：stock vs E-024 `fts_lic_upgrade` 202/215 条指令，助记符相同 68，归一化相同 58（严格）/59（屏蔽 0x 立即数）；候选多约 3 条 printk 且数据偏移不同，非指令等价、未证明运行时等价。
- 产物（VM `out/E-024/`，大二进制不入公库）：Image 17,298,272 B sha `fd8a1090…`、Image.gz 6,997,238 B sha `a4da6634…`、vmlinux 192,641,136 B sha `1b483f78…`；模块 leds `bc783d1c…`/vibrator `66d7d77d…`；vermagic `4.4.147 SMP preempt mod_unload modversions aarch64`。
- 证据：`research/NOTES-024.md`、`kernel/patches/0005-fts-v22-enable-auto-lic-upgrade.patch`、`scripts/disasm_text_diff.py`、`research/evidence/2026-12-21/e024_*`、`logs/E-024/`（19 文件+SHA256SUMS）。
- 边界：仅构建/静态；未加载模块、未运行/启动、未连接/写/刷写/重启设备；runtime/触摸/升级 NOT_TESTED（C-074/H-036）。

### E-023：V2_2 缺失 8 个 FTS 符号的静态来源定位（2026-12-21，仅本地静态/反汇编；未操作设备）
- 输入：stock 12117 ELF（sha `57468574…`）、E-022 V2_2 Image/nm；脚本 `scripts/fts_gap_compare.py`（sha `440c9216…`）对照 symtab 边界函数大小、调用目标与归一化指令。
- 8/8 归因：`fts_lic_upgrade` 在 V2_2 有源码（`focaltech_flash.c:1324`，client 参数）但被 `#if FTS_AUTO_LIC_UPGRADE_EN`（`:1174-1360`，call `:1635-1636`）关闭，config `:204` 为 0；5 个 `fts_ft8006p_*` 无 V2_2 源码/IC 列表（`:71-86` 仅 ft8006/ft8006u）；`fts_crc16_calc_host` 与 `static fts_pram_ecc_calc_host`（`:91`）算法同族（INFERRED，未做指令等价证明）；`fts_resume_work`（352 B/88 ins，`irq_set_irq_type`/`gpio_to_desc`/`gpiod_direction_output_raw`/`msleep`）与 V2_2 `fts_tpd_resume_work_callback`（`core.c:1592`，444 B/111 ins，`fts_power_source_ctrl`/`pinctrl_select_state`）为不同实现。
- stock/V2_2 FT8006 对照：`fts_ft8006p_get_hlic_ver` vs `fts_ft8006_get_hlic_ver` 均 176 B/44 ins，归一化 42/44 相同，仅指令 006/007 交换 `[x20,#2]`/`[x20,#3]`（stock `(hlic_buf[3]<<8)+hlic_buf[2]`）；stock `fts_ft8006p_upgrade_mode` 679 ins 带 `struct i2c_client *` 并用 `fts_i2c_write/read`，V3 `focaltech_upgrade_ft8006p.c` 无 client、751 ins，不可直接照搬。
- 证据：`research/NOTES-023.md`（8,410 B）、`research/evidence/2026-12-21/e023_fts_gap_analysis.txt`（6,188 B）、`research/evidence/2026-12-21/SHA256SUMS`（5/5 OK）；未改源码、未构建补齐版、未运行、未写/刷写/重启设备（C-072/C-073/H-035）。

### E-022：FTS V2_2 触摸血统判定（2026-12-21，仅云端构建/本地静态；未操作设备）
- 设备 kallsyms 与 stock 12117 nm 的 82 个 `fts_*` 文本符号双向差集 0，含 V2_2 legacy `fts_ts_interrupt`/`fts_i2c_read_reg`/`fts_i2c_init`/`fts_gesture_init`；V3 的 `fts_irq_handler`/`fts_bus_*` 不在设备/stock 中。E-008 的 V3 选型被 E-022 取代（C-039/C-069）。
- V2_2 隔离构建（clean-e022 = baseline+0001..0004，`qin2pro_fts_v22_defconfig` 仅改 `TOUCHSCREEN_FTS_V2_2=y`/`TOUCHSCREEN_FTS_V3=n`）：GCC 4.9 0 warning/0 error，resolved config 109,171 B sha `281b6eab…`，Image 17,298,272 B sha `ce2765919eeecbf25d25ce7107f9bd434764834a042da55b8a47f3b57514a91a`、Image.gz 6,996,444 B sha `59db833fb40bd48356ebcb9262e175c40383d8f1bdcbabd474303fc8631d6c4f`。
- 符号：V2_2 共 149 个 `fts_*` 文本符号，设备 82 个中缺 8（`fts_crc16_calc_host`、`fts_ft8006p_{get_hlic_ver,lic_upgrade,param_upgrade,upgrade,upgrade_mode}`、`fts_lic_upgrade`、`fts_resume_work`）、多 75；不宣称可用或等价。
- 反汇编：`fts_i2c_read_reg` stock 54 条 vs V2_2 54 条，助记符 54/54 相同（目标地址/符号不同）支持 V2_2 同源；`fts_ts_interrupt` 393 vs 460（助记符相同 142）、`fts_gesture_init` 92 vs 58（23）、`fts_ts_probe` 708 vs 1235（65）、`fts_i2c_init` 2 vs 19（0）差异大；V3 的 5 个 `fts_ft8006p_*` 同名函数在 E-010 构建中指令数不同（44/679/52/52/145 vs 53/751/58/58/161，相同 6/89/8/8/20），不能直接移植假定等价。
- config `/proc/config.gz` 的 `TOUCHSCREEN_ADAPTIVE=y` 与运行内核 `fts_*` 符号矛盾，机制 UNKNOWN（C-071）；驱动实现以二进制符号/反汇编为准。
- 边界：仅构建/静态/反汇编；未加载模块、未启动、未测触摸 probe/IRQ/坐标/升级；未写/刷写/重启设备。证据 `research/NOTES-022.md`、`research/evidence/2026-12-21/e022_*`、`logs/E-022/`（17 文件 + SHA256SUMS）。

### E-021：Windows ADB 空 USB 序列号根因与 scheme B 签名候选（2026-12-20，运行时只读+运行时 configfs 写+HOST 静态签名；未写块设备）
- Windows adb 37.0.0-14910828：MTP 正常、ADB interface PnP problem 0，但 `adb devices -l` 为空；trace `usb_windows.cpp:571 adding a new device ...` → `usb_windows.cpp:603 cannot get serial number: 参数错误。 (87)` → `usb_windows.cpp:442 usb_cleanup_handle`。
- 设备侧：`/config/usb_gadget/g1/strings/0x409/serialnumber` 实际长度 1 B（仅换行），而 `ro.serialno`/`ro.boot.serialno` 有值；`sys.usb.config/state=mtp,adb`、`init.svc.adbd=running`、`ro.adb.secure=0`。Linux adb 容忍空序列号并显示 `(no serial number)`，Windows adb 查询失败即清理设备。
- 运行时修复：root 将 `ro.serialno` 写入 configfs serialnumber（首次 UDC 绑定 EBUSY，Android 框架自动重绑），Windows 弹出授权并正常上线；复查长度 20 B。临时 `/data/local/tmp/qin_fix_serial.sh` 已删；**重启后持久性 NOT_TESTED**，持久修复需 vendor init 时序/权限或内核 gadget 路径。
- scheme B 静态候选（私有，不入库）：signed recovery `qin2pro-local/E-021/recovery/recovery-qin2pro-e021-signed.img`（41,943,040 B，sha `80a1367160ca92aa7530d756d1e886d7e5d340f51003aa3ada6fd9a98ab484f9`，footer pubkey `2597c218…`，rollback 0，flags 0，release `avbtool 1.1.0`）与 vbmeta `qin2pro-local/E-021/vbmeta/vbmeta-qin2pro-e021.img`（1,048,576 B，sha `b8e0bf43a1dc5f10947d152088cd98b6c84e2427442c4256abb826d4d1e429a2`，flags 2，rollback 0，11 chain 顺序不变；仅 recovery chain 公钥 `29dc6574…`→`2597c218…`，其余 10 个 descriptor 逐字节相同）。
- 发现 vbmeta 分区末尾 DHTB trailer（offset 1,048,064，512 B：magic `DHTB`、version 1、SHA-256(前 16,384 B)、LE u32 `0x4000`）；新 vbmeta 已按公式重建 trailer（hash `9f1bd24b…`）。`avbtool verify_image` 对 vbmeta（11/11 chain descriptor）与 signed recovery 均 RC=0。
- 边界：展讯 bootloader 是否接受重签 vbmeta/flags=2/DHTB 强制校验、实机写入恢复链、重启循环、TWRP ConfigFS USB 运行时均 NOT_TESTED；boot 的 chain descriptor 保持但共享 vbmeta 写入仍可能影响 boot，需恢复链确认与操作窗口；未写/刷写/重启/进 fastboot。详见 `research/NOTES-021.md`、`research/evidence/2026-12-20/e021_*`、`logs/E-021/`。

### E-020：Pi 4 VL805 xHCI 崩溃与 USB 过流诊断（2026-12-20，基础设施；仅重启 Pi）
- 崩溃前（2026-12-19 约 18:29:20 UTC）：`xhci_hcd 0000:01:00.0: WARNING: Host System Error` → 11 行 `usb 1-1.2: usbfs usb_submit_urb returned -19`（均晚于 HSE）→ `Abort failed to stop command ring: -110` → `xHCI host controller not responding, assume dead` / `HC died; cleaning up`，全部 USB 设备断开。更早约 25 分钟 Qin 曾以 `18d1:0fff` fastboot Gadget 枚举。
- 重启 Pi（用户 m05323 同意，2026-12-20 00:05:49 UTC）：14 s 后 SSH 恢复，VL805/内部 VIA hub 重新上线；88.678511 s 起 8 个端口反复 `over-current change`，截至 00:10:10 UTC 共 265 行，Qin/Redmi 多次断开重枚举；00:10:10 UTC ping/无线 ADB `192.168.1.147:5555` 恢复。
- 结论：HSE 是控制器级故障；`usbfs -19` 是结果；重启可恢复；over-current 支持供电/过流，但具体部件（两台手机负载/线缆/PSU/内部 hub/VL805 退化）未隔离，记 INCONCLUSIVE。`vcgencmd get_throttled=0x0` 不覆盖 VBUS 端口过流。
- 边界与门禁：未改 `/boot/firmware/config.txt`、未改线缆/拓扑、未写/刷写/重启 Qin；仅重启 Pi 一次。刷写/fastboot 前先检查 Pi `dmesg | grep -c 'over-current change'` 与 `lsusb -t`，有过流或反复断开即停止。最小物理替换步骤见 `research/NOTES-020.md`。
- 11:50 UTC 复查：Pi uptime 11:45，VIA Labs 4 端口 hub 以 Bus001 Port001 Dev002 枚举但无任何下游设备；`over-current change` 计数 1215，port2 在 42104–42112 s 反复无法枚举；本次启动未见新的 HSE/HC died 行；Qin USB 仍不在线，adb 仅见 Redmi 无线。hub 下游不可视为正常。

### E-019：TWRP 设备树重建与 ConfigFS USB 静态修复候选（2026-12-20，仅静态）
- 当前 Qin TWRP 镜像的 kernel/dtbo 与公开 `depesh1977/Xiaomi-Qin-2` 的 `Qin/qin2pro` @`5365714` 的 `prebuilt/zImage`、`prebuilt/dtbo` 逐字节相同；`recovery.fstab` 仅 CRLF/空白差异；ramdisk 含该树 `recovery/root` 文件与 build 属性。该仓 README 描述的是另一款 Xiaomi Qin 2（SC9832E），其硬件说明不采用。
- 用户现场报告：TWRP 触控和分区挂载正常，仅 USB 完全不工作。静态根因：当前 recovery 的 `init.recovery.usb.rc` 是 AOSP 9 legacy `android_usb`（写 `/sys/class/android_usb/android0`，定义 `/system/bin/adbd` 而 ramdisk 只有 `/sbin/adbd`）；stock 4.4.147 config 为 `CONFIG_USB_CONFIGFS=y`，无 `CONFIG_USB_ANDROID`/`CONFIG_USB_G_ANDROID`，legacy gadget 路径不会被内核创建（H-030）。
- 新增 `device/twrp/Qin/qin2pro/` 文本设备树 overlay（上游 22 个文件中的文本/配置文件；不含 prebuilt 二进制和 keymaster `.so`）；新 `recovery/root/init.recovery.usb.rc` 按 stock vendor init 的 ConfigFS 序列创建 `g1`/`ffs.adb`，`on boot` 设置 `sys.usb.controller=musb-hdrc.0.auto`、`sys.usb.configfs=1`、`sys.usb.config=adb`，`sys.usb.ffs.ready=1` 后绑定 UDC；复用 `init.rc` 的 functionfs 挂载与 `/sbin/adbd`。
- `scripts/pack_bootimg_qin_full.py` 增加 `--ramdisk`；静态生成候选 `recovery-qin2pro-e019-twrpconfigfs-unsigned.img`（41,943,040 B，sha256 `dd55fa68…`；模板 kernel/dtbo 保留，仅替换 ramdisk 并重算 header 偏移/id）。候选解包校验 INIT_MATCH/PROP_MATCH（prop `sys.usb.config=adb`），无 AVB footer；**未刷写、未重启、运行时 NOT_TESTED**。设备 2026-12-19 18:57 UTC 经 Pi 查询不在线（lsusb 无 Qin、fastboot 空、ping 失败），实机验证需用户重新连接 USB。

### E-018：sign.pem 密钥归属与 dis_avb 工具链（2026-12-20，仅离线只读）
- `sign.pem` 是 AOSP 公开的 AVB 测试私钥 `testkey_rsa4096.pem`（3,243 B，sha256 `6a224754…`，RSA-4096 无口令），AVB 公钥哈希 `7728e30f…` 匹配 active vbmeta 顶层，不匹配 boot/recovery chain `64ed81bb…`。
- 当前用户授权仅写 recovery 做内核调试，但 recovery-only 保持现 vbmeta 需要 `64ed81bb…` 私钥（未在已查目录发现）或同时重签 vbmeta+recovery（需额外写 vbmeta 授权）或 trustos dis_avb（需额外写 trustos 授权、未实机验证）。
- Pi 上 `spd_dump` 支持 dis_avb/dis_avb_ex，已有未刷入 `tos-noavb-bsp-bypassed`；`dis_avb_ex` 会原地截断输入 sml 到 0xdf04，只能对副本运行。详见 `research/NOTES-018.md`、`research/evidence/2026-12-20/e018_key_disavb_inventory.txt`。

## 目录
- `research/`：DEVICE / CLAIMS（C-001..C-077）/ BASELINE / MANIFEST / HYPOTHESES（H-001..H-039）/ NOTES-001..027 / LANDMINES / evidence/2026-12-19/（含 SHA256SUMS、e007_*..e017_*）；evidence/2026-12-20/（e018_*、e019_*、e020_*、e021_* 与 SHA256SUMS）；evidence/2026-12-21/（e022_*、e023_*、e024_*、e025_*、e026_*、e027_* 与 SHA256SUMS）
- `device/twrp/`：Qin 2 Pro TWRP 文本设备树 overlay 与 ConfigFS USB 修复（不含专有二进制；用法见 `device/twrp/README.md`）
- `device/dts/`：sp9863a-1h10-qin2pro-native.dts、sp9863a-1h10-qin2pro-overlay.dts（设备 DT 语义重建源）
- `kernel/`：BASE.txt、configs/qin2pro-device-4.4.147.config、configs/qin2pro_stock_defconfig（与设备 config 同哈希）、configs/qin2pro_bringup_defconfig（FTS V3 bringup）、configs/qin2pro_aw87339_defconfig（+AW87339）、configs/qin2pro_fts_v22_defconfig（E-022 FTS V2_2 配置）、patches/0001-arm64-dts-sprd-qin2pro-board-and-touch-config.patch、patches/0002-sound-soc-codecs-add-aw87339-driver.patch、patches/0003-e010-aw87339-receiver-and-board-hook.patch、patches/0004-aw87339-restore-chained-firmware-loading.patch（E-017）、patches/0005-fts-v22-enable-auto-lic-upgrade.patch（E-024）、patches/0006-fts-v22-add-ft8006p-support-and-export-crc16.patch（E-025）、patches/0007-fts-v22-align-stock-resume-work-and-features.patch（E-026）、patches/0008-fts-v22-add-ft8006p-chip-config-and-mapping.patch（E-028）
- `scripts/`：bootimg_inspect.py、bootimg_id_check.py、capture-device.sh、diff_configs.py、config_diff.py、symcmp.py、avb_inspect.py、avb_chain_check.py、kernel_image_check.py、dts_diff.py（FDT 语义差分）、pack_bootimg_qin.py（stock header 静态封装 unsigned boot.img）、pack_bootimg_qin_full.py（E-012/E-015 保留 ramdisk/dtbo 的 boot v1 全量重封；E-015 起按 AOSP mkbootimg 重算 header id）、norm_disasm_diff.py（反汇编归一化比较）、symbol_coverage.py（E-016 设备/候选/stock 文本符号覆盖与分组）、fts_symbol_diff.py（E-022 FTS 符号集合差）、fts_gap_compare.py（E-023 缺失符号反汇编对照）、disasm_text_diff.py（E-024 反汇编文本归一化对照）、stock_ft8006p_inspect.py（E-027 stock ELF upgrade_func/pramboot 提取对比）
- `logs/E-007/`、`logs/E-008/`、`logs/E-009/`、`logs/E-010/`、`logs/E-013/`、`logs/E-014/`、`logs/E-015/`、`logs/E-017/`、`logs/E-021/`、`logs/E-022/`、`logs/E-024/`、`logs/E-025/`、`logs/E-026/`：脱敏构建日志/配置差异/工具链记录（完整命令与哈希见 MANIFEST §4c/§4d/§4e/§4f/§4i/§4j/§4k/§4m/§4r）；`logs/E-013/` 27 文件、`logs/E-014/` 8 文件、`logs/E-015/` 7 文件、`logs/E-017/` 16 文件、`logs/E-021/` 6 文件、`logs/E-022/` 17 文件、`logs/E-024/` 19 文件、`logs/E-025/` 28 文件、`logs/E-026/` 21 文件 + 各自 SHA256SUMS/README
- `logs/E-028/`：E-028 构建日志/配置/符号/nm/脚本/README/SHA256SUMS（20 文件；大二进制仅留 VM）。
- `AUDIT.md`：独立审计入口（本仓库根）
- 本地私有材料（不入库）：`C:/Users/drq-b/dsh/qin2pro-local/`（PAC 提取物、q2small 备份、设备日志、work/dts、E-007/artifacts、E-008/{artifacts,config,boot}、E-009/{artifacts,logs}、E-010/{artifacts,logs}、E-012/boot 候选、E-014/、E-015/boot 候选、E-019/{recovery,twrp}、E-021/{recovery,vbmeta}、E-022/、E-025/、keys/sign.pem、device-backup/boot-current-readonly.img、work/e028/）；Pi `/home/pi/spd-tools/qin2pro/`（含 device-backup/boot-current-readonly.img）、`/home/pi/spd-tools/q2p-intl/`、`/home/pi/spd-tools/q2p国际版系统.zip`

## 开工记录（预算 / 权限 / 限制）
- 时间、算力、API 预算：用户未指定 ⇒ 按低成本离线预研推进；E-007/E-008/E-009/E-010 云端构建使用用户 2026-12-19 授权的 johnsmith gcloud 账号、项目 cloud-engine-4999、VM los-b1（8 vCPU/31GiB，经 project-build.sh 自动 hold/release）。
- 权限：本机文件读写、公网只读检索；Pi 10.144.144.2 SSH（pi）、只读 adb（USB 或无线，su 只读采集）；Windows gcloud 云构建授权已使用（johnsmith 账号）。用户 m04627 授权仅写 recovery 做内核调试且禁止无签名候选（除非经用户同意的 dis_avb 处理）；m04849 选择方案 B（仅写 recovery+vbmeta，boot 不动），要求实际刷机前先完成 recovery→Android 重启循环确认。截至 E-021 未写/刷写/重启/进 fastboot；system/trustos/preloader/bootloader/分区表等红线不变。
- 访问限制：Qin USB 无序列号时须 `adb -d`；Pi 上另有 10.144.144.7:5555（PLK110）、10.144.144.11:5555（lineage_chime）无关设备；无线 ADB 修复过程保留在会话记录，口令不写入仓库。
- 构建环境：los-b1 源树 `/home/drq-b/projects/qin2pro/src`（含 E-008 板级改动/defconfig、E-009 AW87339 候选与 E-010 主/副驱动+board hook 改动）、输出 `/home/drq-b/projects/qin2pro/out/build-gcc49`（DTB）、`out/build-bringup`（bringup 内核）、`out/build-aw87339`（E-009）与 `out/build-e010`（E-010）、E-008/E-009/E-010 中间产物 `out/E-008/`、`out/E-009/`、`out/E-010/`、工具链 `/home/drq-b/projects/qin2pro/toolchain/aarch64-linux-android-4.9`；VM /home/drq-b 持久，/mnt/b 停机即丢；本地 Windows 未安装内核交叉工具链，构建一律走云端 wrapper（详见 cloud-idle/README.md §11）。

## 下一步（最小动作）
1. **Agent（P2/P4 离线推进，无需实机）**：
   - E-010 已入库：read `research/NOTES-010.md`、`logs/E-010/`、`research/evidence/2026-12-19/e010_*`、`kernel/patches/0003-e010-aw87339-receiver-and-board-hook.patch`；
   - 审计方核对 E-010：stock 251 反汇编还原的 main/receiver probe、两种 ready flag、hook 映射/GPIO fallback、headset 状态 getter、`set_update` 固件请求与缺固件边界；更新 AUDIT.md；
   - E-011 已入库：read `research/NOTES-011.md`、`research/evidence/2026-12-19/e011_stock_12117_vs_251.txt`、`scripts/norm_disasm_diff.py`；12117 与 251 三区间指令等价，仅 rodata/data 重定位差异；核对 stock 剩余 hook/DT 属性与板级音频调用链；
   - E-022 已入库：read `research/NOTES-022.md`、`research/evidence/2026-12-21/e022_*`、`logs/E-022/`、`kernel/configs/qin2pro_fts_v22_defconfig`；FTS 设备/stock 属 V2_2 血统，E-008 V3 选型被取代；V2_2 构建仍缺 8 个符号（`fts_crc16_calc_host`、`fts_ft8006p_*`、`fts_lic_upgrade`、`fts_resume_work`）。E-023 已入库：read `research/NOTES-023.md`、`scripts/fts_gap_compare.py`、`research/evidence/2026-12-21/e023_fts_gap_analysis.txt`；8 符号已静态归因（lic 开关关闭、5 个 FT8006P 缺失、crc helper 同族、resume 不同实现；stock FT8006P 为 client API、get_hlic_ver 仅 #2/#3 交换；V3 无 client 不可直接照搬）。E-024/E-025 已完成入库：E-024 只补 `fts_lic_upgrade`（缺 8→7，非等价），E-025 补 5 个 `fts_ft8006p_*` + `fts_crc16_calc_host`（缺 7→1，仅 `fts_resume_work`，`upgrade_mode` 非等价、pramboot 3682 vs 3576 B 未对齐）；E-026 已完成（设备 82 个 `fts_*` missing 1→0，`fts_resume_work` 非等价）；E-027 已静态确认 stock probe 硬编码 FT8006P（0x86/0x22, type 0x11）、V2_2 `_FT3427` 配置/mapping 无 type 0x11、stock pramboot 3576 B 与 V3 3682/V2_2 4568/2880 表均不一致；E-028 已完成：补丁 0008 增加 `_FT8006P`+type 0x11 mapping 并隔离构建成功（设备/stock 82 个 `fts_*` missing 0，resolved config 同 E-026）；下一步 E-029 评估 pramboot 3576 B 对齐与 `fts_get_chip_types` 地址范围反汇编/静态可达性；
   - 触摸运行时验证（H-010/H-034）：需 P3/P4 授权后验证 probe/IRQ/坐标/fwupgrade；当前仅静态/构建证据（V2_2 血统，仍缺 8 符号）；
   - E-012 已入库：read `research/NOTES-012.md`、`research/evidence/2026-12-19/e012_*`、`scripts/pack_bootimg_qin_full.py`、`handoff/P3-REQUEST.md`；候选 boot sha `109eb4b1…`，模板/备份 sha `e0a0a46c…`；审计方核对静态封装与 P3 恢复链边界（AUDIT #17）；
   - E-013 已入库：read `research/NOTES-013.md`、`research/evidence/2026-12-19/e013_*`、`logs/E-013/`；补丁 0003 LF-only（sha `94c7e137…`）在 clean baseline 三步 clean apply，四次构建 0 warning、config/符号不变，同 O 路径逐字节复现、跨 O 仅 20 B build-id 差异；审计方核对 clean replay 与可复现性边界（AUDIT #18）；
   - E-014 已入库：read `research/NOTES-014.md`、`logs/E-014/`、`research/evidence/2026-12-19/e014_*`；仅 `LDFLAGS_BUILD_ID=` 后跨 O Image/Image.gz 逐字节一致（Image sha `46e4ddbd…`，Image.gz `4dd463a0…`），readelf Build ID 行 0，vmlinux/模块 strip-debug 后一致；审计方核对单变量性与跨 O 边界（AUDIT #19）；
   - E-015 已入库：read `research/NOTES-015.md`、`logs/E-015/`、`research/evidence/2026-12-19/e015_*`、`scripts/bootimg_id_check.py`、更新版 `scripts/pack_bootimg_qin_full.py`；boot v1 header id 按 AOSP 公式 4/4 参考匹配，E-012 旧 id stale，E-015 当前候选 sha `6946c6ef…`（仅 id 20 B 不同）；bootloader 接受性 UNKNOWN（AUDIT #19）；
     - E-016 已入库：read `research/NOTES-016.md`、`research/evidence/2026-12-19/e016_symbol_coverage.txt`、`scripts/symbol_coverage.py、fts_gap_compare.py`；stock 12117 nm 与设备 built-in 文本符号集合完全相等（36,869），候选缺 220/多 3,056；FTS 完整符号集不一致（H-010 降级，C-054）、0003 删 AW87339 三 cfg_loaded 回调（C-055）、SPIDEV config/符号矛盾（C-056）；审计方核对符号 oracle 口径与运行时间差异（AUDIT 问题 20）；
    - E-017 已入库：read `research/NOTES-017.md`、`research/evidence/2026-12-19/e017_build_summary.txt`、`e017_stock_callback_notes.txt`、`kernel/patches/0004-aw87339-restore-chained-firmware-loading.patch`、`logs/E-017/`；0001→0004 全部 APPLIED、GCC 4.9 构建 0 warning/0 error、config 与 E-013 相同、vmlinux 含 main+receiver 共 8 回调与 4 固件名（Image `a0310ac0…`）；仅构建/静态，未运行/启动/刷写，未重封 P3 boot；审计方核对 stock 链式反汇编与未复刻差异（AUDIT 问题 21）；
   - E-021 已入库：read `research/NOTES-021.md`、`research/evidence/2026-12-20/e021_*`、`logs/E-021/`；Windows adb 空序列号根因 CONFIRMED（运行时修复非持久）；scheme B signed recovery `80a13671…` + vbmeta `b8e0bf43…` 静态 verify RC=0，DHTB trailer 已重建；未实机，审计方核对 C-065..C-068/H-032/H-033（AUDIT 问题 25）；
   - boot.img 签名/AVB 边界（header id 公式已确认；unsigned 无 footer 的接受性仍 UNKNOWN）与 P3 最小启动方案（待恢复链确认与操作窗口）；**不刷写**。
2. **用户（P0/P3）**：用户 m04849 已选择方案 B（仅写 recovery+vbmeta，boot 不动），并要求实际刷机前先完成一次 recovery→Android 重启循环确认；下一步需用户确认当前恢复链（Pi/SC9863A 下载模式、fastboot 能力）、明确写 recovery+vbmeta 的操作窗口，或回复 `handoff/P3-REQUEST.md` 更新。现有设备 NV 备份请勿删除（IMEI 风险线索）；E-021 尚未写/重启/进 fastboot。
 3. **风险红线**：恢复链确认前不刷写实机；bootloader/分区表/射频/NV/preloader/super/userdata 等关键区域不写；boot-active/boot-trim 损坏备份禁用（改用 boot-current-readonly.img）；不得把 E-007/E-008/E-010/E-012/E-014/E-015/E-017 构建/静态封装成功当成内核可启动、音频已恢复或可被 stock AVB 验证；E-016 仅符号集合静态审计，不能证明功能等价或运行时失败；E-017 仅源码级回调链恢复/构建/符号，未注入运行、未验证固件加载或音频，且未重封 P3 boot（当前仍为 E-015/E-010）；E-021 的 scheme B 仅静态签名/格式自洽，展讯 bootloader 接受性、DHTB 强制校验、共享 vbmeta 写入对 boot 的实际影响未验证，boot 不写入不等于绝对不影响 boot；E-027 仅静态 ELF/源码对照，不能把 E-026 的 82/82 符号覆盖当作真实 FT8006P 可识别/升级路径可用（V2_2 缺 `_FT8006P`/type 0x11 mapping，stock pramboot 3576 B 未对齐）；E-025 仅补齐 6 个符号且非等价/pramboot 不一致，未运行/未测触摸或 LIC 升级；E-028 只验证补丁 0008 构建/静态配置与符号（missing 0），`fts_get_chip_types` 机器码/硬件 probe/boot-id 0x7f/pramboot 3576 vs 3682 B 未验证，不得当作触摸或升级可用。

## 构建入口（E-007 固定流程，仅构建层面）
```bash
# 在云 VM los-b1，经 cloud-idle/project-build.sh --project qin2pro -- '<command>' 执行
cd /home/drq-b/projects/qin2pro/src
curl -fsSL https://raw.githubusercontent.com/buddydong2008/qin2pro-kernel/main/kernel/configs/qin2pro_stock_defconfig -o arch/arm64/configs/qin2pro_stock_defconfig
export ARCH=arm64
export CROSS_COMPILE=/home/drq-b/projects/qin2pro/toolchain/aarch64-linux-android-4.9/bin/aarch64-linux-android-
make O=/home/drq-b/projects/qin2pro/out/build-gcc49 qin2pro_stock_defconfig
make O=/home/drq-b/projects/qin2pro/out/build-gcc49 olddefconfig
make O=/home/drq-b/projects/qin2pro/out/build-gcc49 LOCALVERSION= -j$(nproc) Image
make O=/home/drq-b/projects/qin2pro/out/build-gcc49 LOCALVERSION= -j$(nproc) modules
```
- 工具链：LineageOS `android_prebuilts_gcc_linux-x86_aarch64_aarch64-linux-android-4.9` branch `lineage-19.1` commit `5e030eafe024784a73cdf47e6936ac0dbfc763dc`；包装脚本 `bin/aarch64-linux-android-gcc` 与 `g++` 首行由 `#!/usr/bin/python` 改为 `#!/usr/bin/python3`。必须使用 `LOCALVERSION=`（浅克隆无 tag，否则得到 4.4.147+）。
- 产物：Image sha256 `0f83a8988a330546366088abfa7d8c9c8b62d10112b38eda955259277d1a7934`、Image.gz `741b7c82…`、`leds-sprd-bltc-rgb.ko` `7ee91716…`、`sprd_vibrator.ko` `df1900ff…`；完整日志/哈希/环境见 `research/NOTES-007.md`、`research/evidence/2026-12-19/e007_build_summary.txt`、`MANIFEST.md` §4c。
- E-007 未建立：boot.img 打包、DTB 构建、触摸/aw87339 适配（E-008 已补 DTS/DTBO、FTS V3 与 unsigned boot.img 静态封装；aw87339 仍缺）。

### E-008 板级适配与 boot 封装（已实测，仅构建/静态）
```bash
# 源树代码改动：sharkl3.dtsi 的 pwms 指向 pwm@40260000；新增 qin2pro native/overlay DTS 与 bringup defconfig
# 本地树补丁在 kernel/patches/0001-arm64-dts-sprd-qin2pro-board-and-touch-config.patch（git apply 后同步 VM 源树）
cd /home/drq-b/projects/qin2pro/src
export ARCH=arm64
export CROSS_COMPILE=/home/drq-b/projects/qin2pro/toolchain/aarch64-linux-android-4.9/bin/aarch64-linux-android-
# native DTB
make O=/home/drq-b/projects/qin2pro/out/build-gcc49 -j8 LOCALVERSION= sprd/sp9863a-1h10-qin2pro-native.dtb
# overlay DTBO（4.4 dtbs 目标不含 dtbo；手动 cpp+dtc -@）
cpp -nostdinc -Iarch/arm64/boot/dts -Iarch/arm64/boot/dts/include -Idrivers/of/testcase-data -undef -D__DTS__ -x assembler-with-cpp -o /tmp/qin_overlay.pre.dts arch/arm64/boot/dts/sprd/sp9863a-1h10-qin2pro-overlay.dts
dtc -q -I dts -O dtb -b 0 -@ -i arch/arm64/boot/dts/sprd -o /home/drq-b/projects/qin2pro/out/E-008/qin_overlay.dtbo /tmp/qin_overlay.pre.dts
fdtoverlay -i /home/drq-b/projects/qin2pro/out/E-008/qin_native.dtb -o /home/drq-b/projects/qin2pro/out/E-008/qin_merged.dtb /home/drq-b/projects/qin2pro/out/E-008/qin_overlay.dtbo
# bringup 内核与模块
BD=/home/drq-b/projects/qin2pro/out/build-bringup
make O=$BD ARCH=arm64 CROSS_COMPILE=$CROSS_COMPILE qin2pro_bringup_defconfig
make O=$BD ARCH=arm64 CROSS_COMPILE=$CROSS_COMPILE olddefconfig
make O=$BD ARCH=arm64 CROSS_COMPILE=$CROSS_COMPILE LOCALVERSION= -j$(nproc) Image modules
make O=$BD ARCH=arm64 CROSS_COMPILE=$CROSS_COMPILE LOCALVERSION= -j$(nproc) Image.gz
# 本地（Windows）静态封装：模板为 stock 国内 PAC extracted/boot.img，仅改 kernel_size，无 AVB footer
python scripts/pack_bootimg_qin.py --template <stock boot.img> --kernel <Image> --out <boot-qin2pro-e008-unsigned.img>
```
- E-008 产物哈希与语义差分结果见 `research/NOTES-008.md`、`research/evidence/2026-12-19/e008_*`；**输出 unsigned，未验证 bootloader 接受条件，未启动/未刷写**。

### E-009 AW87339 驱动候选构建（已实测，仅构建/静态）
```bash
# 源树改动：sound/soc/codecs/{aw87339_audio.c,aw87339_audio.h,Kconfig,Makefile} 与 arch/arm64/configs/qin2pro_aw87339_defconfig
# 本地树补丁在 kernel/patches/0002-sound-soc-codecs-add-aw87339-driver.patch
cd /home/drq-b/projects/qin2pro/src
export ARCH=arm64
export CROSS_COMPILE=/home/drq-b/projects/qin2pro/toolchain/aarch64-linux-android-4.9/bin/aarch64-linux-android-
BD=/home/drq-b/projects/qin2pro/out/build-aw87339
make O=$BD ARCH=arm64 CROSS_COMPILE=$CROSS_COMPILE LOCALVERSION= qin2pro_aw87339_defconfig
make O=$BD ARCH=arm64 CROSS_COMPILE=$CROSS_COMPILE olddefconfig
make O=$BD ARCH=arm64 CROSS_COMPILE=$CROSS_COMPILE LOCALVERSION= -j$(nproc) Image modules
make O=$BD ARCH=arm64 CROSS_COMPILE=$CROSS_COMPILE LOCALVERSION= -j$(nproc) Image.gz
```
- E-009 产物哈希与证据见 `research/NOTES-009.md`、`research/evidence/2026-12-19/e009_*`；**主驱动候选仅构建/静态验证，receiver/board hook 与运行时音频 NOT_TESTED；未启动/未刷写**。

### E-010 AW87339 主/副驱动与 board hook 还原构建（已实测，仅构建/静态）
```bash
# 源树改动（相对 E-009 增量，本地树补丁 kernel/patches/0003-e010-aw87339-receiver-and-board-hook.patch）：
#   sound/soc/codecs/{aw87339_audio.c,aw87339_audio.h,aw87339_audio_receiver.c,Kconfig,Makefile}
#   sound/soc/sprd/sprd-asoc-card-utils-hook.c
#   sound/soc/sprd/codec/sprd/sc2721/sprd-headset-sc2721.c（新增 sprd_headset_get_status 导出）
# 配置复用 kernel/configs/qin2pro_aw87339_defconfig（CONFIG_SND_SOC_AW87339=y，无新增配置键）
cd /home/drq-b/projects/qin2pro/src
export ARCH=arm64
export CROSS_COMPILE=/home/drq-b/projects/qin2pro/toolchain/aarch64-linux-android-4.9/bin/aarch64-linux-android-
BD=/home/drq-b/projects/qin2pro/out/build-e010
make O=$BD ARCH=arm64 CROSS_COMPILE=$CROSS_COMPILE LOCALVERSION= qin2pro_aw87339_defconfig
make O=$BD ARCH=arm64 CROSS_COMPILE=$CROSS_COMPILE olddefconfig
make O=$BD ARCH=arm64 CROSS_COMPILE=$CROSS_COMPILE LOCALVERSION= -j$(nproc) Image modules
make O=$BD ARCH=arm64 CROSS_COMPILE=$CROSS_COMPILE LOCALVERSION= -j$(nproc) Image.gz
```
- E-010 产物哈希与证据见 `research/NOTES-010.md`、`research/evidence/2026-12-19/e010_*`；Image 17,304,800 B sha `a9e0c502…`、Image.gz `52bd4626…`；**仅按 stock 251 反汇编静态还原 + 构建/符号验证，运行时音频/I2C/GPIO/固件与启动均 NOT_TESTED；未刷写**。

### E-012 P3 单变量候选 boot.img 静态封装（已实测，仅静态）
```bash
# 前置：设备当前 boot 只读镜像 boot-current-readonly.img（36,700,160 B，sha e0a0a46c…）与 E-010 Image（sha a9e0c502…）
cd C:/Users/drq-b/dsh/qin2pro-kernel
python scripts/pack_bootimg_qin_full.py \
  --template ../qin2pro-local/device-backup/boot-current-readonly.img \
  --kernel ../qin2pro-local/E-010/artifacts/Image \
  --out ../qin2pro-local/E-012/boot/boot-qin2pro-e012-e010kernel-unsigned.img
```
- 输出 36,700,160 B，sha256 `109eb4b1a476ac53430189279e7a488b88ec3685531d74e630342936edc51c00`；保留 ramdisk `05a40aad…` 与 recovery_dtbo `67523e7b…`，无 AVB footer/vbmeta，stock header id 保留；**未刷写/未重启/未启动；恢复链与授权见 `handoff/P3-REQUEST.md`**。

### E-013 补丁系列 clean replay 与可确定性构建（仅构建/静态，已验证）
```bash
# 在 VM 上：从干净基线创建独立 worktree，依次应用 0001+0002+0003(LF-only)
cd /home/drq-b/projects/qin2pro
BASE=/home/drq-b/projects/qin2pro/src
WT=/home/drq-b/projects/qin2pro/clean-e013
git -C "$BASE" worktree add --detach "$WT" 02656cbf2b9dfde4bbfc8fe584a02e25943d2144
git -C "$WT" apply /home/drq-b/projects/qin2pro/patches-e013/0001-arm64-dts-sprd-qin2pro-board-and-touch-config.patch
git -C "$WT" apply /home/drq-b/projects/qin2pro/patches-e013/0002-sound-soc-codecs-add-aw87339-driver.patch
git -C "$WT" apply /home/drq-b/projects/qin2pro/patches-e013/0003-e010-aw87339-receiver-and-board-hook.patch
# 固定 O 路径（同一 O 连续重建 -> 逐字节一致；跨 O 仅 GNU build-id 20 B 差异）
export ARCH=arm64 CROSS_COMPILE=/home/drq-b/projects/qin2pro/toolchain/aarch64-linux-android-4.9/bin/aarch64-linux-android-
export KBUILD_BUILD_TIMESTAMP="2026-12-19 00:00:00 UTC" KBUILD_BUILD_USER=builder KBUILD_BUILD_HOST=qin2pro-build KBUILD_BUILD_VERSION=1
O=/home/drq-b/projects/qin2pro/out/e013-same
make O="$O" LOCALVERSION= qin2pro_aw87339_defconfig
make O="$O" LOCALVERSION= olddefconfig
make O="$O" LOCALVERSION= -j8 Image modules
gzip -n -9 -c "$O/arch/arm64/boot/Image" > "$O/Image.gz"
```
- 同路径两轮输出逐字节一致：Image 17,304,800 B sha `d32d0096707fe97f7740c87c4081b04fcb5b0997175b8ea9fd487f14bfd86036`、Image.gz 6,998,086 B sha `e189e293f0b614dc17cb4090ce37b522fa7825185363af1f178cd4c426879274`、vmlinux sha `5c22b4d6…`、两模块 `cc432312…`/`37af2fcb…`；resolved config 3314 键/1194 enabled sha `2758461e…`（与 E-010 完全相同）。
- 边界：仅构建/静态/符号；未启动/未加载模块/未测音频/触摸；**跨 O 路径 Image 有 20 B GNU build-id 差异**（`.text/.rodata/.data` 分节相同），要逐字节复现须固定 O 路径；完整步骤/日志见 `research/NOTES-013.md`、`logs/E-013/`、`research/evidence/2026-12-19/e013_*`。

### E-014 跨 O build-id 单变量实验（仅构建/静态，已验证）
```bash
# VM los-b1，project qin2pro，源 clean-e013，两个全新 O 目录；唯一额外参数 LDFLAGS_BUILD_ID=
export ARCH=arm64 CROSS_COMPILE=/home/drq-b/projects/qin2pro/toolchain/aarch64-linux-android-4.9/bin/aarch64-linux-android-
export KBUILD_BUILD_TIMESTAMP="2026-12-19 00:00:00 UTC" KBUILD_BUILD_USER=builder KBUILD_BUILD_HOST=qin2pro-build KBUILD_BUILD_VERSION=1
for O in /home/drq-b/projects/qin2pro/out/e014-bid-1 /home/drq-b/projects/qin2pro/out/e014-bid-2; do
  make -C /home/drq-b/projects/qin2pro/clean-e013 O="$O" LDFLAGS_BUILD_ID= qin2pro_aw87339_defconfig
  make -C /home/drq-b/projects/qin2pro/clean-e013 O="$O" LDFLAGS_BUILD_ID= olddefconfig
  make -C /home/drq-b/projects/qin2pro/clean-e013 O="$O" LDFLAGS_BUILD_ID= LOCALVERSION= -j8 Image modules
  gzip -n -9 -c "$O/arch/arm64/boot/Image" > "$O/Image.gz"
done
```
- 两目录 defconfig/olddefconfig/build/gzip 全 RC=0、0 warning/0 error；Image 17,304,800 B sha `46e4ddbde788b086481ffcc698b6acf3b74f8422a1364cd6d702ce7622982920`、Image.gz 6,998,063 B sha `4dd463a0c53fdc029997da179b5d16c8bbb53f51563931d48009919552d36b54` 逐字节一致（cmp RC=0）；readelf -n vmlinux Build ID 行 0。
- vmlinux/模块跨 O 仍不同（vmlinux `4e26d862…` vs `6c2a2f2d…`，leds `858505b6…` vs `13ce2855…`，vibrator `62b3e097…` vs `64d3fe2c…`），差异仅为 DWARF 中的 O 目录路径（vmlinux 19 处、模块各 1 处）；strip-debug 后 vmlinux `6282ccb2…`、leds `62924259…`、vibrator `e1b951be…` 两版一致。
- 边界：仅构建/静态；`logs/E-014/detail.log` 的 `.notes` 行是 objcopy dump 失败后的 `.init.text` 残留，不可引用（有效证据：readelf Build ID=0、strip-debug 一致、分节哈希、路径计数、Image note 区探测）。完整步骤/日志见 `research/NOTES-014.md`、`logs/E-014/`、`research/evidence/2026-12-19/e014_*`。

### E-015 boot v1 header id 静态修正（仅静态封装，已验证；未刷写/未重启/未启动）
```bash
# 前置：当前 boot 只读模板 boot-current-readonly.img（sha e0a0a46c…）与 E-010 Image（sha a9e0c502…）
cd C:/Users/drq-b/dsh/qin2pro-kernel
python scripts/pack_bootimg_qin_full.py \
  --template ../qin2pro-local/device-backup/boot-current-readonly.img \
  --kernel ../qin2pro-local/E-010/artifacts/Image \
  --out ../qin2pro-local/E-015/boot/boot-qin2pro-e015-e010kernel-unsigned.img
PYTHONIOENCODING=utf-8 python scripts/bootimg_id_check.py <boot-current-readonly.img> <E-015 candidate>
```
- 输出 `boot-qin2pro-e015-e010kernel-unsigned.img` 36,700,160 B，sha256 `6946c6ef1d80f814d95971fa5ccf8d8af46fe98096a4c6c6210218f12b1b857a`；header id stored=calculated `641aa9fbe1ff76e9d64dff9516ad59b44bf32068000000000000000000000000`；ramdisk `05a40aad…` 与 recovery_dtbo `67523e7b…` 保持；header 相对模板 diff [8,9,576..595,1637]；无 AVB footer/AVB0。
- E-012（sha `109eb4b1…`）为前身，旧 id 保留模板 stock id `1d93e6c3…`（stale）；E-012 与 E-015 `cmp` 仅 20 B 不同（1-based 577..596）。4 个 stock/设备参考镜像 stored==calculated；同输入重封 sha 一致。
- 边界：仅静态封装/公式核验；header id 不是 AVB/签名，E-015 unsigned/无 AVB footer，bootloader 接受性 UNKNOWN；**未刷写/未重启/未启动**；完整步骤/日志见 `research/NOTES-015.md`、`logs/E-015/`、`research/evidence/2026-12-19/e015_*`。

### E-017 AW87339 四阶段固件回调链恢复（仅构建/静态，已验证；未运行/未刷写）
```bash
# VM los-b1，project qin2pro；clean worktree clean-e017 @02656cbf 依次应用 0001→0002→0003→0004
git -C /home/drq-b/projects/qin2pro/src worktree add --detach /home/drq-b/projects/qin2pro/clean-e017 02656cbf2b9dfde4bbfc8fe584a02e25943d2144
WT=/home/drq-b/projects/qin2pro/clean-e017
git -C "$WT" apply /home/drq-b/projects/qin2pro/patches-e013/0001-arm64-dts-sprd-qin2pro-board-and-touch-config.patch
git -C "$WT" apply /home/drq-b/projects/qin2pro/patches-e013/0002-sound-soc-codecs-add-aw87339-driver.patch
git -C "$WT" apply /home/drq-b/projects/qin2pro/patches-e013/0003-e010-aw87339-receiver-and-board-hook.patch
git -C "$WT" apply /home/drq-b/projects/qin2pro/patches-e017/0004-aw87339-restore-chained-firmware-loading.patch
export ARCH=arm64 CROSS_COMPILE=/home/drq-b/projects/qin2pro/toolchain/aarch64-linux-android-4.9/bin/aarch64-linux-android-
export KBUILD_BUILD_TIMESTAMP="2026-12-19 00:00:00 UTC" KBUILD_BUILD_USER=builder KBUILD_BUILD_HOST=qin2pro-build KBUILD_BUILD_VERSION=1
O=/home/drq-b/projects/qin2pro/out/e017-clean
make -C "$WT" O="$O" LOCALVERSION= qin2pro_aw87339_defconfig
make -C "$WT" O="$O" LOCALVERSION= olddefconfig
make -C "$WT" O="$O" LOCALVERSION= -j$(nproc) Image modules
gzip -n -9 -c "$O/arch/arm64/boot/Image" > "$O/Image.gz"
```
- 结果：`BUILD_RC=0 WARNINGS=0 ERRORS=0`；resolved config 与 E-013 相同（109,130 B sha `2758461e…`，diff 0 B）；vmlinux 出现 main+receiver 共 8 个 `aw87339_{kspk,drcv,abrcv,rcvspk}_cfg_loaded` 与 4 个 `aw87339_*.bin`；Image 17,304,800 B sha `a0310ac0b680c3837c71b59f836645fa56bfc256aacae4aee0e5adbc141aab9f`，Image.gz 6,999,620 B sha `d228186140e20fc136d66e6635a68197f407b211d57aaa57d58b7df216cc63b4`，vmlinux 191,822,080 B sha `d416ab8bc1c78bca309ecbeabaafba7e5d27e5030b140d0dc64ac064afd59d13`；模块 leds `26bf7fe5…`、vibrator `baca6d7e…`。
- 边界：仅构建/静态/符号；stock 的全局 BSS int 写（`0xffffff80091c39f0`=1）未复刻、逐字节 printk 近似、rcvspk NULL 日志差异；未加载模块、未运行/启动/刷写/重启，未重封 P3 boot；完整步骤/日志见 `research/NOTES-017.md`、`logs/E-017/`、`research/evidence/2026-12-19/e017_*`。
