# DEVICE.md — Qin 2 Pro 设备身份与已知事实

> 除「本机实测」外，均为第三方公开声明或历史痕迹，置信级别见 CLAIMS.md。

## 1. 公开/第三方声明（未实机复核）
| 项 | 值 | 来源 |
|---|---|---|
| 产品名 | DuoQin 多亲 Qin 2 Pro（Qin2 Pro） | AGENTS.md §7；百度百科 |
| SoC | Unisoc/Spreadtrum SC9863A（SharkL3），platform `sp9863a` | 第三方设备树 |
| 主板/board | `s9863a1h10`（Kscope 写作 `sp9863a_1h10`） | Kscope BoardConfig.mk:28；KevinXu07 BoardConfig.mk:10 |
| CPU ABI | arm64-v8a + armeabi-v7a（8×Cortex-A53，4×1.6G+4×1.2G 待核） | Kscope BoardConfig.mk:17；KevinXu07 BoardConfig.mk:18-29 |
| Android（出厂） | 9.0（twrpdtgen 分支名 `s9863a1h10_Natv-user-9-PPR1.180610.011-307-release-keys`） | 分支名（第三方）；AGENTS.md §7 |
| 内核（原厂） | Linux 4.4.147（uname 待实机确认） | AGENTS.md §7；KevinXu07 README 称原厂 4.4.147 recovery44 |
| GPU | PowerVR Rogue GE8322（DDK 1.10.5187610，第三方移植文档） | KevinXu07 kx_README_qin.md；另 BoardConfig:16 误写 mali-g8mp2 不采用 |
| 显示 | 576×1440 面板，RM67191 DSI（第三方 4.14 移植） | KevinXu07 README / display-validation.md |
| 触摸 | FocalTech fts：tap-to-wake 节点 `.../70800000.i2c/i2c-3/3-0038/fts_gesture_mode` | Kscope BoardConfig.mk:44 |
| RAM | 2 GB（第三方 BoardConfig 注释） | KevinXu07 BoardConfig.mk:136 |
| 分区（第三方声明） | boot 36700160 B；recovery 41943040 B；cache 419430400 B；system 3145728000 B；userdata 10737418240 B；root=/dev/mmcblk0p30 | KevinXu07 BoardConfig.mk:76-90；kx_README_qin.md |
| boot 封装（第三方声明） | header v1；base 0x0；kernel_offset 0x8000；ramdisk_offset 0x05400000；second_offset 0x00f00000；tags 0x100；pagesize 2048；cmdline `console=ttyS1,115200n8 buildvariant=... androidboot.selinux=enforcing` | KevinXu07 BoardConfig.mk:50-62 |
| 模块 | pvrsrvkm.ko、sprdwl_ng.ko、sprdbt_tty.ko、sprd_fm.ko（vendor blobs） | KevinXu07 vendor 树文件列表 |
| USB gadget | configfs，`musb-hdrc.0.auto` | KevinXu07 init rc |
| 刷机协议/工具 | Spreadtrum PAC + ResearchDownload（社区教程） | fatcattech.cn / listed.to 教程 snippet |

## 2. 本机实测（2026-12-19）
- `adb devices -l`：仅 `10.144.144.7:5555 device product:PLK110 model:PLK110 device:OP60FFL1`。**Qin 2 Pro 未连接**。
- 工作区无 Qin 镜像/PAC/备份文件（maxdepth 3 搜索 `*sc9863*`、`*s9863*`、`*.pac` 为空）。

## 3. 历史本机痕迹（2026-11-22/28，来源未确认，非本项目记录）
- `.dbg/qin2-et.toml`：EasyTier dev_name `qin2pro-1418`，虚拟 IP 10.144.144.9，adb 端口 5555。
- `.dbg/adb-qin2-net.out`：`ro.build.version.release=11`、sdk=30、model 显示 `Phh-Treble vanilla`、abi arm64-v8a。
- `.dbg/qin-id.txt`：shell uid=2000 非 root；`.dbg/qin-build-type.txt`：user；debuggable 0。
- `.dbg/qin-magisk.txt`：Magisk 22.0；`/sbin/su -> ./magisk`（`.dbg/qin-su-paths.txt`）。
- 推断（HYPOTHESIS）：该设备当时已解锁 BL 并刷入 GSI；当前状态 UNKNOWN。未将任何密钥/口令复制入本仓库。

## 4. UNKNOWN 清单（需实机/原厂材料）
- 精确 SKU、build 号、fingerprint、当前槽位/是否 A/B（不得由 GSI 标签推断）。
- 当前 bootloader 锁状态、vbmeta/AVB 状态、是否仍有 Magisk/GSI。
- 真实分区表（`ls -l /dev/block/by-name`、`/proc/partitions`、大小）。
- 当前内核 `uname -a`、`/proc/version`、`/proc/config.gz` 是否存在、`/proc/cmdline`、dmesg。
- 实际触摸/面板/传感器/射频等硬件型号与 DTS 内容。
- 原厂 boot/recovery/DTB/DTBO/vbmeta 镜像与原厂 dmesg 冷启动日志。
