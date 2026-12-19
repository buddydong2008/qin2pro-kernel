# NOTES-009 — AW87339 候选驱动入树构建（E-009）与扩展 hook 静态线索

- 实验 ID：E-009
- 日期：2026-12-19
- 当前 commit：`d1b6db6d9cebc4c0351a82369b03a108c1536be4`（E-008；E-009 改动在工作树，未提交为实验基线）
- 内核基线：Hadenix/android_kernel_zte_sc9863a 分支 4.4.147 @ `02656cbf2b9dfde4bbfc8fe584a02e25943d2144`
- 工作树：`C:/Users/drq-b/dsh/qin2pro-kernel-tree`（本地实验改动，未提交）

## 主假设及可证伪条件
- H-019：公开候选 AW87339 v1.3.2 驱动（`Hadenix/kernel_umidigi_f2_mt6771_4.14` branch 4.14 `sound/soc/codecs/aw87339_audio.c`，blob `b3712d887fde284ad0a03104f844998e9b1799d2`，commit `59170190293b7f56a81723edeb9357c232e809de`）与设备主驱动（`aw87339_pa`）同源，可在 4.4.147 树上编译并保留对应符号。
- 可证伪条件：编译失败；或关键符号缺失；或设备 sysfs 属性/驱动名与驱动不一致。
- 结论范围：仅构建/静态；运行时 probe、音频路径、receiver 变体与板级 hook 未验证（NOT_TESTED）。

## 对照组及已知状态
- 对照：E-008 `qin2pro_bringup_defconfig` 构建（Image 17,287,520 B sha `04d68891…`；resolved config entries=3313 enabled=1193；`ats_probe` 无，FTS V3 符号有）。
- 已知：E-008 前 Hadenix 树无 aw87339 驱动；设备 kallsyms 有主/副两套 aw87339 符号及 SPRD 扩展 hook 线索。
- 唯一因果变量（构建层面）：新增 `CONFIG_SND_SOC_AW87339=y` + 对应 driver/Kconfig/Makefile；resolved config 与 E-008 bringup 仅多该 enabled 键（value-mismatch=0）。
- 其余组件/镜像载荷哈希：E-009 与 E-008 的 Image/模块哈希不同（因新增驱动与构建时间/UTS 元数据），不声称逐字节相同；完整构建日志与配置 diff 已存档。

## 驱动与配置改动（工作树）
- `sound/soc/codecs/aw87339_audio.c`：23,823 B，sha256 `c802faea91635ea30be7500497dca6434fe67f107c3b2a0310a90d9d5a05517e`，v1.3.2 © 2019 AWINIC，GPLv2，compatible `awinic,aw87339_pa`，sysfs 属性 `reg/hwen/update/mode`；默认配置数组与 `aw87339_cfg_init`（line 549–572）5s 延迟 work 请求 `aw87339_{kspk,drcv,abrcv,rcvspk}.bin`。
- `sound/soc/codecs/aw87339_audio.h`：3,800 B，sha256 `ec938e60a9e801ac67e2f0dfbcabfa47b5bedfc98570e92388d0462e4cfcaf77`；line 80 `#define AWINIC_CFG_UPDATE_DELAY`。
- `sound/soc/codecs/Kconfig`：新增 `config SND_SOC_AW87339` tristate，depends on I2C。
- `sound/soc/codecs/Makefile`：新增 `snd-soc-aw87339-objs := aw87339_audio.o` 与 `obj-$(CONFIG_SND_SOC_AW87339) += snd-soc-aw87339.o`。
- `arch/arm64/configs/qin2pro_aw87339_defconfig`：由 `qin2pro_bringup_defconfig` 复制并追加 `CONFIG_SND_SOC_AW87339=y`（sha256 `8a8a4a621b246b4fdd70b1cb7600f6730e3438973290e93be3cb4460125a1ce5`）。

## 构建环境、命令、退出码
- 环境：Windows gcloud 账号 johnsmith02439xxxx@gmail.com；VM `los-b1`（IP 34.30.92.160）；经 `cloud-idle/project-build.sh --project qin2pro -- 'bash /tmp/qin_aw_build.sh'`；`/home/drq-b/projects/qin2pro/{src,out}`；8 vCPU；GCC 4.9.x 20150123 (prerelease)；GNU Make 4.3；`LOCALVERSION=`。
- 源同步：`/tmp/qin_aw_sync.tgz`（VM sha256 `7281a4ea3f9c0e6f27d97ac362e47f685a5826fb8e07fd0da29d45a97036df02`），scp `-o HostName=34.30.92.160 los-b1`；本地脚本 `C:/Users/drq-b/dsh/qin2pro-local/work/qin_aw_build.sh`。
- 关键命令：`make O=$PROJECT_OUT/build-aw87339 ARCH=arm64 CROSS_COMPILE=$PROJECT_ROOT/toolchain/aarch64-linux-android-4.9/bin/aarch64-linux-android- LOCALVERSION= qin2pro_aw87339_defconfig`；`olddefconfig`；`make ... LOCALVERSION= -j8 Image modules`；`make ... LOCALVERSION= -j8 Image.gz`。
- 首次构建失败（工具层）：本地 Kconfig/Makefile 为 CRLF，VM make 报 `sound/soc/codecs/Kconfig:...:warning: ignoring unsupported character ''`、`make[1]: *** No rule to make target 'include/config/auto.conf'`、`silentoldconfig Error 1`；将两文件规范为 LF 后重传重建，源码逻辑未变。
- 最终退出码：`DEF_RC=0 OLD_RC=0 MAKE_RC=0 GZ_RC=0 WARN_COUNT=0 ERROR_COUNT=0`。

