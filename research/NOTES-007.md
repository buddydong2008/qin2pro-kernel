# NOTES-007 — E-007：候选 A 首次可重复离线构建（GCC 4.9 / 云端 VM）

```text
实验 ID / 日期 / 当前 commit: E-007 / 2026-12-19 / 基于 main 52d92be；源码 Hadenix 4.4.147 @02656cbf2b9dfde4bbfc8fe584a02e25943d2144；本轮新增 scripts/kernel_image_check.py、kernel/configs/qin2pro_stock_defconfig、logs/E-007/、research/evidence/2026-12-19/e007_*，并更新文档
主假设及可证伪条件: H-007 — 候选 A 树可用与设备匹配的 GCC 4.9 离线构建 aarch64 Image 与模块；H-011 — 以设备/原厂 config 为目标在 Hadenix 树上可做最小构建。若 GCC 4.9 构建失败且根因指向 BSP 不兼容，则 H-007/H-011 被削弱；本次只检验“可编译+静态自洽”，不检验启动或硬件行为。
对照组及已知状态: 原厂 boot 内核两份（国内 PAC build 251 kernel 17,357,464 B sha 2f176076402168ddde41a9947aad40696ae4c68b6e40c1f3e233121878b41a2a；国际版 build 12117 kernel 17,357,464 B sha 9b3e411b5f2ffeac44c3dc0b6d8f27593742c6df6bbf6834a2b9491bd4b0ddfb），二者均内嵌同一 IKCONFIG（文本 d5cd8a5c…，108,482 B）；设备 /proc/config.gz 解压文本同哈希；两者均为 #1 构建、GCC 4.9.x 20150123。失败对照：同树用 Ubuntu GCC 11.4.0 构建（build-gcc11.log，rc=2，未产出）。
唯一因果变量 / 其余组件是否哈希相同: 构建输入仅换源码基线为 Hadenix 4.4.147（未改任何 C/头文件、未打补丁）；defconfig 与设备/两版原厂内嵌 config 逐字节相同，make olddefconfig 后唯一 enabled 增量为 CONFIG_SECURITY_SELINUX_POLICYPROC=y（其余仅 disabled 新符号/改名）。原厂镜像与实验 Image 不可逐字节比较（源码不同、环境不同）。
原厂/实验镜像 SHA-256 与大小: 实验 Image 17,080,928 B sha256 0f83a8988a330546366088abfa7d8c9c8b62d10112b38eda955259277d1a7934（release 4.4.147，GCC 4.9）；Image.gz 6,906,510 B sha256 741b7c82d58c1203eb7ebbf94d9854b1bc48c0e6ba85858add8d9e9079280d7e；leds-sprd-bltc-rgb.ko 266,240 B sha256 7ee91716ed7852268eb96bf70d3fb073d5215cd488f6aaea3031587a4e15d545；sprd_vibrator.ko 234,168 B sha256 df1900ff009878210f58fc9b695d393f3adb9c1eb550134044a05647c4378d7c。未采用 v1（未设 LOCALVERSION，release 4.4.147+，Image sha ab4a871b…）。
构建环境、命令、退出码: 云 VM los-b1（Ubuntu 22.04 x86_64，8 vCPU，31GiB，内核 6.8.0-1077-gcp，根盘 194G），经 cloud-idle/project-build.sh --project qin2pro（gcloud 账号 johnsmith02439xxxx@gmail.com，项目 cloud-engine-4999，zone us-central1-a）；隔离目录 /home/drq-b/projects/qin2pro/{src,out}，共享锁 /tmp/cloud-idle-build.lock，hold 自动释放。命令：export ARCH=arm64; export CROSS_COMPILE=$PROJECT_ROOT/toolchain/aarch64-linux-android-4.9/bin/aarch64-linux-android-; make O=$PROJECT_OUT/build-gcc49 qin2pro_stock_defconfig; make O=... olddefconfig; make O=... LOCALVERSION= -j$(nproc) Image; make O=... LOCALVERSION= -j$(nproc) modules。GCC 4.9 构建退出码 0（日志无 warning/error）；GCC 11 退出码 2。完整命令/哈希见 research/evidence/2026-12-19/e007_build_summary.txt。
操作与真实设备身份/分区（脱敏）: 本轮未操作真实设备：无 ADB 命令、无重启、无读写分区、无刷写；仅云端编译 + 本机静态解析。未收集/输出设备标识。
预期结果: GCC 4.9 能以原厂 config 为起点完成 defconfig→olddefconfig→Image→modules；输出为有效 arm64 raw Image，release=4.4.147，嵌入 config 与构建 .config 一致；模块 vermagic 为 4.4.147 SMP preempt mod_unload modversions aarch64。若失败，日志应指向具体缺失接口/头文件/配置。
实际观察与完整日志链接: 见 §1–§5；全量日志在 logs/E-007/（12 个文件，脱敏 <user>；哈希见 logs/E-007/SHA256SUMS）；静态核验输出 research/evidence/2026-12-19/e007_kernel_image_check.txt（sha256 91beaa9fe7bc1a0aaf1305cb871465506a772e8583557270e2db2645678cd587）；构建摘要 e007_build_summary.txt；私有产物 qin2pro-local/E-007/artifacts/（Image、Image.gz、2 .ko）。
结论: PASS（仅 P2 构建层面：Image+2 个 in-tree 模块生成、arm64 头/版本/嵌入配置静态自洽、0 warning；启动/功能 NOT_TESTED）。允许将 GCC 4.9 构建流程作为后续板级适配的可重复起点；不得将本次称为“内核可启动”或 P2 全部完成。
替代解释 / 局限: 仅证明源码树在 GCC 4.9 + 原厂 config 下可编译；未编译/替换触摸驱动（Hadenix CONFIG_TOUCHSCREEN_ADAPTIVE=y 编 ats_*，与设备 fts_ts 冲突仍在）、未移植 aw87339、未编译设备 DTS/DTBO、未做 boot 封装/AVB；olddefconfig 新增 CONFIG_SECURITY_SELINUX_POLICYPROC=y 是唯一 enabled 配置差异，其对 SELinux/启动的影响未验证；浅克隆无 git tag，必须显式 LOCALVERSION= 才得 4.4.147；Image 字节含构建时间/用户/主机，逐字节复现需固定 KBUILD_BUILD_TIMESTAMP/KBUILD_BUILD_USER/KBUILD_BUILD_HOST（未做）；编译成功不等于 BSP ABI 兼容。
回退结果: 不适用（无设备写入；仓库仅新增证据与脚本；失败产物 v1 未采用）
下一步: 1) 以设备 DTB/DTBO 为源整理可编译板级 DTS（RM67191 576×1440、fts_ts@0x38、aw87339、backlight、gpio-keys 等）；2) 解决触摸配置：明确设备 fts_ts 与 Hadenix FTS_V2_2/V3 或 adaptive-ts/vendors/ats_focaltech.c 的对应关系（H-010）；3) 检索/移植 aw87339（H-009，可后置）；4) 生成 boot.img 候选（原厂 header v1、ramdisk=0 等）并做静态核对——仍不刷写；5) P3 启动需用户明确授权与恢复链确认；6) 审计方核对 E-007 构建/配置证据。
```

