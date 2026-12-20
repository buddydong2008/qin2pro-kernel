# NOTES-022 — FTS 驱动代际判定：V2_2 构建与设备/stock 符号、反汇编对比

## 实验 ID / 日期 / 当前 commit
- 实验 ID：E-022（2026-12-20 UTC / 2026-12-21 CST）。
- 项目仓库基线 HEAD：`caff175db0488f1446e936933ca40305e3076f89`（E-021 后；本实验文档提交前）。
- 内核源码基线：Hadenix 4.4.147 @`02656cbf2b9dfde4bbfc8fe584a02e25943d2144`；VM 工作树 `clean-e022` 依次应用补丁 0001/0002/0003（`patches-e013`）与 0004（`patches-e017`）。

## 主假设及可证伪条件
- H-034：设备/stock 12117 触摸驱动的核心实现属于 `focaltech_touch_V2_2` legacy 命名/API 血统，而不是 E-008 所选 `focaltech_touch_v3`；用 V2_2 配置重建后，符号集应显著接近设备 82 个 `fts_*` 文本符号，且核心函数（至少 `fts_i2c_read_reg`）反汇编应与 stock 12117 高度一致。
- 可证伪条件：V2_2 构建缺失设备核心符号或核心函数反汇编与 stock 无显著对应；或设备/stock 实际含 V3 的 `fts_irq_handler`/`fts_bus_*` 而非 V2_2 的 `fts_ts_interrupt`/`fts_i2c_*`。

## 对照组及已知状态
- 设备运行内核 kallsyms（`qin2pro-local/logs/device/kallsyms`）与 stock 12117 `vmlinux.nm` 的 `fts_*` 文本符号集合均为 82 个，双向差集 0；这是已有 E-016 的符号 oracle 结论。
- E-008 构建的 FTS V3 候选（E-010 V3 vmlinux）为旧选择；E-016 已发现其完整 FTS 文本符号集与设备不一致（设备 82 / V3 155 / common 56 / missing 26 / extra 99）。

## 唯一因果变量 / 其余组件是否哈希相同
- 唯一变量：触摸配置从 `CONFIG_TOUCHSCREEN_FTS_V3=y`（E-017/E-010 配置）切换为 `CONFIG_TOUCHSCREEN_FTS_V2_2=y` 且 V3 关闭。其余补丁（0001–0004）、源码基线、工具链、固定 KBUILD 环境、配置其余键保持一致。
- E-022 resolved.config 与 E-017 resolved.config 的 diff 仅 3 行：`TOUCHSCREEN_FTS_V3 y→n`、`TOUCHSCREEN_FTS_V2_2 n→y`、olddefconfig 默认追加 `# CONFIG_TS_FTS_MTK_INTERFACE is not set`（见 `logs/E-022/resolved.config` 与 `logs/E-017/resolved.config`）。

## 原厂/实验镜像 SHA-256 与大小
- 设备/原厂参考未新取镜像；使用既有 `stock12117.kernel`（VM `/home/drq-b/projects/qin2pro/out/stock12117.kernel`）与 `stock12117.vmlinux.nm`。
- 构建输出：
  - `Image`：17,298,272 B，sha256 `ce2765919eeecbf25d25ce7107f9bd434764834a042da55b8a47f3b57514a91a`。
  - `Image.gz`：6,996,444 B，sha256 `59db833fb40bd48356ebcb9262e175c40383d8f1bdcbabd474303fc8631d6c4f`。
  - `vmlinux`：sha256 `6bf552db56a51b996bca792802be076f5dcafee3a748341d30dc22050d2270f5`。
  - `resolved.config`：109,171 B，sha256 `281b6eabcd9acd4137d1b42531204bb48f13f251354f1e0b8da89921958be73e`。
  - 模块：`leds-sprd-bltc-rgb.ko` sha256 `f65339fa9eefae770ce139ea849d34ddf321781b86a873941ce0035821936dbc`；`sprd_vibrator.ko` sha256 `cc713f4d978228cd51c08c05a87d8cc99fbb3baaec8ad49de7bbb8407e0ee066`；vermagic `4.4.147 SMP preempt mod_unload modversions aarch64`。

