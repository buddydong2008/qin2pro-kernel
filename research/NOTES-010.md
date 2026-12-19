# NOTES-010 — AW87339 主/副驱动与 SPRD board hook 按 stock 反汇编还原并构建（E-010）

- 实验 ID：E-010
- 日期：2026-12-19
- 当前 commit：`fd4b1bd10c353faf56b91e20c29b8e04b89fb29b`（E-009；E-010 改动在内核工作树，未提交为该仓库提交）
- 内核基线：Hadenix/android_kernel_zte_sc9863a 分支 4.4.147 @ `02656cbf2b9dfde4bbfc8fe584a02e25943d2144`
- 工作树：`C:/Users/drq-b/dsh/qin2pro-kernel-tree`（本地未提交改动）；补丁 `kernel/patches/0003-e010-aw87339-receiver-and-board-hook.patch`（增量，依赖 0001+0002）

> **历史更正（E-013，2026-12-19）**：本文件最初记录的旧补丁 0003（sha `f21202a3…`，310,906 B，11,081 行）和 hook/headset 的 CRLF 文件哈希（`442ed377…`/`7444a437…`）系从混合 CRLF 工作树生成，在 clean baseline 依次应用 0001+0002 后无法应用。已由 LF-only 0003（sha `94c7e137…`，57,878 B，2,111 行）取代并记入 `research/NOTES-013.md`；本文件下方已把归档补丁/当前规范化源码哈希更新为 LF 版本，E-010 当时的构建产物与日志仍是历史实际结果，不追认为 clean replay。

## 主假设及可证伪条件
- H-020：设备 `aw87339_pa_receiver` 与 SPRD board hook 可由 stock 内核反汇编还原，并在 Hadenix 4.4.147 树中补齐。
- H-021：仅补主驱动不足以恢复扬声器/听筒路径，需要主/副驱动与 board hook 一起还原。
- 可证伪条件：反汇编证明 stock 无独立 receiver/hook；或重建后的源码无法编译；或符号/驱动/DT 绑定与 stock 证据不符。
- 结论范围：仅静态反汇编 + 构建 + 符号；运行时 probe、I2C 时序、GPIO、固件加载、音频通路均 NOT_TESTED。

## 对照组及已知状态
- 对照：E-009 主驱动候选（MTK 4.14 v1.3.2）构建，Image 17,288,160 B sha `5da4d8bc…`；resolved config 3314 项/1194 enabled；主驱动有、receiver/board hook 无（C-041）。
- 原厂对照：国内 PAC build 251 kernel sha `2f176076…`、国际版 build 12117 kernel sha `9b3e411b…`；两者 strings 均有 52 条 AW87339/extpa 相关串与 board hook 日志（E-009/C-043）。
- stock 251 符号化：vmlinux-to-elf 从 raw kernel 恢复 37,679 symbols（无数据符号，CONFIG_KALLSYMS_ALL 未开），`stock_251.dis` 全量反汇编；本实验的 hook/驱动行为来自该 251 反汇编；12117 仅做过 strings 对照，未单独反汇编。
- 唯一因果变量：按 stock 251 行为重写 AW87339 主驱动、新增 receiver 实例、按 stock 反汇编重写 board hook、导出 headset 状态 getter；配置键不新增（仍为 E-009 的 `CONFIG_SND_SOC_AW87339=y`）。

## stock 反汇编关键事实（记录更正了 E-009 之前仅 strings 的推断）
- 主驱动 ready flag：raw `0x11439f4`（main `aw87339_i2c_probe` 末尾 `strb w1,[x19,#44]`，x19=raw `0x11439c8`）；receiver ready flag：raw `0x1143a18`（receiver `aw87339_i2c_probe` 末尾 `strb w1,[x19,#32]`，x19=raw `0x11439f8`）。**先前笔记把 receiver flag 也记为 `0x11439f4` 是错误的**；两者是独立 static flag。
- headset_status：`sprd_hdst` 全局指针 raw `0x1263060`，`+856` 为 `struct sprd_headset.hdst_status`（stock `headset_state_show` 读同一字段）；`sprd_hdst` 在 Hadenix 树中为 static，故增加 `sprd_headset_get_status()` 导出函数。
- stock hook 全局状态：raw `0x1262da8` 中 +0 `select_mode`、+4 `left_pa_status`、+8 `spk_on`、+12 `spk_l_status`；hook 私有 struct raw `0x90cf5a8`（gpio[3]/priv_data[3]）。
- hook 调用映射：`hook_spk_aw87xx(id=0)` 调主驱动 `aw87339_audio_kspk/off`（日志 `aw87339_l`，尽管是 main 实例 `5-0059`）；`id=1` 调 receiver `aw87339_audio_kspk_receiver/off_receiver`（日志 `aw87339_r`，实例 `5-0058`）；`hook_rcv_switch_ctrl(id=2)` 调 `aw87339_audio_drcv_receiver`；ready 为 0 时走 GPIO 55 脉冲/拉低 fallback。
- `select_mode_store`：`kstrtoull`；日志 `[ASoC:BOARD] select_mode=%d headset_status=%d left_pa_status=%d`；仅当 `select_mode==0 && main ready && hdst_status==0 && left_pa_status!=0` 时打印 `trun on speaker` 并调 `aw87339_audio_kspk()`。
- stock 驱动默认表（rodata）：kspk `39 0e a3 06 05 10 09 52 06 08 96`；drcv `39 0a ab 06 05 00 0f 52 09 08 97`；abrcv `39 0a af 06 05 00 0f 52 09 08 97`；rcvspk `39 0e b3 06 05 00 07 52 06 08 96`；候选 v1.3.2 的额外 0x62–0x64 写入与 stock 不符，已去除。
- stock probe 不调用 MTK 候选的 `aw87339_cfg_init`（无 5s delayed work、无启动固件请求）；仅 `set_update` 时直接 `request_firmware_nowait`；probe 清 4 个 cfg flag 后 hw_off，置 init_flag 与 ready flag。

