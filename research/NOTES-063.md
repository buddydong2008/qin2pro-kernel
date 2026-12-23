# E-062 — 安全单寄存器音频 APB 读取模块准备（NOT_RUN；设备仍 ADB 失联）

实验 ID / 日期 / 当前 commit: E-062 / 2026-12-23 / 项目 HEAD `8f8fd97`（E-061 后）。状态：NOT_RUN（仅完成离线备料与模块构建，未上机）。

## 主假设及可证伪条件
- 沿用 H-072：E-057/E-059/E-060 的 48k PCM 慢速来自运行时音频时钟门控/寄存器状态。E-061 的宽范围 dump 已挂死设备，本实验改为每次 insmod 只读一个白名单寄存器（一次 regmap_read，无循环）。
- 可证伪：AON_APB_EB0 的 bit19 VBC_EB、bit18 AUD_EB、bit17 AUDIF_EB 在播放时若任一位为 0 → 门控未开可解释；若全 1 → 门控不是直接原因，转查其它。

## 对照组及已知状态
- 设备停在 E-056 TWRP 前的最后一次可确认状态：recovery `bd31e489b3341414989464c9985c6280ba0c36f8cb4e62ee32456cb642b5f65f`、boot `e0a0a46cca7b5aab38b065f78e408ff9fd52cc643e49b2a3ff908e7dc7ee284a`、vbmeta `b8e0bf43a1dc5f10947d152088cd98b6c84e2427442c4256abb826d4d1e429a2`（未改）。E-061 后 qin2pro 从 adb devices 消失；本轮开轮复查 adb devices -l 空、fastboot devices 空。

## 唯一因果变量 / 其余组件是否哈希相同
- 未上机，无因果变量变化。仅新构建 out-of-tree 单寄存器模块（未加载）。

## 原厂/实验镜像 SHA-256 与大小
- 无新镜像。E-062 模块：`qin2pro_audioreg_single.ko` 167,136 B sha256 `929316f7c5f36667340ef687b2311ec8b7aca4d500d09c3b5317993f1dd12b59`；源码 `qin2pro_audioreg_single.c` 2,058 B sha256 `b373c6efe0469d19eabd888b2360ae854d562372bc437ae28f2b13a8fce06c87`；Makefile 35 B sha256 `0fe630e18ccf2aef43e28f3aecc08edc2fecd2c13276de028af1d6a4007f5d68`；build.log 633 B sha256 `eaa5e36adf0887f44b5bccbf603a6de9ff511c9dc2c7c8da529c2715219fba06`。

## 构建环境、命令、退出码
- VM: cloud-idle/project-build.sh --project qin2pro; D=/home/drq-b/projects/qin2pro/out-e056/module-audioreg-single。`make -C /home/drq-b/projects/qin2pro/src-e056 ARCH=arm64 CROSS_COMPILE=/home/drq-b/projects/qin2pro/toolchain/aarch64-linux-android-4.9/bin/aarch64-linux-android- O=/home/drq-b/projects/qin2pro/out-e056/build-gcc49 M=$D LOCALVERSION= -j8 modules` → rc0，CC/MODPOST 1 modules/LD。
- 首次尝试漏写 ARCH/CROSS_COMPILE，误用主机 x86 头 rc2（`CONFIG_X86_INTERNODE_CACHE_SHIFT undeclared` 等），随后补全命令 rc0；不把首次错误当实验结果。
- 源码（本地）：qin2pro-local/E-062/module/qin2pro_audioreg_single.c；repo 存档 research/evidence/2026-12-23/e062_qin2pro_audioreg_single.c.txt。
- 白名单（仅这些可传 which）：0=AON_APB_EB0 0x0000（bit19 VBC_EB / bit18 AUD_EB / bit17 AUDIF_EB）；1=AON_APB_RST0 0x0008（bit20 VBC_SOFT_RST / bit19 AUD_SOFT_RST / bit18 AUDIF_SOFT_RST）；2=AON_APB_VBC_CTRL 0x0020（bit20 AUDIF_CKG_AUTO_EN 等）；3=PMU_XTLBUF1_REL_CFG 0x0090（bit1 WTLCP_SEL / bit0 AP_SEL）；4=PMU_SLEEP_XTLON_CTRL 0x0168；5=PMU_LIGHT_SLEEP_ENABLE 0x0230。源码 switch 白名单，其余 which 返回 -EINVAL；不循环、不读范围。

## 操作与真实设备身份/分区（脱敏）
- 未执行实机操作：本轮 adb devices -l 空、fastboot devices 空，无 qin2pro serial，未 push/未 insmod。

## 预期结果
- 设备恢复后：在 E-056 TWRP 用相同 mixer / tinyplay 条件，先顺序 `insmod qin2pro_audioreg_single.ko which=0` 读 AON_APB_EB0，`rmmod`；再按需读 1..5（每个 insmod 只读一个寄存器、看 dmesg 的 `qin2pro_audioreg_single: which=.. off=.. ret=.. val=..` 行）。若 bit17-19 全 1 → 门控不是直接原因。

## 实际观察与完整日志链接
- 无实机观察（NOT_RUN）。构建 log: qin2pro-local/E-062/logs/build.log；源码与哈希：research/evidence/2026-12-23/e062_safe_read_plan.txt。

## 结论: NOT_RUN
- 设备仍 ADB 失联（E-061 后续，待用户硬重启）。模块已构建待用，未加载；不能当作已读寄存器。

## 替代解释 / 局限
- 本模块只限 AON/PMU 的 6 个已知合法偏移（来自驱动自身读写的定义），但仍要等设备恢复并确认前不得 insmod。前一版 E-061 全范围扫描已证明危险，不再复现。

## 回退结果
- 未改任何设备状态；无回退动作。

## 下一步
- 等用户长按电源键约 10s 强制重启 → 确认 adb（预计 Android GSI serial Qin2ProSM2001021418）→ `adb reboot recovery` → 确认 E-056 hashes → 再按白名单执行 E-062。