## 构建环境、命令、退出码
- 环境：VM los-b1（cloud-engine-4999，johnsmith 账号，经 `cloud-idle/project-build.sh --project qin2pro`）；LineageOS AOSP `aarch64-linux-android-4.9`（GCC 4.9.x 20150123 prerelease，commit `5e030eafe024784a73cdf47e6936ac0dbfc763dc`）；`ARCH=arm64`，`LOCALVERSION=`，`KBUILD_BUILD_TIMESTAMP='2026-12-20 00:00:00 UTC'`，`KBUILD_BUILD_USER=builder`，`KBUILD_BUILD_HOST=qin2pro-build`，`KBUILD_BUILD_VERSION=1`；`gzip -n -9`。
- 配置：`kernel/configs/qin2pro_fts_v22_defconfig`（sha256 `8bd9d5cfb5df1baa77a62790114ae71881f2a2ac97a3f259c799597b408ca951`；由 `qin2pro_aw87339_defconfig` 仅改两行）。
- 命令：`make O=/home/drq-b/projects/qin2pro/out/e022-v22 LOCALVERSION= qin2pro_fts_v22_defconfig`；`make O=... LOCALVERSION= olddefconfig`；`make O=... LOCALVERSION= -j$(nproc) Image modules`。
- 退出/告警：`BUILD_RC=0`，`WARNINGS=0`，`ERRORS=0`，`kernel-release=4.4.147`。完整日志 `logs/E-022/build.log`（3,002 行）。

## 操作与真实设备身份/分区（脱敏）
- 本实验为离线静态与云端构建，**未连接实机、未读写任何分区、未重启、未刷写、未进 fastboot、未加载模块**。

## 预期结果
- V2_2 构建出现设备核心符号 `fts_ts_interrupt`、`fts_i2c_read_reg`、`fts_gesture_init`、`fts_i2c_init` 等，且 `fts_i2c_read_reg` 反汇编高度接近 stock 12117；同时 `ats_probe` 不出现。

## 实际观察与完整日志链接
- 符号集合（`research/evidence/2026-12-21/e022_symbol_diff.txt`、`logs/E-022/fts-symbols.txt`）：设备 82、V2_2 构建文本 149；缺失 8：`fts_crc16_calc_host`、`fts_ft8006p_get_hlic_ver`、`fts_ft8006p_lic_upgrade`、`fts_ft8006p_param_upgrade`、`fts_ft8006p_upgrade`、`fts_ft8006p_upgrade_mode`、`fts_lic_upgrade`、`fts_resume_work`；候选多出 75（含 V2_2 测试/多芯片升级等）；stock 12117 与设备 82 个符号双向差集仍为 0。
- 反汇编对比（`research/evidence/2026-12-21/e022_disasm_cmp_v22.txt`）：`fts_i2c_read_reg` stock 54 条 vs V2_2 54 条，`mnemonic_equal=54`（全部助记符相同）；`fts_ts_interrupt` 393 vs 460，`mnemonic_equal=142`；`fts_gesture_init` 92 vs 58，`mnemonic_equal=23`；`fts_ts_probe` 708 vs 1235，`mnemonic_equal=65`；`fts_i2c_init` 2 vs 19，`mnemonic_equal=0`。
- V3 对照（`research/evidence/2026-12-21/e022_disasm_cmp_v3_ft8006p.txt`，文件内第二列标签 `v22_range` 为脚本命名残留，实际来自既有 V3 E-010 build）：stock `fts_ft8006p_get_hlic_ver` 44 条 vs V3 53 条，`mnemonic_equal=6`；`upgrade_mode` 679 vs 751，`mnemonic_equal=89`；`param_upgrade` 52 vs 58，`mnemonic_equal=8`；`upgrade` 52 vs 58，`mnemonic_equal=8`；`lic_upgrade` 145 vs 161，`mnemonic_equal=20`。说明 V3 同名函数不能直接视为 stock 同源代码。
- 源码交叉对照：V2_2 `focaltech_core.c:1225` 定义 `static irqreturn_t fts_ts_interrupt(int irq, void *data)`；`focaltech_i2c.c:182` 定义 `fts_i2c_read_reg`，`:219` 定义 `fts_i2c_init`；`focaltech_gesture.c:623` 定义 `fts_gesture_init`；`focaltech_flash.c:1324` 定义 `fts_lic_upgrade`。V3 `focaltech_upgrade_ft8006p.c:718` 定义 `fts_ft8006p_get_hlic_ver`，`focaltech_flash.c:216` 定义 `fts_crc16_calc_host`，`focaltech_core.c:1226` 定义 `fts_resume_work`。
- 配置与二进制矛盾（E-016/E-022 合并观察）：设备 `/proc/config.gz`（以及两版原厂 boot IKCONFIG，文本 sha `d5cd8a5c…`）写 `CONFIG_TOUCHSCREEN_ADAPTIVE=y`、无 `CONFIG_TOUCHSCREEN_FTS_V2_2`/`FTS_V3`；但设备/stock 二进制有 82 个 `fts_*` 文本符号、无 `ats_*`/`focaltech_*` 符号，且 V2_2 核心符号命名吻合。说明 OEM 构建中 `CONFIG_TOUCHSCREEN_ADAPTIVE` 的 Kconfig 映射与本树不同，或存在树外/改名实现；config 键不能直接映射 Hadenix 源码选项，驱动代际应以二进制符号/反汇编为准。

