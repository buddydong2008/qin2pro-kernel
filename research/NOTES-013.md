# NOTES-013 — E-013：补丁系列 LF 化、clean worktree 重放与确定性构建验证

- 实验 ID：E-013
- 日期：2026-12-19
- 当前 commit：基线实验时仓库 HEAD `7eb761c0ec312d4ef9d74a9fa33ef790cf08ee9b`（本记录与补丁 0003 修正将随后续提交入库）；内核基线 Hadenix 4.4.147 `02656cbf2b9dfde4bbfc8fe584a02e25943d2144`。
- 主假设（H-024）：把 `kernel/patches/0001..0003` 依次应用到干净基线可全部干净应用、复现规范化 E-010 树，并在固定构建环境下产出 0 warning 的同一配置/符号集；同 O 路径清洁重建应逐字节一致，跨 O 路径若固定构建环境则应一致（此子预期被跨路径结果部分否证，见下）。
- 可证伪条件：任一补丁无法 `git apply`；clean 结果树与规范化 E-010 树不一致；构建非零退出或有 warning；resolved config 相对 E-010 有 enable 增量/缺失或关键符号缺失/出现 `ats_probe`；同路径两次构建哈希不同；或跨 O 路径差异不能定位。

## 对照组及已知状态
- 基线树：Hadenix `02656cbf`（干净、LF）。
- E-010 已知状态：历史构建 Image 17,304,800 B sha256 `a9e0c502…`，resolved config `2758461e…`，0 warning；但当时工作树 hook/headset 为 CRLF，旧补丁 0003 sha `f21202a3…`（11,081 行 / 310,906 B）不能从 clean baseline 应用，因此 E-010 只能视为历史结果，不可追认为 clean replay。
- 旧补丁失败位置：`sound/soc/codecs/Kconfig`、`sound/soc/codecs/Makefile`、`aw87339_audio.c`、`aw87339_audio.h`（`patch failed at line 1`），根因是补丁由混合行尾工作树生成。

## 唯一因果变量 / 哈希相同范围
- 补丁 0003 由混合 CRLF diff 重新生成为 LF-only 补丁（`git diff` 通过临时 index，源=baseline+0001+0002 的 LF 状态，目标=规范化 LF 的 E-010 树），并归档回 `kernel/patches/0003-e010-aw87339-receiver-and-board-hook.patch`。
- 0001/0002 未改；其余构建环境、配置、工具链与 E-010 相同（新增固定 `KBUILD_BUILD_*` 与 `gzip -n -9` 以验证可复现性）。
- 行尾保护：仓库新增 `.gitattributes`，设置 `kernel/patches/*.patch -text`（防止 Windows `core.autocrlf=true` 检出时把补丁转成 CRLF）、`scripts/*.sh/*.py` 与 `device/dts/*.dts/*.dtsi` 为 `text eol=lf`；提交 blob 与工作树补丁均 0 CRLF，`git check-attr` 显示 `text: unset`。
- 规范化 LF 源码哈希：hook.c `9eb7237043db5150f72821507837accff0c684b9ac431535d3e5de78a8af9ce0`；headset.c `15f6053c490dd5139cde37043e29467f3ed37a1f6480fa15006fe7b9d7ec8233`；aw87339_audio.c `58befcec…`、aw87339_audio.h `ccdb2a88…`、aw87339_audio_receiver.c `86c26dbc…` 不变。
- 补丁归档（`kernel/patches/`）：0001 5,222 行/142,632 B/sha `1a0191a34658a29b577c9050926a31a1ec1f20ecc8349bc2c4f23487d1cc9d2c`；0002 5,321 行/143,175 B/sha `cbc50e772fa9ff9635139f518db0df722ec600927d617b5f10801154b75eae4e`；0003 2,111 行/57,878 B/sha `94c7e13761a374291ac50dd78352b17ab7230afab7d64f3f9dbbcba9b486ccdc`（全 LF）。

## 构建环境、命令、退出码
- 云端：VM los-b1（项目 qin2pro，`cloud-idle/project-build.sh --project qin2pro`），工具链 `/home/drq-b/projects/qin2pro/toolchain/aarch64-linux-android-4.9`（LineageOS AOSP GCC 4.9.x 20150123 prerelease；固定 commit `5e030eafe024784a73cdf47e6936ac0dbfc763dc`），ARCH=arm64，LOCALVERSION=，KBUILD_BUILD_TIMESTAMP=`2026-12-19 00:00:00 UTC`，KBUILD_BUILD_USER=`builder`，KBUILD_BUILD_HOST=`qin2pro-build`，KBUILD_BUILD_VERSION=`1`；GNU Make 4.3，8 vCPU。
- clean worktree：`/home/drq-b/projects/qin2pro/clean-e013` 从 baseline `02656cbf` 创建，依次 `git apply` 0001、0002、0003（全部 CLEAN APPLY）。
- 构建命令（每个 O 目录）：`make O=<dir> LOCALVERSION= qin2pro_aw87339_defconfig` → `olddefconfig` → `make O=<dir> LOCALVERSION= -j8 Image modules` → `gzip -n -9 -c Image > Image.gz`。
- 跨 O 目录（e013-clean-1 / e013-clean-2）：`BUILD1_RC=0 WARNINGS1=0 ERRORS1=0`；`BUILD2_RC=0 WARNINGS2=0 ERRORS2=0`；kernel release `4.4.147`。
- 同 O 路径（`/home/drq-b/projects/qin2pro/out/e013-same`，连续两次清空重建）：`ROUND1_RC=0`、`ROUND2_RC=0`。
- resolved config（两次跨 O 与两次同路径）：3314 键 / 1194 enabled，sha `2758461ee250ad975e7adee847f8981fe2b7488dbd221e61fe01e415c9de8d5e`，与 E-010 resolved config 完全一致（`config-vs-e010.diff` 为空）。

