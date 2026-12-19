# Qin 2 Pro（s9863a1h10）内核重建 — 项目工作区

> 工程规范：[AGENTS.md](AGENTS.md)（v1.0，原件 sha256 `f5568fa2c9a406f66f4b407435996813f6888279e45ac8528d0c9b9fb0a2e5f2`，218 行，未改动）。
> 本文件 = 项目现状 / 目标 / 入口 / 下一步；每次实质进展同步更新。
> 仓库：https://github.com/buddydong2008/qin2pro-kernel （main）。研究/文档在 main；内核实验改动走独立工作分支。
> 最近更新：2026-12-19 E-007（云 VM 用 AOSP GCC 4.9 首次成功构建 arm64 Image 与 2 个 in-tree 模块，0 warning；原厂/设备三处 IKCONFIG 完全一致）。证据：research/NOTES-007.md、research/evidence/2026-12-19/e007_*、logs/E-007/。

## 当前阶段（2026-12-19 E-007 后）

| 阶段 | 状态 | 摘要 |
|---|---|---|
| P0 材料与恢复链 | **进行中** | 实机只读采集完成（曾通过 Pi USB `adb -d`）：uname 4.4.147 #2、/proc/config.gz、DTB/DTBO/runtime FDT、kallsyms、分区表、pstore、U-Boot log；2026-12-19 已修复 Pi 的无线 ADB（ASUS Wi-Fi 重连后 0% loss，USB 线可拔下；具体地址与设备标识不入库）。原厂 Android 9 内容两套：① PAC v1.1.8 = Qin build 251（2020-11-06，system 4GB，E-004）；② q2p 国际版包 = SPRD build 12117（2020-03-23，system 3GB，E-005），与现机 vendor/product 内容、dtb/dtbo/vbmeta/l_modem 一致（vendor 仅用户改动）。E-006：两包 11/11 chain 公钥与子镜像内嵌公钥一致；full-chain 在 l_modem 因 digest mismatch 中止，OEM 根未锚定；包内 ResearchDownload.ini 保存 Repartition=1/EraseAll=0/SaveToLocalFlag=0，XML IMEI BackupFlag use=0，exe 警告未备份 IMEI 将被擦除，eMMC/重分区字串存在；运行/反汇编未验证。两套构建不能混用，整包写入/重分区/NV 行为未确认；IMEI 风险未证实；恢复链、冷启动 dmesg 仍缺；无写实机授权 |
| P1 源码寻访与基线评分 | **条件性通过** | 基线固定：Hadenix 4.4.147 @02656cbf（`C:/Users/drq-b/dsh/qin2pro-kernel-tree`，56050 files）。E-003 证据：config 与 A1_EU enabled 差 3/26；符号命中 DSI 188/206、ADF 86/217、fan54015 26/42、focaltech 75/239；adaptive-ts 0/125。E-007 补充：设备 /proc/config.gz 与两版原厂 boot 内嵌 IKCONFIG 完全一致（C-034，sha `d5cd8a5c…`）。适配缺口：触摸符号映射、aw87339 缺失、设备 DTB 需作板级源、ZTE 专属项剔除。见 research/BASELINE.md |
| P2 可重复构建 | **进行中（首次构建成功，仅构建层面）** | E-007：经 `cloud-idle/project-build.sh --project qin2pro`（用户授权的 johnsmith gcloud 账号）在 los-b1 用 AOSP GCC 4.9 预编译工具链（LineageOS commit `5e030eaf…`）构建；以原厂 config 拷贝 `kernel/configs/qin2pro_stock_defconfig` 为输入，olddefconfig 唯一 enabled 增量 `CONFIG_SECURITY_SELINUX_POLICYPROC=y`；`LOCALVERSION=` 构建 exit 0、0 warning；Image 17,080,928 B sha `0f83a898…`（release 4.4.147），`leds-sprd-bltc-rgb.ko`、`sprd_vibrator.ko` 两模块 vermagic 4.4.147；嵌入 config 与 .config 一致。Ubuntu GCC 11.4 首次失败（-Werror=array-bounds/stringop-overflow，非源码错误）。**未构建 boot.img/DTB/DTBO，触摸映射/aw87339 未适配，未启动/未刷写**；P2 门槛尚未整体通过 |
| P3 最小启动 | 未开始 | 需用户授权与恢复链确认；禁止在无授权与无恢复链时写实机/重启 |
| P4 子系统恢复 | 未开始 | 已知缺口：aw87339 音频 PA 驱动（H-009）；触摸映射（H-010） |
| P5 集成交付 | 未开始 | — |