## 1. 环境与工具链
- 用户 2026-12-19 授权 Windows gcloud 用 johnsmith 账号申请云端构建机；按全局规则经 `cloud-idle/project-build.sh --project qin2pro` 执行，未改默认 gcloud 配置，未使用 JD_P10 目录。VM los-b1 规格与隔离路径见摘要文件；构建结束 hold 自动释放。
- 第一次用 Ubuntu `/usr/bin/aarch64-linux-gnu-gcc` 11.4.0 失败（`logs/E-007/build-gcc11.log`，退出码 2）：`kernel/panic.o` 在 `arch/arm64/include/asm/cmpxchg.h:38` 触发 `-Werror=array-bounds`；`kernel/fork.c:1594/1678/1690` 的 `cgroup_can_fork/cgroup_post_fork/cgroup_cancel_fork` 触发 `-Werror=stringop-overflow`；`mm/swap_state.c:62 swapin_readahead_hits` 触发 `-Werror=array-bounds`。归因：新编译器新增告警被 4.4 内核 `-Werror` 放大，不是源码错误；未通过改代码或关警告绕过。
- 匹配工具链：LineageOS 镜像的 AOSP GCC 4.9 预编译包（branch lineage-19.1，commit `5e030eafe024784a73cdf47e6936ac0dbfc763dc`），解压到 VM `$PROJECT_ROOT/toolchain/aarch64-linux-android-4.9`（74M）。其 `bin/aarch64-linux-android-gcc` 与 `g++` 为 Python2 包装脚本（`#!/usr/bin/python`），VM 无 `/usr/bin/python` 报 bad interpreter；仅将这两个文件首行改为 `#!/usr/bin/python3`。验证 `real-aarch64-linux-android-gcc (GCC) 4.9.x 20150123 (prerelease)`，`-dumpmachine` 为 `aarch64-linux-android`，与两版原厂内核 banner 的 `gcc version 4.9.x 20150123 (prerelease) (GCC)` 一致。

