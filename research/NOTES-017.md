# NOTES-017 — E-017 AW87339 四阶段固件回调链恢复（静态与构建）

## 实验 ID / 日期 / 当前 commit
- 实验 ID：E-017；日期：2026-12-19。
- 实验开始时项目仓库 HEAD：`ada2c9fea55465e00d9fb0d87238912336df15ec`（E-016）；本次新增 0004 补丁、证据与文档随 E-017 提交。
- 阶段：P2/P4 前置离线修复；仅补丁、隔离 clean worktree 云端构建与静态/符号检查，无实机操作（未写/未重启/未启动/未加载模块）。

## 主假设及可证伪条件
- H-021 / H-028：E-010 补丁 0003 删除了 0002 中三个 AW87339 firmware `cfg_loaded` 回调，导致候选相对 stock 的固件加载链不完整；在既有 0001–0003 系列上追加 0004，恢复 main+receiver 的 kspk→drcv→abrcv→rcvspk 四阶段回调链，可在不改配置/不动其他驱动的前提下构建，且 vmlinux 出现全部 8 个回调符号与 4 个固件名。
- 可证伪条件：0004 在 clean baseline + 0001–0003 上应用失败；GCC 4.9 构建出现 error 或 warning；resolved config 偏离 E-013；vmlinux 不出现 8 个回调符号或 4 个固件名；或 source diff 超出预期。

## 对照组及已知状态
- stock 参照：build 12117 `vmlinux` 的 main/receiver 反汇编（本地 `C:/Users/drq-b/dsh/qin2pro-local/work/e010_cmp/stock_12117_main.dis`，sha256 `8b9b865770e04711cc9ea04ce629d12cf2a3726ee1ac49ddd3b0381404c91269`；`stock_12117_vmlinux.nm` sha256 `468eec660518a4925be2f99380ea66cf556d925d50241b87d077ecc621d608f2`）。静态观察到 `set_update` 清四个 flag 后先请求 `aw87339_kspk.bin`，回调再按 kspk→drcv→abrcv→rcvspk 链式请求；详见 `research/evidence/2026-12-19/e017_stock_callback_notes.txt`。
- E-010/E-013 候选：补丁系列 0001–0003（E-013 LF-only 0003 sha `94c7e13761a374291ac50dd78352b17ab7230afab7d64f3f9dbbcba9b486ccdc`）构建成功但 vmlinux 只保留/新增 kspk 回调，缺 drcv/abrcv/rcvspk 三回调（C-055/H-021）。E-013 resolved config 3314 键/1194 enabled，sha `2758461ee250ad975e7adee847f8981fe2b7488dbd221e61fe01e415c9de8d5e`。
- 本次仅以 0004 作为相对 E-013 源树的新增因果变量；E-017 采用新的 clean worktree `clean-e017`，配置与编译工具链/环境按 E-013 固定设置，resolved config 与 E-013 逐字节相同。

## 唯一因果变量 / 其余组件是否哈希相同
- 唯一源码变量：新增 `kernel/patches/0004-aw87339-restore-chained-firmware-loading.patch`（338 行/10,683 B，sha256 `e0a5a3ec9b7d791d71449859a5a587bf3bbb08e79d02e4b337d9774c92aadcd9`，LF-only），修改 `sound/soc/codecs/aw87339_audio.c` 与 `aw87339_audio_receiver.c`，为两者恢复 4 个 firmware 回调/链式请求与 helper。
- 未改：Hadenix 基线 commit、0001–0003 补丁、配置 `qin2pro_aw87339_defconfig`、工具链、编译器环境、生成配置。补丁在 clean baseline 上按 0001→0002→0003→0004 顺序 `git apply` 全部成功。
- 源码哈希（`source-hashes.txt`）：`aw87339_audio.c` sha `54527e12bef30795a88d0272be4cdfe15c2e99649a0c9aa515e2c8b4c7508471`；`aw87339_audio_receiver.c` sha `841042fc18e0e2e3b28d4132e52e1fc65613a3ca0199ec2194292a85a32b59aa`；helper `aw87339_audio.h` sha `ccdb2a88e8a4be64aa6c35a06808939294f495798bcafc5e6f83e7167d3d2c5d`；Kconfig/Makefile/hook/headset 哈希见日志文件。