## 本实验代码改动（内核工作树；补丁 0003）
- `sound/soc/codecs/aw87339_audio.c`（581 行，sha256 `58befcec3a471d66ca74e3edcd8b42864b20e45403f6d89aff6c1b6e6c0121bd`）：按 stock 重写主驱动逻辑；static 指针/4 个 cfg container；导出 `aw87339_pa_ready` 与 5 个 `aw87339_audio_*`；driver `aw87339_pa` / compatible `awinic,aw87339_pa`；sysfs reg/hwen/update/mode；init_flag 检查、hw_on/off、固定 kspk 序列、drcv/abrcv/rcvspk default table 与 updated container 逻辑。
- `sound/soc/codecs/aw87339_audio.h`（100 行，sha256 `ccdb2a88e8a4be64aa6c35a06808939294f495798bcafc5e6f83e7167d3d2c5d`）：默认表改 static const 11 字节按 reg 索引；struct 布局保持 `i2c_client/reset_gpio/init_flag/hwen_flag/4 cfg flags/...`；新增 receiver extern。
- `sound/soc/codecs/aw87339_audio_receiver.c`（547 行，sha256 `86c26dbc105531f7ecee47a0e6bcc686321d4db88069a9ee8153f2b74f157c28`）：独立第二实例；driver `aw87339_pa_receiver` / compatible `awinic,aw87339_pa_receiver`；导出 `aw87339_pa_receiver_ready` + `aw87339_audio_{kspk,drcv,abrcv,rcvspk,off}_receiver`；辅助函数 static，module_init 名同为 `aw87339_pa_init`（两个 initcall）。
- `sound/soc/codecs/Makefile`：`snd-soc-aw87339-objs := aw87339_audio.o`；`snd-soc-aw87339-receiver-objs := aw87339_audio_receiver.o`；`obj-$(CONFIG_SND_SOC_AW87339) += snd-soc-aw87339.o snd-soc-aw87339-receiver.o`。`Kconfig` 仅更新 `SND_SOC_AW87339` 描述（main+receiver）。
- `sound/soc/sprd/sprd-asoc-card-utils-hook.c`（433 行，sha256 `9eb7237043db5150f72821507837accff0c684b9ac431535d3e5de78a8af9ce0`，LF 规范化后；旧 CRLF sha `442ed377…`）：照 stock 反汇编重写 `select_mode_store`、`hook_spk_aw87xx`、`hook_rcv_switch_ctrl`、`hook_gpio_pulse_control(mode)`；新增 `left_pa_status/spk_on/spk_l_status` 与 extern 声明；parser/表/结构保持。
- `sound/soc/sprd/codec/sprd/sc2721/sprd-headset-sc2721.c`（2647 行，sha256 `15f6053c490dd5139cde37043e29467f3ed37a1f6480fa15006fe7b9d7ec8233`，LF 规范化后；旧 CRLF sha `7444a437…`）：新增 `int sprd_headset_get_status(void)`（判空返回 0 或 `hdst_status`）并 `EXPORT_SYMBOL_GPL`。
- `kernel/patches/0003-e010-aw87339-receiver-and-board-hook.patch`（E-013 LF-only 更正版）：2,111 行 / 57,878 B / sha256 `94c7e13761a374291ac50dd78352b17ab7230afab7d64f3f9dbbcba9b486ccdc`；相对 E-009 状态增量 diff，含上述 7 个文件；应用顺序：基线 Hadenix → 0001（E-008）→ 0002（E-009）→ 0003（E-010），E-013 已验证三步在 clean worktree 全部 CLEAN APPLY 且结果树与规范化 E-010 状态一致。旧版 11,081 行 / 310,906 B / sha `f21202a3…` 已取代（原因见顶部历史更正）。