## 原厂/实验镜像 SHA-256 与大小
| 产物 | 大小 (B) | sha256 |
|---|---:|---|
| Image | 17,288,160 | `5da4d8bcd42053009bbfb7587396ecb7129c766fa06719c21d21ead59b7957e1` |
| Image.gz | 6,995,915 | `81f726a1662adbab533a905294527d4b3287dbfb4579e90bddc62438974c1fbb` |
| leds-sprd-bltc-rgb.ko | 266,240 | `790cd00be45a62d49c9d6ffc1b373fd5a85eaef75c2c09e24d6568c7a5ebb58f` |
| sprd_vibrator.ko | 234,168 | `8771e2a9d151d75264bcfffb5630d202916a9450df1f2450ba3e8311ad8ce357` |
| 原厂对照：国内 PAC Image | 17,357,464 | `2f176076402168ddde41a9947aad40696ae4c68b6e40c1f3e233121878b41a2a` |
| 原厂对照：国际版 Image | 17,357,464 | `9b3e411b5f2ffeac44c3dc0b6d8f27593742c6df6bbf6834a2b9491bd4b0ddfb` |

- 产物私有位置：`C:/Users/drq-b/dsh/qin2pro-local/E-009/artifacts/`；VM `$PROJECT_OUT/E-009/` 与 `build-aw87339`；公库仅文本证据/日志，不含镜像/模块二进制。

## Image 静态核验与符号
- `scripts/kernel_image_check.py`：arm64 magic `ARMd` ok；text_offset 524288；header_image_size 19,329,024；flags 10；Linux version `4.4.147 (<user>@los-b1) (gcc version 4.9.x 20150123 (prerelease) (GCC) ) #1 SMP PREEMPT Sat Dec 19 08:22:47 UTC 2026`；IKCONFIG IKCFG_ST 9,766,656 / ED 9,791,345；ikcfg_text_bytes 109,130；ikcfg_text_sha256 `2758461e…`；ikcfg_gzip_sha256 `dc28a829…`。
- resolved config：entries=3314 enabled=1194；对比 E-008 bringup entries=3313 enabled=1193：only in E-009 enabled `CONFIG_SND_SOC_AW87339=y`；both value-mismatch=0。
- 符号（`logs/E-009/kernel-symbols.txt`，43 行）：主驱动完整出现：`aw87339_audio_kspk/drcv/abrcv/rcvspk/off`、`aw87339_hw_on/off/reset`、`aw87339_read_chipid`、`aw87339_i2c_probe`、`aw87339_pa_init`、cfg default/count、sysfs get/set；`fts_crc16_calc_host` 存在；`ats_probe` 不存在；无 `*_receiver` 函数（未实现副驱动）。

## 操作与真实设备身份/分区（脱敏）
- 本实验无设备写入、无刷机、无重启、无 probe/bind/unbind；仅只读查询设备 sysfs（Qin 2 Pro，经 Pi → 无线 adb → `su -c cat`）与读取本地原厂内核二进制。
- 设备只读观测（证据 `e009_device_aw87339_sysfs.txt`）：`/sys/kernel/extpa/select_mode`=0；`5-0059` 绑定 `aw87339_pa`，属性含 `driver hwen modalias mode name of_node power reg subsystem uevent update`，`hwen: 0`，`reg 0x00..0x0a` 全 `0xfb`；`5-0058` 绑定 `aw87339_pa_receiver`，属性/读数相同；mode 读取为 0–4 帮助文本；`/vendor/firmware` 无 aw87339 文件（NO_AW87339_FIRMWARE）；`dmesg | grep -i aw87339` 无行。
- 原厂内核 strings（证据 `e009_stock_aw87339_strings.txt`）：国内 build 251 sha `2f176076…` 与国际版 build 12117 sha `9b3e411b…` 均有 52 条相同 AW87339/extpa 字符串，含 Hadenix 源码没有的 board hook 日志：`[ASoC:BOARD] select_mode=%d headset_status=%d left_pa_status=%d`、`[ASoC:BOARD] aw87339_r spk off/on`、`aw87339_l spk off/on`、`aw87339 id=%d spk_on=%d`、`aw87339_l receiver on/off`，及 `aw87339_audio_off_receiver`/`aw87339_audio_drcv_receiver`/`aw87339_audio_kspk_receiver` 字符串。
- 公开检索（GitHub code search API + Sourcegraph，经代理 127.0.0.1:10808）：精确串 `aw87339_l receiver on`、`left_pa_status`、`aw87339_r spk off`、`aw87339_l receiver` 均 0 命中；检索式与候选 URL 记录见 NOTE 末尾/LANDMINES。