## 产物 SHA-256 与大小
| 产物 | 路径/次数 | 大小 (B) | SHA-256 |
|---|---|---:|---|
| Image | 跨 O build1 | 17,304,800 | `630de16e74f5e6403db0919bc7292451c1774f53be1fafb42f822123fd76e63c` |
| Image | 跨 O build2 | 17,304,800 | `dbe206d62a7020304864b3197b8bcf475627b1b607cdc4dec69188206710611a` |
| Image.gz (gzip -n -9) | 跨 O build1 | 6,998,085 | `f36e9d12ceb482ec36ca4bfe4193be0fbe7b2a46c105f2a051b1df001e2f2c49` |
| Image.gz (gzip -n -9) | 跨 O build2 | 6,998,087 | `40933cdb1af2fbfc4404372773406de4a284e587901afe5c322fd6cef0e3afd8` |
| vmlinux | 跨 O build1 | 19,181,520 | `44a2568adb8d462cc142633872e2db5183d986e31b053639a0ad15a9158142cf` |
| vmlinux | 跨 O build2 | 19,181,520 | `3920976e355ddbbe51cef576b80fdcc9262a529abd7107536aa5429223c668dd` |
| leds-sprd-bltc-rgb.ko | 跨 O build1 | — | `09d390c1aad5c9fe4bfca641c7fad699dcd7d24a6b115afc172177382546503e` |
| sprd_vibrator.ko | 跨 O build1 | — | `ad0cc28f522b36c1cde49fb218dfc8475ff3781857d239c6f5b8d0266e5d49e0` |
| Image | 同路径两次（相同） | 17,304,800 | `d32d0096707fe97f7740c87c4081b04fcb5b0997175b8ea9fd487f14bfd86036` |
| vmlinux | 同路径两次（相同） | — | `5c22b4d60270e044242950a4f3ad87a575f35bbc1f0367ba6f073fd867cd1bff` |
| leds-sprd-bltc-rgb.ko | 同路径两次（相同） | — | `cc432312d60ef793b9ca4d2c8049eb828d7bb58bb428f24ec554e690eeffbbea` |
| sprd_vibrator.ko | 同路径两次（相同） | — | `37af2fcb671730d5693a3165bb003be618bd95838573114aba8d0bd4e7a1cbd4` |
| Image.gz (gzip -n -9) | 同路径两次（相同） | 6,998,086 | `e189e293f0b614dc17cb4090ce37b522fa7825185363af1f178cd4c426879274` |

- 同路径结果说明：脚本打印 `SAME_PATH_ALL_SHA_DIFF` 属输出文件名误报（sha-1.txt 与 sha-2.txt 的 `Image-1.gz`/`Image-2.gz` 标签不同，全部 64 位摘要相同）；见 `research/evidence/2026-12-19/e013_same_path_repro.txt`。原 `logs/E-013/same-path-sha-1.txt`/`-2.txt` 保留原样，不篡改。
- 跨 O 目录差异：Image 仅 20 字节不同，位于 GNU build-id note（Image 0-based offset 12810896 附近，note 头 `040000001400000003000000474e5500`）；`readelf -n` build-id 分别为 `f17b750c4b98029f3e8f89c23ac2448fcf825f70` 与 `6a0f62b479c33e991ee786b051893fccb1c86596`；`.text`/`.rodata`/`.data` 分节 sha 两版相同，`.notes` 不同（见 `e013_cross_dir_diff.txt`）。根因表述为“跨 O 目录导致 linker GNU build-id 不同（具体输入未完全隔离）”，不推断未证实的绝对路径细节。
- 符号检查：`logs/E-013/key-symbols.txt` 137 行 sha `5a349374370eeb073a4a3bd5511c288bb296138779114e68f01b38c70a84303c`；10 个 `aw87339_audio_*` T 符号（main 5 + receiver 5），`aw87339_pa_ready`/`aw87339_pa_receiver_ready`、`sprd_headset_get_status`、`hook_spk_aw87xx`、`hook_rcv_switch_ctrl`、`select_mode_store`、两个 `__initcall_aw87339_pa_init6`、`fts_crc16_calc_host` 存在；`ats_probe` 计数 0。
- 模块：vermagic `4.4.147 SMP preempt mod_unload modversions aarch64`（`logs/E-013/modules-info.txt`）；模块列表 `leds-sprd-bltc-rgb.ko`、`sprd_vibrator.ko`。

