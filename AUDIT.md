# AUDIT.md — 独立审计入口（Qin 2 Pro 内核重建）

- 更新：2026-12-19（首次启动）
- 仓库：https://github.com/buddydong2008/qin2pro-kernel
- 当前 HEAD：见 `git log -1`（E-002 后为 `2107157` 及 AUDIT 更新提交；初始 `4111690`）。
- E-002（P1 离线比对）：候选 A 已浅克隆（56050 files）；与 KevinXu07 4.14.199 的 defconfig 差异为 kx 多 333 项/少 144 项；结论 INCONCLUSIVE（缺原厂 config/DTS/符号）。详见 [research/NOTES-002.md](research/NOTES-002.md)。
- 当前阶段：P0/P1 并行进行中；**尚无构建产物、无实机刷写、无设备实验**。

## 1. 请审计方重点核对
1. 基线选择：Hadenix/android_kernel_zte_sc9863a@4.4.147（ZTE Blade V10 Vita/A1 Alpha）作为 4.4.147 工作基线是否合理？是否存在更接近 Qin 2 Pro 原厂的公开 4.4.147 源码（DuoQin/Unisoc/ODM）？
2. KevinXu07/android_kernel_qin_qin2pro（4.14.199，Moto kernel-sprd 移植，Qin 专属 DTS/defconfig/镜像参数）能否作为设备事实来源？哪些仅可作参考、哪些需实机复核？
3. 公开固件渠道（fatcattech.cn / listed.to 教程中的 Qin2Pro_s9863a1h10_v1.1.0.zip 等）是否与 Qin 2 Pro 匹配？版本/哈希如何核对？
4. 分区与封装假设（boot 0x2300000 / recovery 0x2800000 / header v1 / base 0x0 / kernel_offset 0x8000 / ramdisk_offset 0x05400000 / pagesize 2048）均为第三方树声明，尚未实机确认；是否存在已知反例？

## 2. 未决主张
见 [research/CLAIMS.md](research/CLAIMS.md)：C-001 … C-010。当前 CONFIRMED 仅限「公开仓库内容」本身；所有关于 Qin 实机/原厂内核匹配的主张均为 OBSERVED 第三方声明 / INFERRED / HYPOTHESIS / UNKNOWN。

## 3. 已否证
- C-006：`nos1609/qin2pro_devicetree_recovery` 实为 Realme RMX3231/RMX3235（C11 2021 / Narzo 50i）树，非 Qin 专属设备树（名字误导）。
- KevinXu07 设备树 `TARGET_BOARD_PLATFORM_GPU := mali-g8mp2` 与 Unisoc PowerVR GE8322 不符（不采用，待实机确认 GPU）。

## 4. 最小材料包（当前）
- 本仓库：README / research/*.md / research/evidence/2026-12-19/（含 SHA256SUMS）。
- 源码候选：见 research/BASELINE.md（URL + commit）。
- 无镜像、无完整构建日志、无 dmesg（尚未产生）。

## 5. 需要用户做什么
- 连接设备并授权 adb；提供原厂固件/boot/recovery/DTB。
- 审计方如为 GPT：待仓库建立后在本仓库 Issue 提交意见（尚未建立 Issue 流程）。