## 2. 配置与 olddefconfig 差异
- 输入：`kernel/configs/qin2pro-device-4.4.147.config`（108,482 B，4,156 行，3,296 键，1,192 enabled，sha256 `d5cd8a5c…`），即设备 `/proc/config.gz` 解压结果；本轮确认设备 `/proc/config.gz`、国内 PAC boot 内嵌 IKCONFIG、国际版 boot 内嵌 IKCONFIG 三者文本完全一致（gzip payload sha `aaec4b21…`），故 E-003 将其当作仅设备运行内核配置的表述不准确（应记为原厂 build 251/12117/设备三处共用配置）。
- 复制为 `arch/arm64/configs/qin2pro_stock_defconfig`（与源文件逐字节相同）；`make qin2pro_stock_defconfig && make olddefconfig` 后 1,256→1,257 键、1,190→1,191 y、2 m；逐键比较 `onlyA=[]`、`onlyB=[CONFIG_SECURITY_SELINUX_POLICYPROC]`、`changed=[]`。67 行 diff 中其余为新增 disabled 符号（NFC、ZTE_TOUCHSCREEN、CHARGER_SYV697、BATTERY_CAPACITY_LEARNING、USB_MAC、ZTE_LCD_*）和改名 disabled 符号（INPUT_N2DM_I2C→ZTE_SENSOR_COMMON、INPUT_STK8BAXX_I2C→INPUT_SX932X）。完整 diff 在 `logs/E-007/config-after-olddefconfig-gcc49.diff`。
- 这意味着 Hadenix 树默认启用 `CONFIG_SECURITY_SELINUX_POLICYPROC=y`（原厂 config 中无此符号），是相对原厂配置唯一的 enabled 差异；后续运行时若出现 SELinux policy 相关异常，应首先对照该符号，但在当前阶段不因未知而盲目关闭。

## 3. 构建结果
- 第一次 GCC 4.9 构建（未加 `LOCALVERSION=`）：因浅克隆无 git tag，内核 release 变成 `4.4.147+`，模块 vermagic 也带 `4.4.147+`，不适合作为与原厂 `4.4.147` 模块/内核对照；Image 17,080,928 B sha `ab4a871b…`，0 warning，不采用（保留日志 `logs/E-007/build-gcc49.log`）。
- 加 `LOCALVERSION=` 重跑（同一 O= 目录增量）：release `4.4.147`；Image 17,080,928 B sha `0f83a898…`；Image.gz 6,906,510 B sha `741b7c82…`；构建日志 `logs/E-007/build-gcc49-v2.log` 0 warning/0 error。
- 模块：`leds-sprd-bltc-rgb.ko` 266,240 B sha `7ee91716…`；`sprd_vibrator.ko` 234,168 B sha `df1900ff…`；`logs/E-007/build-modules-gcc49-v2.log` 显示 `MODPOST 2 modules`，vermagic `4.4.147 SMP preempt mod_unload modversions aarch64`。
- `compile.h`：UTS_MACHINE arm64，UTS_VERSION `#2 SMP PREEMPT Sat Dec 19 04:26:56 UTC 2026`，LINUX_COMPILER `gcc version 4.9.x 20150123 (prerelease) (GCC) `；sha256 `2f5b5448…`。

