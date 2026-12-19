# LANDMINES.md — 环境与已知坑

## 执行环境
- **GitHub API**：本机 `curl` 经 `http(s).proxy=http://127.0.0.1:10808` 可直连；token 在 `C:/Users/drq-b/dsh/.gh_token`（**不得打印/提交**），认证后 5000 req/h。`gh` CLI 未安装。
- **Python 默认编码 GBK**：解析 UTF-8 JSON/文件须 `PYTHONIOENCODING=utf-8` 且 `open(..., encoding='utf-8', errors='replace')`，否则 `UnicodeDecodeError`。
- **web_search**：可返回来源列表，但可能 >60s 才返回（单次 query 更稳）；`web_fetch` 本机曾 fetch failed，正文走 curl。
- **fl_bash 传参**：对象里不能带 `undefined` 字段（binding 需 lossless JSON）；`tools.fl_bash` 的 `workdir` 省略即可。
- 工具调用若在 `Promise.all` 中一个 reject，其他仍可能已执行完毕（以文件为准）。

## 数据/安全
- `.dbg/qin2-et.toml`、`.dbg/90-et-qin2.sh` 等历史文件含 EasyTier `network_secret`：**禁止复制到本仓库/日志/报告**。
- `.gh_token` 同属密钥：只引用路径，不进仓库。
- 本仓库不含任何第三方专有二进制（vendor 树的 .ko/.so 仅列路径清单）。

## 第三方仓库中的错误/误导
- `nos1609/qin2pro_devicetree_recovery` 名字带 qin2pro，实为 Realme RMX3231/RMX3235 树（BoardConfig: `DEVICE_PATH := device/realme/RMX3235`）——不采用。
- `KevinXu07/android_device_qin_qin2pro` BoardConfig.mk:16 `TARGET_BOARD_PLATFORM_GPU := mali-g8mp2` 与 Unisoc PowerVR GE8322 不符——不采用。
- 第三方声明（分区大小、offsets、cmdline）一律待实机/原厂镜像复核，不作为刷机参数。

## 未验证的第三方线索
- KevinXu07 4.14.199 移植：声称能启动 LineageOS 19.1，但 README 自述 WIP（touch fail/audio fail/相机/基带未通）。其文档与实际状态可能随时间变化。
- 社区 PAC v1.1.8 内容已核为原厂构建 251（E-004）；与设备 vendor build 12117 的版本关系未知；其他 PAC 版本未核。