## 目录
- `research/`：DEVICE / CLAIMS（C-001..C-036）/ BASELINE / MANIFEST / HYPOTHESES（H-001..H-016）/ NOTES-001..007 / LANDMINES / evidence/2026-12-19/（含 SHA256SUMS、e007_build_summary.txt、e007_kernel_image_check.txt）
- `kernel/`：BASE.txt、configs/qin2pro-device-4.4.147.config、configs/qin2pro_stock_defconfig（与设备 config 同哈希）、patches/（空）
- `scripts/`：bootimg_inspect.py、capture-device.sh、diff_configs.py、config_diff.py、symcmp.py、avb_inspect.py、avb_chain_check.py、kernel_image_check.py（arm64 Image header/version/IKCONFIG 静态解析）
- `logs/E-007/`：12 个脱敏构建日志/配置差异/工具链记录（完整命令与哈希见 MANIFEST §4c）
- `AUDIT.md`：独立审计入口（本仓库根）
- 本地私有材料（不入库）：`C:/Users/drq-b/dsh/qin2pro-local/`（PAC 提取物、q2small 备份、设备日志、work/dts、E-007/artifacts 与 E-007/config）；Pi `/home/pi/spd-tools/qin2pro/`、`/home/pi/spd-tools/q2p-intl/`（q2p 国际版解包）、`/home/pi/spd-tools/q2p国际版系统.zip`

## 开工记录（预算 / 权限 / 限制）
- 时间、算力、API 预算：用户未指定 ⇒ 按低成本离线预研推进；E-007 云端构建使用用户 2026-12-19 授权的 johnsmith gcloud 账号、项目 cloud-engine-4999、VM los-b1（8 vCPU/31GiB，经 project-build.sh 自动 hold/release）。
- 权限：本机文件读写、公网只读检索；Pi 10.144.144.2 SSH（pi）、只读 adb（USB 或无线，su 只读采集）；Windows gcloud 云构建授权已使用（johnsmith 账号）。**无实机写/重启/解锁授权**（E-007 仅云端构建+静态解析，未重启、未写任何分区、未操作设备）。
- 访问限制：Qin USB 无序列号时须 `adb -d`；Pi 上另有 10.144.144.7:5555（PLK110）、10.144.144.11:5555（lineage_chime）无关设备；无线 ADB 修复过程保留在会话记录，口令不写入仓库。
- 构建环境：los-b1 源树 `/home/drq-b/projects/qin2pro/src`、输出 `/home/drq-b/projects/qin2pro/out/build-gcc49`、工具链 `/home/drq-b/projects/qin2pro/toolchain/aarch64-linux-android-4.9`；VM /home/drq-b 持久，/mnt/b 停机即丢；本地 Windows 未安装内核交叉工具链，构建一律走云端 wrapper（详见 cloud-idle/README.md §11）。

## 下一步（最小动作）
1. **Agent（P2/P4 离线推进，无需实机）**：
   - E-007 已完成并入库：read `research/NOTES-007.md`、`logs/E-007/`、`research/evidence/2026-12-19/e007_*`；
   - 触摸映射（H-010）：对比设备 fts_ts 符号/固件与 Hadenix `focaltech_touch_V2_2`/`v3`、`adaptive-ts/vendors/ats_focaltech.c`，确定构建配置；
   - 设备 DTS/DTBO 整理为可编译板级输入（以 `dev_dtb.dts`/`dev_dtbo.dts` 为源，RM67191 576×1440、fts_ts@0x38、aw87339、sprd_backlight、gpio-keys），生成 DTB 并与原厂/设备核对；
   - 检索/移植 aw87339 驱动（H-009，可后置但 P4 前必需）；
   - boot.img 静态封装候选（原厂 header v1、pagesize 2048、kernel_offset 0x8000、ramdisk_size=0 等）并做哈希/AVB/签名边界核对；**不刷写**；
   - 审计方核对 E-007 构建、配置差异（POLICYPROC）与后续最小实验；更新 AUDIT.md。
2. **用户（P0/P3）**：当前无写实机授权；P3 最小启动前需确认恢复链（原厂 boot/recovery 可回退、PAC 工具与 NV 保全）并给出明确写/重启授权。若需冷启动 dmesg/pstore，授权一次只读重启采集；现有设备 NV 备份请勿删除（IMEI 风险线索）。
3. **风险红线**：恢复链确认前不刷写实机；bootloader/分区表/射频/NV/preloader/super/userdata 等关键区域不写；boot-active/boot-trim 损坏备份禁用；不得把 E-007 构建成功当成内核可启动。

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
- 未建立：boot.img 打包、DTB 构建、触摸/aw87339 适配（待后续实验）。