## 构建环境、命令、退出码
- 通道：用户已授权的 Windows gcloud johnsmith 账号 / `cloud-engine-4999` / VM `los-b1`，经 `cloud-idle/project-build.sh --project qin2pro --timeout 1800 -- ...`（自动预热/hold/共享锁），在 VM 上执行 `PROJECT_ROOT=/home/drq-b/projects/qin2pro` 的脚本。
- 源：`git -c core.protectNTFS=false worktree add --detach $PROJECT_ROOT/clean-e017 02656cbf2b9dfde4bbfc8fe584a02e25943d2144`；依次 `git apply --whitespace=nowarn` 0001、0002、0003、0004。
- 工具链：`$PROJECT_ROOT/toolchain/aarch64-linux-android-4.9/bin/aarch64-linux-android-`（GCC 4.9 系列；与 E-013 固定工具链一致，记录见 BASELINE/MANIFEST）。
- 环境：`ARCH=arm64`、`KBUILD_BUILD_TIMESTAMP="2026-12-19 00:00:00 UTC"`、`KBUILD_BUILD_USER=builder`、`KBUILD_BUILD_HOST=qin2pro-build`、`KBUILD_BUILD_VERSION=1`、`LOCALVERSION=`；`gzip -n -9`。
- 命令与退出码：`make O=/home/drq-b/projects/qin2pro/out/e017-clean LOCALVERSION= qin2pro_aw87339_defconfig`（defconfig.log）；`make O=... LOCALVERSION= olddefconfig`（olddefconfig.log）；`make O=... LOCALVERSION= -j"$(nproc)" Image modules`（build.log）。整体 `BUILD_RC=0`、`WARNINGS=0`、`ERRORS=0`。
- 证据归档：VM `/home/drq-b/projects/qin2pro/out/E-017/`；小文件 tar 到本地 `qin2pro-local/work/e017-evidence.tgz`（sha256 `1390b5c28e814b3cb3a280ed6e80f263d2cb63ae70f155dbf367ef6c797a044a`），解包 `qin2pro-local/work/e017-evidence/`，并复制到仓库 `logs/E-017/`（15 文件 + README + SHA256SUMS）。Image/Image.gz/vmlinux 大文件保留在 VM，不入公库；尝试 scp 大镜像超时且本地部分文件已删除，未保存本地 Image。

## 产物哈希与大小
- Image：17,304,800 B，sha256 `a0310ac0b680c3837c71b59f836645fa56bfc256aacae4aee0e5adbc141aab9f`。
- Image.gz：6,999,620 B，sha256 `d228186140e20fc136d66e6635a68197f407b211d57aaa57d58b7df216cc63b4`。
- vmlinux：191,822,080 B，sha256 `d416ab8bc1c78bca309ecbeabaafba7e5d27e5030b140d0dc64ac064afd59d13`。
- 模块：`leds-sprd-bltc-rgb.ko` sha256 `26bf7fe5cc39a62a6446c18a58eb2863d4884089c26a0b8a31d2bb87aeb78661`；`sprd_vibrator.ko` sha256 `baca6d7e1fcbacfd0994518b63682c4a109ae257be2738eb5af1f08301e0884a`；两者 vermagic 均为 `4.4.147 SMP preempt mod_unload modversions aarch64`。
- resolved config：109,130 B，sha256 `2758461ee250ad975e7adee847f8981fe2b7488dbd221e61fe01e415c9de8d5e`；与 E-013 `config-vs-e013.diff` 0 B。kernel release `4.4.147`。

## 操作与真实设备身份/分区（脱敏）
- 无实机操作；未连接 Qin 2 Pro、未读写任何分区、未重启、未启动、未加载模块；仅使用此前已落盘的 stock 反汇编/nm 与本轮云端构建产物。

