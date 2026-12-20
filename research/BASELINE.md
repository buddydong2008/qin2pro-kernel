# BASELINE.md — 源码基线候选与评分

评估日期：2026-12-19（E-012 更新）。评分维度：同产品 > 同 SoC + 同内核版本 + 同 BSP 代际 > 同 SoC 异版本 > 通用上游。

## 候选表
| 编号 | 仓库 | 分支 @ commit | Makefile 版本 | SoC/设备 | 树规模 | 结论 |
|---|---|---|---|---|---|---|
| A | Hadenix/android_kernel_zte_sc9863a | `4.4.147` @ `02656cbf2b9dfde4bbfc8fe584a02e25943d2144` | 4.4.147 | ZTE Blade V10 Vita / A1 Alpha（SharkL3/SC9863A） | 59,936 files / 1,028,238 KB | **工作基线（已固定 commit；需 Qin 适配）** |
| B | KevinXu07/android_kernel_qin_qin2pro | `qin2pro-bringup` @ `55ba83c0ea43925b2b2421f24c59b80565cdfb90` | 4.14.199 | Qin 2 Pro（s9863a1h10），Moto kernel-sprd R-11-release-RONS 移植 | 69,659 files | 设备事实参考；**不作 4.4.147 构建基线** |
| C | MotorolaMobilityLLC/kernel-sprd | R-11-release-RONS 等 | 4.14 代 | 多款 Moto（Unisoc） | 3.5 GB | 候选 B 上游参考 |
| D | gxrxv1/kernel_samsung_a03-oss | android-4.14-stable | 4.14.x | Galaxy A03（SC9863A） | 待核 | 异版本辅助参考 |
| E | carvs124524/m10-kernel-4.14 | 待核 | 4.14.336 | Multilaser M10 NB805（SC9863A / s9863a1h10） | 184,954 KB | 异版本辅助参考 |
| F | android.googlesource.com/kernel/common android-mainline | sc9863a.dtsi | 主线 | SoC 描述 | — | 上游 DTS 参考 |
| G | nos1609/qin2pro_devicetree_recovery | android-11 | prebuilt | 实为 Realme RMX3231/RMX3235 | 11,242 KB | 否证（C-006） |

## 基线决定（D-001）与 E-003 证据支持
- 候选 A 固定为工作基线：Hadenix 4.4.147 @02656cbf，克隆至 `C:/Users/drq-b/dsh/qin2pro-kernel-tree`（56050 files，工作树 942 MB，.git 159 MB，--depth 1）。
- **E-007 首次云端构建（2026-12-19）**：在云 VM los-b1（Ubuntu 22.04 x86_64，经 `cloud-idle/project-build.sh --project qin2pro`，gcloud 账号 johnsmith02439xxxx@gmail.com）用 LineageOS AOSP GCC 4.9.x 20150123 预编译工具链（commit `5e030eafe024784a73cdf47e6936ac0dbfc763dc`；包装脚本仅 shebang 改 python3）构建：以 `kernel/configs/qin2pro_stock_defconfig`（= 设备/两版原厂 boot IKCONFIG，sha `d5cd8a5c…`）为输入；`olddefconfig` 后唯一 enabled 增量为 `CONFIG_SECURITY_SELINUX_POLICYPROC=y`；`make O=... LOCALVERSION= -j$(nproc) Image` 与 `modules` 退出码 0、0 warning；Image 17,080,928 B sha `0f83a898…`（release `4.4.147`，内嵌 config 与 `.config` 一致），模块 `leds-sprd-bltc-rgb.ko` sha `7ee91716…`、`sprd_vibrator.ko` sha `df1900ff…`，vermagic `4.4.147 SMP preempt mod_unload modversions aarch64`。Ubuntu GCC 11.4.0 首次失败（-Werror=array-bounds/stringop-overflow），归因为新编译器告警。E-007 仅证明可编译+静态自洽，未启动、未刷写、未编译 DTB/boot.img（NOTES-007）。
- **config**：设备 /proc/config.gz（3296 键，enabled 1192）与 A1_EU defconfig enabled 集差 3/26（对称差 29），与 sharkl3 差 11/42；公共 enabled 项值零不一致 ⇒ 同代 BSP 的强证据，但触摸配置符号体系不同（必须适配）。
- **E-008**：Qin 板级 DTS/DTBO 语义重建（native 653 nodes / overlay 32 nodes 与设备 DTB/DTBO 0 diff）；FTS V3 bringup defconfig + GCC 4.9 构建 0 warning；unsigned boot.img 静态封装（仅 kernel 替换，无 AVB footer）。
- **E-009/E-010**：AW87339 主驱动候选（MTK 4.14 v1.3.2）先入树构建（E-009），再按 stock 251 反汇编还原主/副驱动与 SPRD board hook（main/receiver 独立实例与 ready flag、headset_status=`sprd_hdst`+856、hook id0→主驱动/id1→receiver、4 组默认表、set_update 直调 request_firmware_nowait）；E-010 GCC 4.9 构建 0 warning，Image sha `a9e0c502…`，config 与 E-009 一致。仅静态/构建，未运行、未启动、未刷写；12117 函数级对照见 E-011（静态指令等价，C-047/H-022）。
- **E-011/E-012**：E-011 对 stock 12117 与 251 的 AW87339 主/副驱动与 hook 三区间做归一化逐指令比较（main 1773/receiver 1757/hook 699，差异 0；默认表 rodata 相同）；E-012 以设备当前 boot 只读镜像（`e0a0a46c…`）为模板、仅替换 E-010 Image 并重算 boot v1 偏移、去除嵌入 vbmeta/AVB footer，产出 P3 候选 boot（36,700,160 B，sha `109eb4b1…`；ramdisk `05a40aad…`、recovery_dtbo `67523e7b…` 保持）。仅静态，未刷写/未重启/未启动，恢复链与授权见 `handoff/P3-REQUEST.md`（C-047/C-048/C-049，H-023）。
- **符号**：设备运行内核 kallsyms 文本符号命中：dsi 188/206、disp adf core 86/217、panel-if 27/54、fan54015 26/42、focaltech_touch_V2_2 75/239、v3 69/256、adaptive-ts 0/125（KALLSYMS_ALL=n，未命中含大量数据符号）。详见 NOTES-003 §5。
- **DTB**：设备 DTB/DTBO 提供了全部板级节点（RM67191 576×1440、fts_ts@0x38、fan54015、aw87339、sprd_backlight、gpio-keys 等）；Hadenix 同名面板 dtsi 为 1080×1920，不可复用 ⇒ 板级 DTS 以设备 DTB 为源。
- **适配缺口**：
  1. 触摸：设备 config `TOUCHSCREEN_ADAPTIVE=y` + `_VENDOR_FOCALTECH=y` 但实际驱动是 `fts_ts`（ZTE focaltech_touch 系）；Hadenix 中 ADAPTIVE=y 构建的是 ats_*，FTS_V2_2/V3 为独立 Kconfig。**E-022 已判定设备/stock 核心属 V2_2 血统（82 个 `fts_*` 符号，E-008 的 V3 选型被取代）；V2_2 构建仍缺 8 个 FT8006P/LIC/crc/resume 符号、配置键与二进制矛盾机制 UNKNOWN；bringup 配置改用 `qin2pro_fts_v22_defconfig`，继续补齐并运行时验证（C-069..C-071/H-034）。**
  2. aw87339 音频 PA 驱动：Hadenix 0 命中，设备 kallsyms 50 条 aw87339_* + DT overlay 节点 awinic,aw87339_pa。需从其他 SPRD 4.4/4.9 树移植（H-009）。
  3. 设备 config 中的 ZTE 专属项（26 项 enabled）不适用于 Qin；以设备 config 为目标而非 Hadenix defconfig。
  4. 设备当前 boot 是第三方 recovery+Magisk 镜像；E-004 确认国内 PAC v1.1.8 为 Qin Android 9 build 251（C-023）；E-005 确认 q2p 国际版包为 SPRD build 12117，且与现机 vendor/product 内容、dtb/dtbo/vbmeta/l_modem 一致（C-027/C-028）。两套原厂 kernel 分别为 2f176076...（251，#1 Nov 6 2020）与 9b3e411b...（12117，#1 Mar 23 2020），均非设备当前 #2 Nov 7 2020；冷启动日志仍缺。

