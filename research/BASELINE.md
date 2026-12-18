# BASELINE.md — 源码基线候选与评分

评估日期：2026-12-19。评分维度：同产品 > 同 SoC + 同内核版本 + 同 BSP 代际 > 同 SoC 异版本 > 通用上游；另看：完整树大小、defconfig/DTS 覆盖、可构建说明、许可证。

## 候选表
| 编号 | 仓库 | 分支 @ commit | Makefile 版本 | SoC/设备 | 树规模 | 结论 |
|---|---|---|---|---|---|---|
| A | Hadenix/android_kernel_zte_sc9863a | `4.4.147` @ `02656cbf2b9dfde4bbfc8fe584a02e25943d2144` | 4.4.147 | ZTE Blade V10 Vita / A1 Alpha（SharkL3/SC9863A） | 59,936 files / 1,028,238 KB | **工作基线候选**（唯一同 SoC 同 4.4.147 公开树） |
| B | KevinXu07/android_kernel_qin_qin2pro | `qin2pro-bringup` @ `55ba83c0ea43925b2b2421f24c59b80565cdfb90` | 4.14.199 | **Qin 2 Pro（s9863a1h10）**，Moto kernel-sprd R-11-release-RONS 移植 | 69,659 files / 187,857 KB | 设备专属事实来源与参考实现；**不作 4.4.147 构建基线**（版本不同） |
| C | MotorolaMobilityLLC/kernel-sprd | 分支 R-11-release-RONS 等 | （待核，4.14 代） | 多款 Moto 设备（Unisoc） | 3,517,992 KB | 候选 B 的上游参考 |
| D | gxrxv1/kernel_samsung_a03-oss | `android-4.14-stable` | 4.14.x（AKC rebase） | Galaxy A03（SC9863A） | 待核 | 异版本辅助参考 |
| E | carvs124524/m10-kernel-4.14 | 待核 | 4.14.336 | Multilaser M10 NB805（SC9863A / s9863a1h10） | 184,954 KB | 异版本辅助参考（同板号 s9863a1h10） |
| F | android.googlesource.com/kernel/common android-mainline `arch/arm64/boot/dts/sprd/sc9863a.dtsi` | — | 主线 | SoC 描述 | — | 上游 DTS 参考，不代表整机支持 |
| G | nos1609/qin2pro_devicetree_recovery | `android-11` | prebuilt | 实为 Realme RMX3231/RMX3235 | 11,242 KB | 否证：非 Qin 树 |

## 选择理由（D-001）
- A 是公开可得的唯一 4.4.147 + SharkL3（SC9863A）完整厂商树，与 AGENTS.md §7 指定的原厂内核版本一致；含多种 ZTE sharkl3 defconfig 与 `arch/arm64/boot/dts/sprd/sc9863a.dtsi`。
- B 版本为 4.14.199，是另一条 BSP 代际的移植工程，直接合入会破坏「先重建接近原厂的 4.4.147」目标；但其 `qin2pro-dtb/merged-sp9863a-1h10.dts`、`lineage_qin2pro_defconfig`、分区/封装参数、已知硬件事实可作为对照输入。
- 风险：A 为 ZTE 设备配置，与 Qin 原厂在 defconfig、DTS、面板/触摸/电源/摄像头驱动上必有差异；P1 门槛需以原厂 boot/recovery 的 config/DTS/符号/字符串逐项比对后才算过。

## 待做比对（P1 门槛）
1. 克隆 A（shallow，固定 commit）→ 提取 `sprd_sharkl3_defconfig` / `sprd_BY_A1_EU_Alpha_sharkl3_defconfig` 与 B 的 `lineage_qin2pro_defconfig` 的 diff 摘要。
2. 从原厂 boot/recovery 提取：内核 version 字符串、IKCONFIG（若有）、DTB/DTBO、`__ksymtab`/符号、驱动字符串（`fts_`、`rm67191`、`fan54015`、`sprdwl_ng` 等）。
3. 比对 A 的 DTS 与 B 的 `merged-sp9863a-1h10.dts`（仅作对照，不直接采用）。
4. 记录每个差异的采用/不采用理由，写入 NOTES-002+。
