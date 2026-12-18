# HYPOTHESES.md — 待验证假设（优先级 / 反证条件）

| ID | 假设 | 优先级 | 验证方法 | 反证条件 | 状态 |
|---|---|---|---|---|---|
| H-001 | 原厂 Qin 2 Pro 内核（4.4.147）与候选 A（ZTE SharkL3 4.4.147）共享 Unisoc 4.4.147 BSP 主体，差异集中在板级 DTS/defconfig/驱动补丁 | 高 | 原厂 boot/recovery 提取 version/config/symbol/字符串 vs A 的 System.map/配置 | A 的关键符号/驱动接口与原厂二进制不兼容或版本子级不同 | OPEN（E-002：A 已克隆；与 4.14 kx defconfig 差异 333/144 项，尚不能判定与原厂匹配） |
| H-008 | KevinXu07 4.14.199 的 defconfig/DTS 中的硬件名（focaltech,FT5436、sprd,generic-mipi-panel、SC2703 等）可指示 Qin 2 Pro 的真实器件，但不可直接作配置输入 | 中 | 原厂 DTB/dmesg/i2c 枚举对照 | 原厂 DT compatible 与 kx DTS 不符 | OPEN |
| H-002 | 原厂固件 PAC（社区镜像 v1.1.x）与实机 build fingerprint/分区表匹配 | 高 | 下载 → 解包 → 核对 fingerprint、分区大小、版本 | fingerprint 不一致 / 解包失败 / 来源不可信 | OPEN |
| H-003 | 历史 `.dbg/qin*` 设备（qin2pro-1418，Android 11 GSI + Magisk 22）即本项目 Qin 2 Pro，当前可能已解锁 BL | 中 | 实机 getprop ro.product.*、ro.boot.*、ls /dev/block/by-name | 实机型号非 s9863a1h10 或状态与历史不符 | OPEN |
| H-004 | 原厂 boot 分区 0x2300000 B、recovery 0x2800000 B，boot header v1，pagesize 2048，base 0，ramdisk_offset 0x05400000 | 中 | 实机分区表 + 原厂镜像解包 | 分区大小/header 字段不符 | OPEN |
| H-005 | 触摸为 FocalTech fts（i2c-3 @0x38，节点 .../3-0038/fts_*） | 中 | 实机 /sys/bus/i2c/devices、/proc/bus/input/devices、dmesg | 实机为其他触控 IC/总线/地址 | OPEN |
| H-006 | 原厂内核 config 可通过 `/proc/config.gz` 或 boot 内 IKCONFIG 恢复 | 中 | 实机检查 /proc/config.gz；boot 解包 strings 查找 IKCFG_ST | 两者皆无 ⇒ 需从原厂符号/默认 defconfig 反推 | OPEN |
| H-007 | 候选 A 树可离线构建出 aarch64 Image（工具链 GCC 4.9/Clang 9.0.3） | 中 | P2 隔离构建 | 构建失败根因无法解释 | OPEN |

## 已否证 / 降级
- 「nos1609/qin2pro_devicetree_recovery 是 Qin 设备树」→ 否证（C-006）。
- 「KevinXu07 BoardConfig 的 mali-g8mp2 GPU」→ 不采用（与 PowerVR GE8322 冲突，C-005 注）。