## 2026-12-19 E-003 新增坑（实测）
1. **adb exec-out 二进制损坏**：`adb exec-out su -c cat /dev/block/...` 会把 0x0A 变成 0x0D0A（`boot-active.img` 36781224 B、`boot-trim.img` 36700160 B 全是假的，ramdisk 头变成 `ff 00`）。二进制取证必须 `su cp` 到 /data/local/tmp + `chmod 644` + `adb pull` + `rm`，或走 tar/q2small.tgz；`adb exec-out base64` 经 su PTY 也会截断（只得 57 B）。
2. **adb -d**：Pi 上同时有 10.144.144.7:5555（PLK110）和 10.144.144.11:5555（lineage_chime）；Qin USB 设备无序列号，必须用 `adb -d`。
3. **/proc/cmdline 权限**：shell (uid 2000) 读 /proc/cmdline 报 Permission denied；需 `su -c`。cmdline 含真实 androidboot.verifiedbootstate=orange / flash.locked=0，getprop 的 green/locked=1 是 Magisk 假属性。
4. **Pi SSH**：`root@10.144.144.2` 拒绝，用 `pi`（密钥 C:/Users/drq-b/.ssh/id_ed25519）；Pi 上 python 的 PATH 是 flash-sh，某些命令（hostname 等）不存在。
5. **Windows Python 路径**：`/c/...` 传给 Windows Python 会 FileNotFoundError；用 `C:/...` 绝对路径；需 `PYTHONIOENCODING=utf-8`（GBK 控制台会炸）。fl_bash 内嵌 python heredoc 中 `\n` 转义会被吃掉 → 复杂编辑用文件脚本或 tools.edit。
6. **内核树 checkout/git**：Hadenix 树含 Windows 保留名 `drivers/gpu/drm/nouveau/nvkm/subdev/i2c/aux.c`，需 `git -c core.protectNTFS=false -c core.longpaths=true`；整树 `git grep` / tools.grep 超时（>30–90 s），必须限定子目录或文件名。
7. **KALLSYMS_ALL=n**：设备 /proc/kallsyms 只有文本符号（48809 t/T），symcmp 命中率天然偏低；未命中不能单独作为"驱动不匹配"的结论。
8. **Hadenix ADAPTIVE=y 陷阱**：Hadenix 树中 `CONFIG_TOUCHSCREEN_ADAPTIVE=y` 编译的是 `adaptive-ts/ats_*.o`（设备无任何 ats_* 符号），而设备实际是 `fts_ts`（ZTE `focaltech_touch_V2_2/V3` 系，符号 75/239、69/256 命中）；设备 config 却只有 ADAPTIVE/VENDOR_FOCALTECH 键。直接拿设备 config 在 Hadenix 上构建会编错触摸驱动。
9. **面板 dtsi 不可复用**：Hadenix `lcd_rm67191_mipi_fhd.dtsi` 是 1080×1920（hbp 36/hfp 169/vbp 32/vfp 32/hsync 2/vsync 4、长 init 序列、有 oled-backlight）；设备是 576×1440（hbp 25/hfp 45/vbp 50/vfp 180/hsync 14/vsync 6、init-data 10 字节、无 oled-backlight）。用设备 DTB。
10. **PAC v1.1.8 身份已纠正（E-004）**：内容为 Qin 2 Pro Android 9 原厂发布构建 251（Qin 指纹，2020-11-06，system/vendor/product 一致，无 su/magisk；AVB footer，vbmeta 与设备 vbmeta_bak 相同；DTB/DTBO 同源），by_Sillage 只是 XML 整理者，不能再称“第三方非原厂”。但仍禁止据此整包直刷：现网 eMMC 64GB（mmcblk0 120,832,000 扇区），XML 分区 system 4096 MiB/logo 20 MiB vs 现网 system 3,145,728,000 B/logo 3,145,728 B（其余 33 项同）；system.img 文件 4 GiB（ext4 原始 4,227,117,056 B）> 现网 system 分区，直接 dd/写块不成立；XML 含 FlashTypeID=1/NAND_FDL/YAFFS_IMG2 与 NVBackup（IMEI use=0，部分校准 use=1），但 FDL2 含 eMMC 路径字符串（`The Emmc partition config was used` 等），工具是否自动 eMMC/按 XML 重分区/保留 NV 均 UNKNOWN（C-025/C-026）；整包写入风险含重分区、userdata 擦除、NV/IMEI 覆盖。unpac 的 data_crc 不一致是其 32 位长度截断 bug（重算 0x5e0d 匹配），不要误判 PAC 损坏。
11. **历史日志不等于当前状态**：U-Boot 日志的 `rm67191 read id failed!`、`calc DPI_CLK_SRC failed`，pstore 的 `Internal error: : 96000010 [#1] PREEMPT SMP` 都是历史残留；当前 dmesg 环缓冲从 t≈13161 s 开始（无冷启动 probe）。
12. **私密数据**：`qin2pro-local/Qin2Pro_HANDOVER.md`、`logs/device/{cmdline,getprop,dmesg,...}`、`device-backup/q2small.tgz` 含 IMEI/MAC/序列号/NV，禁止提交到公库。
15. **post-commit 后台 push 有延迟（异步）**：2026-12-19 commit 5f0903a 后立即查 `.git/auto-push.log` 与远端未见更新（后台 push 未完成），随后异步 push 实际送达；期间手动 push 触发 non-fast-forward 拒绝（远端已含该提交）。处理：commit 后先 `git ls-remote origin -h refs/heads/main` 与本地 HEAD 比对，必要时显式 `git push origin main` 并复核；勾在后台上一次同 SHA 已推送时忽略拒绝。
16. **两套原厂固件不同构建，禁止混称**：国内 PAC v1.1.8 = Qin 品牌 **build 251**（2020-11-06，Qin 指纹，system 4GB/XML 分区分区 4096MB）；q2p 国际版包 = SPRD 品牌 **build 12117**（2020-03-23，SPRD 指纹，system 3GB，product `ro.carrier=oversea`）。设备当前 vendor/product/`dtb/dtbo/vbmeta/l_modem` 与 12117 一致（vendor 仅 2024 用户改动：fstab `encryptable` 与 3 个额外文件）；不要把 12117 的镜像/哈希记到 251 名下。
17. **IMEI/NV 不得靠 PAC 补**：两版 XML 都是 `<NVBackup backup="1">` 但 `IMEI` 的 `<BackupFlag use="0">`（校准项 use=1）；包内无逐机 `l_fixnv1/2`、`l_runtimenv1/2`，仅通用 VSIM NV（两版 nvitem blob 同哈希 `f3dbb4c2…`，deltanv 不同）。设备唯一 IMEI/NV 只在现有备份中（`q2small.tgz` 等，私有）。“IMEI 无法识别”是用户听说的风险线索，未在实机复现；整包刷写的 NV 行为 UNKNOWN；在验证工具 BackupFlag/备份-恢复前禁止整包写入。
18. **l_modem AVB hash mismatch 不是国际版独有**：`avbtool verify_image` 对国际版 l_modem 报 `sha256 digest ... does not match digest in descriptor`（image_size 14,156,208，期望 digest `550b17cd…`/salt `2c3755d7…`），但 RSA 签名结构通过；国内 PAC 与现机 l_modem 备份同样不匹配（国际/设备 l_modem sha `92ca9bd8…`，国内 `a44f0965…`）。不能据此判篡改或归因 IMEI bug；原因 UNKNOWN。
19. **AVB 链结论（E-006 更新）**：顶层 vbmeta 仅验证自身签名结构不等于官方来源；E-006 已用 `avbtool verify_image --follow_chain_partitions` 跑两包 full-chain，均止于 l_modem digest mismatch（C-030），此前 vbmeta/boot/system/vendor/product/dtbo/recovery 通过；国内剩余 l_ldsp/l_gdsp/pm_sys/dtb 单独 verify 通过。新增 `scripts/avb_chain_check.py` 逐字节比较父 chain descriptor 与子镜像内嵌公钥，两包 11/11 匹配（C-032）。注意 avbtool follow 本身不比较这两者；顶层公钥 `7728e30f…` 仍未锚定已知 OEM 根，包品牌为 SPRD（非 Qin）、无官方发布说明 ⇒ “DuoQin 官方国际版”来源 UNKNOWN，C-031 INCONCLUSIVE。
20. **avbtool 带分区名的镜像需要同目录同名文件**：verify_image 对 `l_gdsp`/`l_ldsp`/`pm_sys`/`l_modem` 等会寻找 `l_gdsp.bin` 等 sibling 文件；在 Pi `/tmp/q2v` 建符号链接后复验。`--key` 不接受 raw avbpubkey（报需 PEM/私钥），无 `--key` 时用镜像内嵌公钥验证；记录这一区别，避免误判验证失败。
21. **E-005 证据文件名**：`q2p_intl_buildprops.txt`、`q2p_intl_avb_verify.txt`、`q2p_intl_nv_summary.txt` 在 `research/evidence/2026-12-19/`；ZIP/PAC/镜像原件在 Pi `/home/pi/spd-tools/q2p-intl/`，不入公库。证据/文档只含哈希与结构，禁止写入 IMEI/MAC/序列号。
22. **avbtool `--follow_chain_partitions` 的盲区**：它只对 chain descriptor 打印 `Chained but ROLLBACK_SLOT (...) and KEY (...) not specified`，随后用子镜像内嵌公钥递归验证，**不比较**父 descriptor 公钥与子镜像公钥；必须用 `scripts/avb_chain_check.py` 逐字节比较（两包 11/11 key_match=true，C-032）。子镜像 header `rollback_index_location=0` 是 chain 子镜像语义，不等于 descriptor 的 1..11。
23. **ResearchDownload.ini 的 `Repartition=1` 不等于已证实会重分区**：这是国际版 ZIP 内保存的配置状态（`EraseAll=0`、`SaveToLocalFlag=0`、`FileNameWithSN=1`），工具是否启动/点击 Start 时应用、是否对同尺寸分区跳过，均未运行验证。与两包 XML `IMEI BackupFlag use=0`、exe 未备份 IMEI 警告字串组合，构成 H-016 的静态风险线索（C-033），不得写成已证实 IMEI 擦除；未运行 ResearchDownload、未反汇编到调用路径、未刷写实机。
24. **两包 XML 分区尺寸不可混用**：国内 PAC XML `system=0x1000`（4096 MiB）、`logo=20` MiB，大于设备现网 system 3,145,728,000 B、logo 3,145,728 B；国际版 XML `system=3000` MiB、`logo=3` MiB 与现网一致。整包安装国内 PAC 必然牵涉分区布局变化；恢复链验证前不写任何分区。
25. **NAND 标签 vs eMMC 代码字串**：两包 XML 均 `FlashTypeID=1`/`NAND_FDL`，但 FDL2 与 BMPlatform9.dll 含 `CheckEmmcPartition`/`Repartition`/`RepartitionByID`/`ForceRepartition*`/`EraseFlash*`/`EMMC` 等字串（C-033）。既不能用 NAND 标签断言工具不支持 eMMC，也不能据字串断言可安全写 eMMC/重分区/救砖；运行行为 UNKNOWN（H-013/C-025/C-026）。
26. **l_modem AVB mismatch 在 E-006 中再次确认**：两包 full-chain follow 均止于 l_modem `sha256 digest of l_modem.img does not match digest in descriptor`（descriptor image_size 14,156,208；intl/设备 original_image_size 20,431,200），与 C-030 一致；不是国际版独有，原因 UNKNOWN，不得归因篡改或 IMEI bug。
27. **E-006 证据落盘**：`research/evidence/2026-12-19/` 新增 `avb_chain_intl.json`、`avb_chain_domestic.json`、`chain_intl_verify.log`、`chain_domestic_verify.log`、`chain_domestic_remaining_verify.log`、`rd_ini_excerpt.txt`、`rd_xml_excerpt.txt`、`rd_static_strings.txt`（SHA256SUMS 已追加）；原始 INI/PE/AVB 原件仅在 Pi，私有工具未执行，禁止把工具二进制或内部 UNC/使用统计路径入库。
28. **GCC 11 不能直接编 4.4.147（E-007）**：Ubuntu `/usr/bin/aarch64-linux-gnu-gcc` 11.4.0 在 Hadenix 4.4.147 上以退出码 2 失败：`kernel/panic.o`（`arch/arm64/include/asm/cmpxchg.h:38`，`-Werror=array-bounds`）、`kernel/fork.c:1594/1678/1690`（`cgroup_can_fork/cgroup_post_fork/cgroup_cancel_fork`，`-Werror=stringop-overflow`）、`mm/swap_state.c:62 swapin_readahead_hits`（`-Werror=array-bounds`）。这是新编译器告警被 4.4 `-Werror` 放大，不是源码错误；用与两版原厂内核匹配的 AOSP GCC 4.9 成功。不要靠关 `-Werror`/改代码绕过当前阶段。
29. **GCC 4.9 工具链的 Python2 包装脚本**：LineageOS `android_prebuilts_gcc_linux-x86_aarch64_aarch64-linux-android-4.9`（commit `5e030eafe024784a73cdf47e6936ac0dbfc763dc`）解压后 `bin/aarch64-linux-android-gcc` 与 `g++` 是 `#!/usr/bin/python` 脚本，Ubuntu 22.04 VM 无 `/usr/bin/python` 报 bad interpreter；仅将这两文件首行改为 `#!/usr/bin/python3` 即可，工具链 `-dumpmachine=aarch64-linux-android`、版本 `4.9.x 20150123 (prerelease)` 与原厂一致。
30. **浅克隆无 tag 会把 release 变成 `4.4.147+`**：Hadenix 树以 `--depth 1` 克隆时无 git tag，`make` 默认 LOCALVERSION 带 `+`，Image/模块 vermagic 变成 `4.4.147+`，不能与 `4.4.147` 原厂模块对照。构建必须显式 `LOCALVERSION=`（本次 v2 重建后 Image sha `0f83a898…`、模块 vermagic `4.4.147 SMP preempt mod_unload modversions aarch64`）。
31. **olddefconfig 的唯一 enabled 配置增量**：以原厂 config 拷贝 qin2pro_stock_defconfig 构建，`make olddefconfig` 后 1,256→1,257 键、1,190→1,191 y；逐键比较 `onlyB=[CONFIG_SECURITY_SELINUX_POLICYPROC]`、`changed=[]`（Hadenix 默认 y，原厂 config 无此符号）；其余 67 行差异为新增 disabled 符号与改名 disabled 符号。后续运行时若 SELinux policy 异常优先对照该符号；不要把它误记为原厂配置。
32. **云构建环境/传输坑（E-007）**：编译必须走 `cloud-idle/project-build.sh --project qin2pro -- '...'`（隔离目录 `/home/drq-b/projects/qin2pro/{src,out}`，cwd=$PROJECT_SRC；非 jd-p10 命令引用 JD_P10 路径/`/mnt/b` 默认拒绝；共享锁 `/tmp/cloud-idle-build.lock`；禁止手工 release/unhold）。Windows→GCP scp 大文件很慢（17MB Image 在 120s 只传 2.3MB；6.9MB Image.gz 约 120s），优先在 VM 处理产物/仅传 gzip，`run_code` 外层 timeoutMs 需大于 120000；fl_bash PATH 无 gzip，Windows 用 Python gzip 解压。
33. **Image 字节不可直接逐字节复现**：UTS_VERSION 含构建时间，`LINUX_COMPILE_BY`/`LINUX_COMPILE_HOST` 含用户/主机名（Image 内 `drq-b@los-b1`），公开证据已脱敏为 `<user>@los-b1`。固定命令/输入可复现构建流程，但逐字节复现需固定 `KBUILD_BUILD_TIMESTAMP`/`KBUILD_BUILD_USER`/`KBUILD_BUILD_HOST`（本轮未做）；记录哈希时必须记录环境/时间。
34. **adaptive-ts 的 focaltech vendor 线索（E-007）**：Hadenix `drivers/input/touchscreen/adaptive-ts/vendors/ats_focaltech.c` 存在（FT5x46、`focaltech_addrs[]={0x38}`），`ats_core.c` 注册输入名 `ATS_INPUT_DEV`；但设备 kallsyms 无 ats_* 符号且实际输入名 `fts_ts`。不可因文件名含 focaltech 就认定它是 Qin 驱动；仍需按符号/固件/反汇编区分 focaltech_touch_V2_2/V3 与 adaptive vendor 实现（H-010）。