## 预期结果
- E-009 预期：在 E-008 bringup 配置基础上仅增加 AW87339 驱动即可无警告编译，`Image` 出现驱动符号且不出现 `ats_probe`；不改变 FTS V3 选择；不触碰设备。

## 实际观察与完整日志链接
- 结果满足预期：0 warning/0 error；配置仅新增 `CONFIG_SND_SOC_AW87339=y`；主驱动符号出现；无 `_receiver`。
- 完整日志/证据：`logs/E-009/`（11 个文件：build-aw87339.log、build-env.txt、build-imagegz.log、config-key.txt、defconfig.log、image-sha.txt、imagegz-sha.txt、kernel-symbols.txt、olddefconfig.log、qin2pro_aw87339_resolved.config、rc.txt）；`research/evidence/2026-12-19/e009_build_summary.txt`、`e009_image_check.txt`、`e009_config_diff.txt`、`e009_kernel_symbols.txt`、`e009_device_aw87339_sysfs.txt`、`e009_stock_aw87339_strings.txt`。

## 结论：PASS（构建/静态）；runtime NOT_TESTED
- 主驱动候选可编译且符号/设备 sysfs 名称匹配，支持 H-019；但设备第二驱动 `aw87339_pa_receiver` 与 SPRD board hook 尚缺：Hadenix 的 `sprd-asoc-card-utils-hook.c` 仅含 GPIO 脉冲 `hook_spk_aw87xx`，不等价于原厂直接控制左右 PA/receiver 的扩展 hook；仅补驱动 probe/sysfs 不足以保证音频功能。

## 替代解释 / 局限
- 候选来自 MTK 4.14，不是 SPRD 4.4 原厂源码；编译/符号匹配不证明运行时兼容（ABI、寄存器、firmware 加载、GPIO 时序未验证）。
- 设备 /vendor/firmware 无 aw87339 文件；候选驱动在 `AWINIC_CFG_UPDATE_DELAY` 下延迟请求 4 个 bin，缺固件时其默认 cfg 是否生效/是否重试失败需运行时验证（代码见 `aw87339_audio.c:477-572`）。
- 原厂 hook 字符串证明原厂板级扩展 hook 存在并涉及左右 PA/receiver，但其精确调用链、符号地址、选择条件需反汇编/进一步源码确认（H-021 OPEN）。

## 回退结果
- 未写设备；工作树改动可通过移除 `aw87339_audio.c/.h`、恢复 Kconfig/Makefile 两行并删除 `qin2pro_aw87339_defconfig` 回退；E-008 配置/镜像仍保留在 `qin2pro-local/E-008/` 与 VM。

## 下一步
1. 完成 E-009 文档/证据/补丁提交并推送；2. 处理 `aw87339_pa_receiver`（公开源继续检索或基于主驱动隔离重建，需先确认符号/调用约定）；3. 从 stock 内核反汇编/字符串定位 SPRD board hook（`board_ext_hook`、`hook_spk_aw87xx`、`select_mode`、`[ASoC:BOARD]` 日志）并寻找等价源码；4. P3 最小启动方案仍需用户明确授权与恢复链确认。

## 检索记录（归档；详细见 LANDMINES 44–48）
- 候选 URL：`https://github.com/Hadenix/kernel_umidigi_f2_mt6771_4.14`（branch 4.14，file sound/soc/codecs/aw87339_audio.c，blob b3712d887fde284ad0a03104f844998e9b1799d2；commit 59170190293b7f56a81723edeb9357c232e809de）。
- GitHub API 代码检索：`aw87339_audio_off_receiver`、`aw87339_audio_kspk_receiver`、`aw87339_audio_rcvspk_receiver`、`aw87339_pa_init sprd`、`aw87339_hw_reset sprd` 均 total=0；`aw87339_kspk_cfg_loaded` total=336（多个 4.14/4.19 MTK 仓库）。
- Sourcegraph：`context:global "aw87339_pa_receiver"`、`context:global "aw87339_l receiver on"`、`context:global "left_pa_status"` 无匹配；广域 `aw87339` 只命中 aw87xxx 系列/零散 DTS。
- 备选公开源：`realme-kernel-opensource/realme5-kernel-source`（MTK 4.14 `audio-kernel/asoc/codecs/aw87339/aw87339.c`，v1.2.2，compatible `awinic,aw87339_pa_spk/_rec`，函数名带 `_spk/_rec`，与设备 `_receiver` 不同）；`LineageOS/android_kernel_asus_sdm845`（4.9 makefile 树 `aw87339_audio_spk.c/_rcv.c`，compatible `awinic,aw87339_pa_spk/_rcv`，函数 `_spk/_rcv`）；`Hadenix/kernel_umidigi_f2_mt6771_4.14`（MTK 4.14，主候选）。
- 未采用：以上其他版本未直接替换，仅作为后续 receiver 适配/接口对比候选。