## 预期结果 / 实际观察
- 预期：0004 干净应用、构建 0 warning/error、resolved config 与 E-013 完全相同、vmlinux 出现 main+receiver 共 8 个 `aw87339_{kspk,drcv,abrcv,rcvspk}_cfg_loaded` 符号与 4 个固件名，源码仅改动 AW87339 回调路径。
- 实际：全部 APPLIED；`BUILD_RC=0 WARNINGS=0 ERRORS=0`；build.log 3006 行中 `aw87339_audio.c` 在 784 行、`aw87339_audio_receiver.c` 在 795 行编译，最终生成 vmlinux（2986/2993 行）和 2 个模块（3004/3005 行），grep `warning:`/`error:` 为 0。
- `CALLBACK_SYMBOLS=8`：`aw87339_abrcv_cfg_loaded`（`ffffff80087cb78c` / `ffffff80087ccea4`）、`drcv`（`ffffff80087cba98` / `ffffff80087cd794`）、`kspk`（`ffffff80087cb978` / `ffffff80087cd674`）、`rcvspk`（`ffffff80087cb8ac` / `ffffff80087cd5a8`）；两地址组对应主/副实例。
- `FIRMWARE_NAMES=4`：`aw87339_abrcv.bin`、`aw87339_drcv.bin`、`aw87339_kspk.bin`、`aw87339_rcvspk.bin`（vmlinux strings）。
- `key-symbols.txt` 还含 `aw87339_fw_store.part.4`/`.part.8`、全部现有 aw87339/board hook/headset getter 符号与 `fts_crc16_calc_host`；`ats_probe` 未列出。
- 源码级对照（`e017_stock_callback_notes.txt`）：stock main/receiver set_update 清 flag #14–#17 后请求 kspk，回调链请求 drcv→abrcv→rcvspk；NULL firmware 路径打印 failed 后继续请求下一阶段，分配失败停止链，request 失败清下一 flag；E-017 helper/callback 实现了这些主分支。

## 结论 / 替代解释 / 局限
- 结论：**PASS（构建/静态）**。0004 在 clean baseline+0001–0003 上可复现应用；GCC 4.9 构建 exit 0、0 warning/0 error；配置与 E-013 完全相同；main+receiver 共 8 个回调符号与 4 个固件名齐全；E-010/E-013 中“三回调缺失”的静态缺口在 E-017 候选补丁中已修复。对应新主张 C-057（构建/符号）与 C-058（stock 链式固件加载静态观察）；C-055 保留为 E-010/E-013 历史观察并加 E-017 修订说明；H-021 仍为运行时 OPEN，H-028 记录本实验的构建/符号结果。
- 替代解释/局限（必须保留）：① E-017 不是指令级等价复刻：stock rcvspk 成功路径还写全局 BSS int 1（`0xffffff80091c39f0`，基址 `0xffffff80091c39c8` +40），候选未复刻，nm 无符号名映射、语义 UNKNOWN；② stock rcvspk NULL 固件路径只返回，候选 helper 返回 1 后打印 `all fw update complete`；③ 每字节 printk 格式仅为近似；④ 仅检查了符号与源码，未执行 probe/固件请求/音频通路，未证明固件在设备上存在或加载成功；⑤ 未重封 P3 boot.img，当前 P3 候选仍是 E-015（E-010 kernel），不是 E-017 Image；⑥ P3 仍需恢复链确认与用户 A/B/C 授权。
- 回退结果：本轮未改动设备与稳定分支历史；如不采用 0004，回退即不应用该补丁/删除补丁与新增证据（本轮新增文件）；E-013 系列可用性不受影响。

## 证据链接
- `research/evidence/2026-12-19/e017_build_summary.txt`
- `research/evidence/2026-12-19/e017_stock_callback_notes.txt`
- `logs/E-017/`（15 文件 + README + SHA256SUMS）
- `kernel/patches/0004-aw87339-restore-chained-firmware-loading.patch`
- 先前相关：`research/NOTES-016.md`、`research/NOTES-013.md`、`kernel/patches/0002-sound-soc-codecs-add-aw87339-driver.patch`、`kernel/patches/0003-e010-aw87339-receiver-and-board-hook.patch`。

## 下一步
1) 审计 E-017 0004 的链式加载实现与上述未复刻差异，确认是否需要进一步对齐全局 BSS 写或日志语义（当前无运行时证据前不改其他行为）。
2) 若进入 P3，将用户 A/B/C 与恢复链确认放在首位；是否用 E-017 Image 重封 boot 需单独单变量实验与记录，不在本轮擅自替换 E-015 候选。
3) P4 音频仍需实机验证 probe/固件文件/GPIO/I2C/扬声器/听筒路径；E-016 的 FTS、AW87339、SPIDEV 等符号缺口继续按源码/反汇编逐项归类。
4) 保持待审计 Issue 轮询；在无用户授权前不写/不重启设备。