## 4. 静态核验（scripts/kernel_image_check.py）
- 新增 `scripts/kernel_image_check.py`（Python 3 标准库，无第三方依赖）：解析 arm64 Image header 偏移 0x38 的 `ARMd` magic、text_offset、image_size、flags、Linux version 字符串，以及内嵌 IKCONFIG（IKCFG_ST/IKCFG_ED gzip）；可选 `--out-config` 导出嵌入配置。
- 实验 Image：magic `41524d64`（ARMd）位于 0x38；text_offset=524288；header_image_size=19124224；flags=10；linux_version 为 `Linux version 4.4.147 (<user>@los-b1) (gcc version 4.9.x 20150123 (prerelease) (GCC) ) #2 SMP PREEMPT Sat Dec 19 04:26:56 UTC 2026`（本仓库输出已脱敏）；IKCFG_ST=9664256、IKCFG_ED=9688869；嵌入配置文本 108,866 B sha256 `c05ec54a…`，与 build `.config` 逐字节相同（diff -q rc=0）；gzip payload sha `105e82b7…`。
- 原厂对照：国内 PAC kernel 17,357,464 B sha `2f176076…`、国际版 kernel 17,357,464 B sha `9b3e411b…`；两者 text_offset=524288、header_image_size=19398656、flags=10、IKCFG 偏移 9668352..9692875、嵌入配置文本 108,482 B sha `d5cd8a5c…`、gzip sha `aaec4b21…`。
- 结论：输出确为 arm64 Linux Image，版本 `4.4.147`，嵌入配置与构建 `.config` 自洽；这只是静态格式/版本/配置核验，不是启动或功能验证。

## 5. 边界、哈希与下一步
- 本轮未构建 boot.img/recovery.img/DTB/DTBO，未修改任何内核源码或补丁，未应用触摸/aw87339 适配；`git status` 的 Hadenix 树在 VM 上除新增未跟踪 defconfig 外干净。
- 不可宣称：内核可启动、板级 DTS 可用、触摸/显示/音频/电源/基带正常、原厂 ABI 兼容、P2 门槛全部通过。可宣称：候选 A 树在匹配 GCC 4.9 与设备/原厂 config（仅 olddefconfig 新增 POLICYPROC）下可离线产出有效 arm64 Image 与 2 个 in-tree 模块，0 warning，日志/哈希/命令可复现（需显式 LOCALVERSION=）。
- 复现限制：Image 的 UTS_VERSION 含编译时间与 `LINUX_COMPILE_BY/HOST`；本次未做固定 KBUILD_BUILD_TIMESTAMP/USER/HOST 的逐字节复现实验；本文件与摘要记录了命令与产物哈希。
- 下一步优先级：① 触摸映射（设备 fts_ts vs Hadenix FTS_V2_2/V3、`adaptive-ts/vendors/ats_focaltech.c`，H-010）；② 板级 DTS（设备 dev_dtb.dts + dtbo overlay → 可编译 DTS，RM67191 576×1440、fts_ts@0x38、aw87339、backlight、gpio-keys）；③ aw87339 源码检索/移植（H-009，可后置）；④ boot.img 封装静态核对（原厂 header v1 等，P3 前）；⑤ 向审计方提交本实验并更新 AUDIT.md。

## 6. 审计请求
- 请核对：E-007 的“P2 构建层面 PASS”表述是否恰当；olddefconfig 唯一 enabled 增量 POLICYPROC 是否需要在本阶段处理；GCC 4.9 预编译包装脚本仅改 shebang 是否可接受为固定工具链记录；设备 DTB 作为板级 DTS 源与触摸驱动选择的下一步最小实验是否合理。