## P1 门槛判定（2026-12-19）
- 选择有证据支持的基线：是（D-001，候选 A）。
- 固定 commit：是（`02656cbf2b9dfde4bbfc8fe584a02e25943d2144`）。
- 明确未知和替代路线：是（见上"适配缺口"与 HYPOTHESES）。
- **判定：P1 门槛通过（条件性）** —— 基线固定、证据归档；H-007 构建可编译性已由 E-007 证实（Image+2 模块，0 warning），启动/ABI/板级适配未验证；后续若出现 BSP 级运行时不兼容再回退复查候选。
- 替代路线：若无原厂 4.4.147 源码可用，继续寻找 Qin/Doov/ODM 同代 SPRD 4.4.147 树；aw87339/触摸驱动可从其他 SPRD 树移植；4.14.199 移植树仅作参考。

## 待做比对（P1 剩余）
1. ~~focaltech V2_2 vs V3 差异符号/版本串与设备二进制（反汇编/固件版本）核对~~ → E-022 已判定设备/stock 属 V2_2 核心血统：82 个 `fts_*` 符号双向差集 0，V2_2 构建缺 8/多 75，`fts_i2c_read_reg` 54/54 助记符一致（C-069/C-070）；余下：定位并补齐 8 个缺失符号的来源/实现，并做运行时验证。
2. 设备内核二进制（raw/small/boot kernel）`__ksymtab`/vermagic/字符串级对照（需 vmlinux/System.map 生成后）。
3. ~~aw87339 驱动公开源检索~~ → E-009 找到公开 MTK 4.14 主驱动候选并构建，E-010 按 stock 251 反汇编重建副驱动与 board hook 并构建，E-011 完成 12117 函数级静态等价对照；余下：运行时/音频验证（H-021 OPEN）、Silead 指纹核验（原厂实际加载 microarray_fp）。
4. ~~原厂 Android 9 固件获取~~ → E-004 已确认国内 PAC=build 251；E-005 补充 q2p 国际版=build 12117（C-027），与现机 vendor 层同代际（C-028）；余下为两包 eMMC 整包刷写/重分区/NV 行为验证（C-025/C-026/C-029）与冷启动日志采集。国际版顶链 AVB 未 full-follow、IMEI 风险未验证（C-031/H-016）。
5. ~~首次可编译性（H-007）~~ → E-007 已确认 GCC 4.9 可构建 Image+2 模块（仅构建/静态；C-035）；E-008/E-010/E-012 已完成 DTS/DTBO、触摸映射、aw87339 与 P3 候选 boot 静态封装；余下：启动验证（P3 需恢复链确认与用户授权，见 `handoff/P3-REQUEST.md`；H-023 运行时 OPEN）。