## 构建环境、命令、退出码
- 环境：Windows gcloud 账号 johnsmith02439xxxx@gmail.com；项目 cloud-engine-4999；VM `los-b1`（IP 34.30.92.160）；经 `cloud-idle/project-build.sh --project qin2pro -- 'bash /tmp/qin_e010_post2.sh'`；`/home/drq-b/projects/qin2pro/{src,out}`；GCC 4.9.x 20150123 (prerelease)；GNU Make 4.3；8 vCPU。
- 构建目录 `$PROJECT_OUT/build-e010`；最终重建命令：`make O=$PROJECT_OUT/build-e010 ARCH=arm64 CROSS_COMPILE=$PROJECT_ROOT/toolchain/aarch64-linux-android-4.9/bin/aarch64-linux-android- LOCALVERSION= -j$(nproc) Image modules`；`gzip -9 -c Image > Image.gz`。
- 注意：首次 post 构建未在 make 命令行清空 LOCALVERSION，得到 `4.4.147+`/Image sha `38f51d49…`；已弃用并显式 `LOCALVERSION=` 重建为 `4.4.147`。最终 `BUILD_RC=0`、`WARNINGS=0`、`ERRORS=0`、kernel-release=`4.4.147`。
- 一次 `run_code` 默认 120 s 超时在 `make Image` 完成后杀掉本地包装脚本；远端 make 已继续完成；以最终 post2 脚本重跑并核对 `BUILD_RC=0` 与产物哈希为准（不把超时调用当作失败构建）。

## 原厂/实验镜像 SHA-256 与大小
| 产物 | 大小 (B) | sha256 |
|---|---:|---|
| Image（E-010，4.4.147） | 17,304,800 | `a9e0c502ec498bd22e6a38dd216e1fc95cf93b3bd7a67416ac1debbf333e9c1d` |
| Image.gz（E-010） | 6,997,906 | `52bd46269ef9a60484dfa15c5cf6efcb2b819ba2dd39da19a797a4ecdbb64800` |
| leds-sprd-bltc-rgb.ko | — | `8d60495abc1c1a5e7a117cab74da29f689bba13ca6afbaf5b90c5b6a76f07d75` |
| sprd_vibrator.ko | — | `f0bf5abec1ecdf64529aec9eadd77d8d0dd8fc06cf6b47bb64a272d61f5855c5` |
| 对照 E-009 Image | 17,288,160 | `5da4d8bcd42053009bbfb7587396ecb7129c766fa06719c21d21ead59b7957e1` |
| 对照 stock 251 Image | 17,357,464 | `2f176076402168ddde41a9947aad40696ae4c68b6e40c1f3e233121878b41a2a` |
| 对照 stock 12117 Image | 17,357,464 | `9b3e411b5f2ffeac44c3dc0b6d8f27593742c6df6bbf6834a2b9491bd4b0ddfb` |
- 模块 vermagic：`4.4.147 SMP preempt mod_unload modversions aarch64`（两模块）。
- 私有产物：`C:/Users/drq-b/dsh/qin2pro-local/E-010/artifacts/{Image,Image.gz,leds-sprd-bltc-rgb.ko,sprd_vibrator.ko}` 与 `E-010/E-010/`（从 VM `/tmp/qin_e010_out.tgz` sha `64e6c902…` 解包）；公库仅文本证据/日志，不含二进制。

## 配置、Image 静态核验与符号
- resolved config：`logs/E-010/qin2pro_e010_resolved.config`（3314 项/1194 enabled）与 E-009 resolved 完全一致（value-mismatch=0、only-in-A=0、only-in-B=0）；`e010_config_diff.txt`。
- `scripts/kernel_image_check.py`：ARM64 magic `ARMd` ok；text_offset 524288；header_image_size 19,345,408；flags 10；linux_version `Linux version 4.4.147 (drq-b@los-b1) (gcc version 4.9.x 20150123 (prerelease) (GCC) ) #2 SMP PREEMPT Sat Dec 19 10:08:22 UTC 2026`（公开证据说明中已注明需脱敏用户名/主机）；IKCONFIG 文本 109,130 B sha `2758461e…` 与 `.config` 一致，gzip sha `dc28a829…`。证据：`research/evidence/2026-12-19/e010_image_check.txt`。
- 符号（`logs/E-010/key-symbols.txt`，137 行，grep 过滤 aw87339|sprd_headset_get_status|hook_spk_aw87xx|hook_rcv_switch_ctrl|select_mode_store|ats_probe|fts_crc16）：主驱动 5 个 audio 函数与 receiver 5 个 `_receiver` 全部出现；`aw87339_pa_ready`/`aw87339_pa_receiver_ready`/`sprd_headset_get_status`/`hook_spk_aw87xx`/`hook_rcv_switch_ctrl`/`select_mode_store` 存在；`aw87339_pa_init` 两个地址、`__initcall_aw87339_pa_init6` 两个；`fts_crc16_calc_host` 存在；未出现 `ats_probe`。