## 操作与真实设备身份/分区
- 无实机操作；未写分区、未刷写、未重启、未解锁、未修改设备；设备身份/分区不适用（保留既有只读证据，私有标识不入库）。

## 预期结果与实际观察
- 预期：clean apply 三步成功并复现规范化 E-010 树；构建 exit 0、0 warning/error；resolved config 与 E-010 一致；关键符号保持；同路径两次逐字节一致；跨 O 路径在固定环境变量下是否一致作为待验证子项。
- 实际：全部 clean apply 成功；两次跨 O 与两次同路径构建均 RC=0、0 warning/0 error；resolved config 一致（3314/1194，sha `2758461e…`）且与 E-010 diff 为空；符号检查符合预期；同路径两次全产物逐字节一致；跨 O 路径构建在 Image/Image.gz/vmlinux/模块哈希上不同，但 Image 差异仅 20 字节 GNU build-id，`.text/.rodata/.data` 分节哈希相同。
- 跨 O diff 证据：`research/evidence/2026-12-19/e013_cross_dir_diff.txt`；构建摘要 `e013_build_summary.txt`；clean apply 证据 `e013_patch_series_clean_apply.txt`；日志 `logs/E-013/`（27 文件 + SHA256SUMS/README）。

## 结论：PASS（干净重放 + 构建 + 同路径确定性）；跨 O 路径逐字节一致性 PARTIAL/FAIL（仅 build-id 20 B）
- clean worktree 中 `0001+0002+0003(LF)` 可复现 E-010 规范化源码状态，配置与关键符号保持不变，构建 0 warning；确认 E-010 旧补丁的 CRLF 问题是补丁生成/行尾问题，不代表源码语义改变。
- 相同 O 路径连续清洁构建逐字节可复现（Image/vmlinux/2 模块/gzip Image）；跨不同 O 路径时 GNU build-id 不同导致 Image 20 B 差异（运行内容分节相同但严格说镜像字节不一致）。因此本阶段可复现构建口径为：固定 O 路径 + 固定环境变量可逐字节复现；跨 O 路径产物须记录 build-id/分节差异，不能声称逐字节一致。

## 替代解释 / 局限
- 跨 O 差异只在不同输出目录时出现；同路径两次一致，支持“O 路径参与 build-id/debug 信息”的解释，但具体哪个工具/输入路径未进一步隔离（未用 `--build-id=none` 或固定路径前缀实验），保留为待后续验证。
- 仅构建/静态与符号检查；未加载模块、未启动、未运行、未测试音频/触摸/休眠等运行时行为（runtime NOT_TESTED）。
- E-013 的 Image 哈希与 E-010 历史 Image 哈希不同是构建环境/固定变量与 clean 树导致；两实验产物不能混用，E-013 基于 LF-only 补丁可重放。
- 远端 `logs/E-013` 完整大文件（Image/vmlinux.nm）未入公库，只保留文本日志/配置/哈希；私有 VM 路径：`/home/drq-b/projects/qin2pro/out/E-013`、`E-013-same`、`clean-e013`。

## 回退结果
- 未对设备做任何写入/重启，无需设备回退。
- 仓库补丁 0003 以 LF-only 版本替换旧 CRLF 版本；旧文件仍在 git 历史 `7eb761c` 中可查；回退到旧补丁不建议（clean apply 失败）。
- 本地内核树中 hook.c/headset.c 已规范为 LF，若需重新生成 diff 可基于 baseline+0001+0002 重新 apply 归档补丁；旧日志/E-010 保留为历史证据。

## 下一步
1. 完成文档/证据哈希落库、提交并推送到公库（NOTES-013、CLAIMS C-050、HYPOTHESES H-024、MANIFEST §4i、LANDMINES、README、AUDIT、TEST-MATRIX、SHA256SUMS）。
2. 审计方重点核对：patch 0003 LF-only clean replay、clean tree 与规范化 E-010 树一致性、同路径复现 vs 跨 O build-id 20 B 差异的边界；确认是否接受“固定 O 路径可复现、跨路径仅 build-id 差异”的 P2 结论。
3. P2 余项：boot.img/签名/AVB 边界与 P3 候选（E-012）等待用户 `handoff/P3-REQUEST.md` 的 A/B/C 选择；在恢复链确认与用户明确授权前不写实机、不重启、不刷写。
4. 未来若要跨 O 路径严格逐字节复现：以单变量实验检查 linker build-id 机制（如禁用 build-id 或固定路径前缀），并保留对照日志后再下结论。
