# MANIFEST.md — 材料清单（来源 / 版本 / 哈希 / 位置）

## 1. 项目规范
| 材料 | 来源 | 大小 | SHA-256 | 位置 |
|---|---|---|---|---|
| AGENTS.md v1.0（218 行） | 用户附件（2026-12-19） | 17427 B | `f5568fa2c9a406f66f4b407435996813f6888279e45ac8528d0c9b9fb0a2e5f2` | `AGENTS.md` |

## 2. 公开源证据（2026-12-19 抓取，research/evidence/2026-12-19/）
| 文件 | 原始 URL | SHA-256 |
|---|---|---|
| hx_Makefile | https://raw.githubusercontent.com/Hadenix/android_kernel_zte_sc9863a/4.4.147/Makefile | `665e25d62a02d4d29514d13f2cc0bb31f7bbe4e0872f35be4c163978820fda31` |
| kx_Makefile | https://raw.githubusercontent.com/KevinXu07/android_kernel_qin_qin2pro/qin2pro-bringup/Makefile | `f47cacd7bb93e727acec52d0360dea3057877b3297ecf81169986851d80fb836` |
| kx_README_qin.md | https://raw.githubusercontent.com/KevinXu07/android_kernel_qin_qin2pro/qin2pro-bringup/README.qin2pro.md | `8fd2d06761fafa33a6a658a2605e14f803b1889bc9eb7346f84f678390397a87` |
| kxd_BoardConfig.mk | https://raw.githubusercontent.com/KevinXu07/android_device_qin_qin2pro/lineage-19.1/BoardConfig.mk | `d391ecaaa4733b6ee5eff0fe10ef8b70d717efaa23f2ef7c4293fae04219d831` |
| kxd_init_rc | https://raw.githubusercontent.com/KevinXu07/android_device_qin_qin2pro/lineage-19.1/rootdir/init.s9863a1h10.rc | （见 SHA256SUMS） |
| kxd_display.md | https://raw.githubusercontent.com/KevinXu07/android_device_qin_qin2pro/lineage-19.1/docs/display-validation.md | `69ac5ca338cf85fac2c6d99964b205965270c4549a955a9ec5ebab95ca1cc19d` |
| kxd_conn.md | https://raw.githubusercontent.com/KevinXu07/android_device_qin_qin2pro/lineage-19.1/docs/CONNECTIVITY_AUDIT_20261009.md | `3ee7a6a378bb42b37dc220f3fba0ef7a4da95accdd5b25035e77a907b15beb85` |
| ks_BoardConfig.mk | https://raw.githubusercontent.com/Kscope-Devices/android_device_duoqin_qin2pro/sunflowerleaf/BoardConfig.mk | `dedaac3e1fd148df9a746049987af08f59eb6ecb4d1c2300d30cdca4ebe4be32` |
| nos_BoardConfig.mk | https://raw.githubusercontent.com/nos1609/qin2pro_devicetree_recovery/android-11/BoardConfig.mk | `07596b75d74a429b5e8ed6a4fb5eca484095e08c07b6361465a3c2d47715178e` |
| nos_README.md | https://raw.githubusercontent.com/nos1609/qin2pro_devicetree_recovery/android-11/README.md | `9670467cb8420b385c6cf139a9dafc82a673518d14a1a96646aa41398cc723f8` |
| hx_defconfig_A1_EU | git show HEAD:arch/arm64/configs/sprd_BY_A1_EU_Alpha_sharkl3_defconfig（Hadenix @02656cbf） | 见 SHA256SUMS |
| hx_defconfig_sharkl3 | git show HEAD:arch/arm64/configs/sprd_sharkl3_defconfig | 见 SHA256SUMS |
| kx_defconfig | https://raw.githubusercontent.com/KevinXu07/android_kernel_qin_qin2pro/qin2pro-bringup/arch/arm64/configs/lineage_qin2pro_defconfig | 见 SHA256SUMS |
| kx_merged-sp9863a-1h10.dts | https://raw.githubusercontent.com/KevinXu07/android_kernel_qin_qin2pro/qin2pro-bringup/qin2pro-dtb/merged-sp9863a-1h10.dts | 见 SHA256SUMS |

完整哈希见 `research/evidence/2026-12-19/SHA256SUMS`。

## 2b. 本地源码克隆（2026-12-19 已完成）
| 树 | 位置 | commit | 文件数 | 体积 |
|---|---|---|---|---|
| 候选 A（Hadenix 4.4.147） | `C:/Users/drq-b/dsh/qin2pro-kernel-tree`（独立工作树，不入库） | `02656cbf2b9dfde4bbfc8fe584a02e25943d2144`（--depth 1） | `git ls-tree -r` 56050 | 工作树 942 MB / .git 159 MB |

## 3. 源码仓库（未克隆）
| 仓库 | URL | HEAD / 树 | 备注 |
|---|---|---|---|
| A | https://github.com/Hadenix/android_kernel_zte_sc9863a | branch 4.4.147 @ `02656cbf2b9dfde4bbfc8fe584a02e25943d2144`；tree API truncated=false，59,936 entries | 计划克隆到 `../qin2pro-kernel-tree`（未执行） |
| B | https://github.com/KevinXu07/android_kernel_qin_qin2pro | branch qin2pro-bringup @ `55ba83c0ea43925b2b2421f24c59b80565cdfb90`；tree 69,659 entries | 参考，不克隆为基线 |
| B-device | https://github.com/KevinXu07/android_device_qin_qin2pro | branch lineage-19.1，tree sha `7e873e51b656a827d0b3447add76f9ffbe7749b1` | 证据快照 |
| B-vendor | https://github.com/KevinXu07/android_vendor_qin_qin2pro | branch lineage-19.1，1,067 entries（含 .ko/.so 专有二进制） | 仅列清单，不复制二进制 |
| Kscope | https://github.com/Kscope-Devices/android_device_duoqin_qin2pro | branch sunflowerleaf，136 entries | 证据快照 |
| nos1609 | https://github.com/nos1609/qin2pro_devicetree_recovery | branch android-11，tree sha `7e873e51…`（误）实际 `nos` tree 读取 | 否证为 Qin 树 |

## 4. 待收集（缺失，按优先级）
| 项 | 状态 | 说明 |
|---|---|---|
| 原厂 boot.img / recovery.img（同 build） | MISSING | 提取 config/DTS/符号/version |
| 原厂完整 PAC（含 bootloader、dtbo、vbmeta、vendor、modem 等） | MISSING | 社区镜像线索 C-008，待下载校验 |
| 实机只读采集包（uname/getprop/分区表/dmesg/DT） | MISSING | 运行 `scripts/capture-device.sh` |
| 原厂冷启动串口/pstore 日志 | MISSING | — |
| 救砖/恢复路径证据（ResearchDownload 版本、PAC 匹配） | UNKNOWN | 必须确认后才允许任何写实机 |
| 源码树 A 本地克隆 | NOT_DONE | 下一步 |