## 操作与真实设备身份/分区（脱敏）
- 本实验无设备写入、无刷机、无重启、无 sysfs 修改；本实验仅本地反汇编/源码编辑与云端构建。设备只读证据来自 E-009（5-0059 `aw87339_pa`、5-0058 `aw87339_pa_receiver`、`/sys/kernel/extpa/select_mode`=0、`/vendor/firmware` 无 aw87339 文件）。

## 预期结果
- 以 stock 反汇编重建 main+receiver+hook 后，使用原 E-009 配置可无 warning 编译出 4.4.147 Image+2 模块；vmlinux 同时含主驱动与 receiver 符号、两个 initcall、hook 符号与 headset getter，且无 `ats_probe`；未改配置键。

## 实际观察与完整日志链接
- 结果满足预期：`BUILD_RC=0`、`WARNINGS=0`、`ERRORS=0`、release `4.4.147`；配置与 E-009 完全一致；符号检查通过（见上）。
- 完整日志/证据：`logs/E-010/` 11 个文件（build-env.txt、build-image.log、build-image-final.log、build-localversion.log、build-modules.log、defconfig.log、olddefconfig.log、kernel-release.txt、key-symbols.txt、modules-list.txt、qin2pro_e010_resolved.config）与 SHA256SUMS；`research/evidence/2026-12-19/e010_build_summary.txt`、`e010_config_diff.txt`、`e010_image_check.txt`、`e010_kernel_symbols.txt`、`e010_stock_hook_disasm.txt`。

## 结论：PASS（静态反汇编 + 构建/符号）；runtime NOT_TESTED
- stock 251 反汇编证实原厂存在独立 receiver 驱动实例与直接调用 AW87339 的 SPRD board hook（H-020 在静态重建层面确认）；H-021 的静态依据成立（hook 直接调用 main/receiver audio 函数并依赖 ready flag），但音频运行时仍 NOT_TESTED。

## 替代解释 / 局限
- stock 反汇编来自 251（国内 PAC）kernel；12117 仅验证 strings 相同，未单独反汇编确认两者函数体逐字节等价。
- 候选主驱动来自 MTK 4.14 v1.3.2，本实验按 stock 行为重写；寄存器表/序列逐字节来自 stock rodata，但 I2C 读写实现与延时仍基于候选的 Linux I2C API，运行时须验证。
- 设备 `/vendor/firmware` 无 aw87339 文件；stock probe 不清 load_cont/不启动 delayed work，只有 `update` 时直接 request_firmware_nowait；缺固件/失败回调路径仍 NOT_TESTED。
- hook 的 GPIO 55 硬编码与 `gpiod_set_raw_value` fallback 按 stock 反汇编重建；设备 GPIO 实际极性与时序未运行时验证。
- `sprd_headset_get_status()` 对 `sprd_hdst` 做判空保护；stock 直接解引用全局 `sprd_hdst`，空指针时机行为差异 NOT_TESTED。

## 回退结果
- 未写设备；内核树改动可用 `git apply -R kernel/patches/0003-...patch` 回退到 E-009 状态，再由 0002/0001 回退；未做 force 操作。

## 下一步
1. 完成 E-010 文档/证据/补丁提交并核对远端；2. 对 12117 与 251 的 hook/main/receiver 反汇编做函数级对照（确认跨两版一致）；3. 准备 P3 最小启动方案/恢复链与用户授权材料（当前无写授权）；4. 待 P3 启动与 P4 实机测试后验证触摸/音频/电源等子系统。

## 检索/取证记录（归档）
- 本地 stock 251 kernel：`C:/Users/drq-b/dsh/qin2pro-local/work/boot_pac/kernel` sha `2f176076…`；符号化 `stock_251_vmlinux.elf`；Pi 上 `/home/pi/qin-re/stock_251.dis`（157 MB，4,080,505 行）与 `/home/pi/qin-re/stock_251_vmlinux.nm`（37,678 行）。
- 本实验取证的反汇编切片：`C:/Users/drq-b/dsh/qin2pro-local/work/stock_hook_functions.dis`（复制为 `research/evidence/2026-12-19/e010_stock_hook_disasm.txt`）；`aw87339_hook_region.dis`（未入库，工作目录保留）。