## 结论
- **PASS（构建/静态）**：H-034 的核心血统判定得到支持——设备/stock 触摸核心是 V2_2 legacy 命名/API 血统；V2_2 构建出现核心符号，且 `fts_i2c_read_reg` 与 stock 12117 逐助记符一致（54/54）。E-008 将 FTS V3 作为 Qin 触摸 bringup 驱动的选型应标为 **REFUTED / SUPERSEDED（历史）**，理由：V3 缺全部 V2_2 核心命名符号，`fts_i2c_read_reg` 在 V3 构建中不存在。
- **未完成项（不得宣称等价或可启动）**：V2_2 构建仍缺 8 个设备 `fts_*` 符号（1 个 `fts_lic_upgrade`、1 个 `fts_crc16_calc_host`、5 个 `fts_ft8006p_*`、1 个 `fts_resume_work`），且多出 75 个；除 `fts_i2c_read_reg` 外，其它对比函数的指令数/助记符不同，不能仅凭名字和符号断言运行时等价。触摸 probe/IRQ/坐标/固件升级/休眠唤醒均 NOT_TESTED。

## 替代解释 / 局限
- 设备与 stock 的 FTS 核心也可能来自比本树 V2_2 更新的 OEM 分支（同命名体系 + 补入 FT8006P 升级/LIC/crc/resume 代码）；E-023 需查证 8 个缺失符号的配置/源码来源并在 V2_2 上以最小补丁补齐，再与 stock 反汇编逐函数对照。
- 反汇编比较只比助记符与指令计数，未做操作数/控制流等价证明；源码行号来自 Hadenix 树，不代表 OEM 原厂源码。
- 配置矛盾的实际机制尚未查清；不能把 `/proc/config.gz` 的 `ADAPTIVE=y` 当作 V3 或 V2_2 的直接选择依据。

## 回退结果
- 本实验仅新增构建配置与证据文档，未改动补丁 0001–0004 或设备；无实机回退动作。历史 V3 配置/补丁仍可复现 E-008/E-010 构建。

## 下一步
1. E-023：定位 8 个缺失符号来源——`fts_lic_upgrade` 是否受 V2_2 `FTS_AUTO_LIC_UPGRADE_EN` 条件控制；`fts_crc16_calc_host`/`fts_ft8006p_*` 从 V3 或同源 OEM 分支移植到 V2_2 的接口适配；`fts_resume_work` 的来源与条件。
2. 生成 V2_2 补丁并做隔离构建，检查 82 符号覆盖（目标 0 missing）和与 stock 关键函数反汇编差异。
3. 在取得新的 P3 候选前，不将 E-022 Image 当成 P3/P4 可用镜像；触摸运行时验证仍需用户授权与恢复链确认。