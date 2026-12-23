# E-072 — 用 stock #2 提取 config 重建，检验 vendor WCN 模块 CRC 不匹配是否由 config 差异导致（FAIL / 负结果）

实验 ID / 日期 / 当前 commit: E-072（隔离构建 + 静态 CRC 对比） / 2026-12-24 / 项目 HEAD `2e11e62397b9497e388605ae42515f60eacf84ac`（E-071 已提交）

## 主假设及可证伪条件
- 假设（H-079）：E-070 中 vendor WCN 模块对 E-056 `Module.symvers` 的大量 modversions CRC 不匹配，是由 E-056 自研 config 与 stock #2 提取 config 的差异导致；改用 stock #2 config 重建即可使 CRC 对齐。
- 可证伪条件：stock config 重建后的 `Module.symvers` 与 E-056 的 `Module.symvers` 在共同符号上仍有 CRC 差异，或 vendor 模块的 mismatch 数未下降。

## 对照组及已知状态
- 对照：E-056 `Module.symvers`（8,272 entries，module_layout `0xe76c9f7d`，E-070 已核对：sprd_fm 24/55、sprdbt_tty 40/70、sprdwl_ng 82/164 mismatch）。
- E-056 TWRP recovery 在线（`qin2pro recovery`），未刷写/未重启/未加载模块。
- 设备 stock #2 Image 与 E-056 config 的 27 个 key 差异不涉及 WCN/module/modversions/lock（E-070）。

## 唯一因果变量 / 其余组件是否哈希相同
- 唯一变量：内核 `.config` 改为设备 stock #2 提取配置（`kernel/configs/qin2pro-device-4.4.147.config`，108,482 B，sha256 `d5cd8a5c0e3d24513a83f77650dd8690b38d6b047a0450482f700f8931bb0169`），为链接必须加 `CONFIG_SND_SOC_AW87339=y`（见下）。
- 源树仍为 `src-e056`（Hadenix 02656cbf + E-056 补丁）、同一 GCC 4.9 工具链；仅改 O=out-e072-stockcfg 配置。

## 原厂/实验镜像 SHA-256 与大小
- 无设备镜像；构建产物 E-072 Image 17,098,208 B sha256 `3606f68100ffadbfb687d02ddb608d1a576a067cc5e364df909ccde3c73c6c4f`（未刷写）；Module.symvers sha256 `7ab9b901daf489d8d62750201153fb08faf540dd28e362af8a19712851cef75f`。
- 设备分区未改：recovery `bd31e489…`、boot `e0a0a46c…`、vbmeta `b8e0bf43…`。

## 构建环境、命令、退出码
- 环境：VM los-b1（8 vCPU），工具链 `/home/drq-b/projects/qin2pro/toolchain/aarch64-linux-android-4.9/bin/aarch64-linux-android-gcc`（GCC 4.9.x 20150123 prerelease），`ARCH=arm64`，`CROSS_COMPILE=.../aarch64-linux-android-`，`KBUILD_BUILD_TIMESTAMP='2026-12-23 06:00:00 UTC' KBUILD_BUILD_USER=builder KBUILD_BUILD_HOST=qin2pro-build`，`LOCALVERSION=`。
- 第一次仅 stock config 构建到 vmlinux 链接失败：`undefined reference to aw87339_audio_off_receiver` / `aw87339_audio_drcv_receiver`（来自 `sound/soc/sprd/sprd-asoc-card-utils-hook.c:260,272`），因 stock config 未含新补丁的 `CONFIG_SND_SOC_AW87339`。追加 `CONFIG_SND_SOC_AW87339=y` 得 `stock_with_aw.config` sha256 `f99421d734e0eb260cedaf03b4a05d2d0517e972bc3d1864a899a970d743bdfb`，`olddefconfig` 后 `resolved.config` sha256 `ca850290c9869fc837002cace42c380a3783dec53146f3d26f8d59b820e99190`。
- 成功命令：`make O=out-e072-stockcfg LOCALVERSION= -j$(nproc) Image`（经 `cloud-idle/project-build.sh --project qin2pro`）；exit 0；build.log sha256 `a41fed19f9acb2b2186b40dc4679e84c65cc040d18a3ba334e8b2aeb9eca5728`。

## 操作与真实设备身份/分区（脱敏）
- 仅构建与本地静态分析；未操作设备（设备在线仅作事实记录），未刷写/未重启。

## 预期结果
- 若 config 差异是 CRC 不匹配根因，则 E-072 `Module.symvers` 与 vendor 模块 `__versions` 的 mismatch 数应明显下降，至少不高于 E-056 的 24/40/82。

## 实际观察与完整日志链接
- 对比脚本 `qin2pro-local/work/e072_crc_compare.py`（本地），输出 `qin2pro-local/E-072/crc_compare.txt`（2,424 B，sha256 `e4ff354c57d18bead2a90ae8dc28c9750fb8d0e9537e527c3a43b01507018588`）；脱敏摘要 `research/evidence/2026-12-24/e072_stockcfg_crc_compare.txt`（sha256 `becc7b89864c722306e0fb8fb31302d9096bdfbbeb79dbc69b00bf1a1e4d41c9`）。
- E-056 vs E-072 `Module.symvers`：E-056 8,272 entries、E-072 8,270 entries；only_e056 2、only_e072 0；common 8,270 中 **crc_diff 0**；`module_layout` 两侧均 `0xe76c9f7d`。
- 对 vendor 三个模块（私有 `qin2pro-local/E-070/vendor-modules/`）：sprd_fm 55 total / 0 missing / 24 mismatch（E-072 与 E-056 相同）；sprdbt_tty 70 / 0 / 40（相同）；sprdwl_ng 164 / 0 / 82（相同）。典型 mismatch：module_layout `0xbcfc8bf4` vs `0xe76c9f7d`，kmalloc_caches `0x362cdeed` vs `0x5dc8e256`，mutex_unlock `0xfed450d3` vs `0x3dd3036f`，register_netdevice `0x346959b9` vs `0xd0bc3f97`。
- 结论：改用 stock #2 config（外加链接必需的 AW87339=y）不改变 CRC 集合，config 差异不是 WCN modversions 不匹配的原因。

## 结论: FAIL（假设 H-079 被否证；负结果成立）
- H-079 REFUTED；C-141 OBSERVED（E-072）。

## 替代解释 / 局限
- 剩余解释指向源码树/核心结构布局/头文件与 stock #2 构建的差异（INFERRED，未逐项定位），或工具链细节差异；但 E-056 与 stock #2 的编译器字符串均为 GCC 4.9.x 20150123 prerelease 系，config 的核心 ABI 开关（MODVERSIONS/MODULE_UNLOAD/SMP/PREEMPT/SLUB/TRACEPOINTS/FTRACE/KALLSYMS/ARM64_VA_BITS=39 等）相同。
- 该实验只改 config，不能区分具体是哪个头文件/struct 造成 CRC 不同；未在实际设备上 insmod vendor 模块（遵守不 force-load/不关 modversions）。
- E-072 config 为 stock #2 提取配置，但由于 E-056 源码含 AW87339 补丁，必须加 AW87339=y 才能链接；该额外项与 WCN/CRC 无关。

## 回退结果
- 无设备/仓库修改，仅本地构建与证据。

## 下一步
- 不再走『stock config 对齐 CRC』路线。改走公开 sprdwl_ng 源码自建 out-of-tree 模块（E-073），并记录其功能边界；后续评估 Android 环境下 wpa_supplicant/HAL 与自建模块的配合。