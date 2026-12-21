# NOTES-037 — E-037：剩余 MIR3DA/STK 传感器缺失符号的公共源码寻访与来源核对（2026-12-21）

实验 ID / 日期 / 当前 commit：E-037 / 2026-12-21 / af412591（E-036 文档提交，工作树基线干净）。

## 主假设及可证伪条件
- 主假设（H-048）：E-036 后设备 built-in 仍缺 171（clone-only 21 + base-absent 150），其中 MIR3DA（56）、NSA（4）、STK（47+18）等厂商传感器驱动大多可从公开 GPL-2.0 厂商内核源码找到高覆盖候选，从而为 E-038/E-039 的隔离移植与构建提供输入。
- 可证伪条件：公开搜索无法找到与 stock ELF 路径/字符串/符号族对应的 GPL 源，或找到的源覆盖不到主要缺失组。E-037 找到 15 个候选文件、覆盖 MIR3DA 50/56 + NSA 4/4 + helper 7/8 与 STK 45/47 + STK3X3X 18/18（各自并集），主假设部分成立；不等于任何候选与 stock 指令或行为等价。

## 输入与证据边界
| 输入 | 路径 | SHA-256 |
|---|---|---|
| stock 12117 nm | 私有 `qin2pro-local/work/e010_cmp/stock_12117_vmlinux.nm`（1,486,094 B） | `468eec660518a4925be2f99380ea66cf556d925d50241b87d077ecc621d608f2` |
| stock 12117 ELF | 私有 `qin2pro-local/work/e027/stock_12117_vmlinux.elf`（19,019,574 B） | `57468574644541896b15fcc73a68d62dd04a4ff62a4ac2160eb44cc393a6b2e3` |
| E-036 候选 nm | `logs/E-036/vmlinux.nm`（4,048,059 B） | `17aad888ba66772089e1e7f7fcded0d04b8eb92823026ccb64953ca5d052ef0c` |
| E-036 缺失对账 | `research/evidence/2026-12-21/e036_missing_reconcile.txt`（9,912 B） | `a0973fc33248de09a379d79c36f01ed5c37c3079a542ad3b12ecd8ee3116e9d6` |
| E-036 resolved config | `logs/E-036/resolved.config`（109,160 B） | `9ac7f0b2e1ee745d9d0209154bc9e0fe0944d11c6d810020ab3bf65008f89751` |
| 设备 kallsyms | 私有 `qin2pro-local/logs/device/kallsyms` | `e5a5bd998a954c5364d76348422ad1ddf8c779c41ed7a8589b10e38f37ad77a7` |

- 预期/目标：验证 stock 12117 ELF 中 MIR3DA/STK 厂商驱动的真实存在与嵌入路径，寻找公开同族源，统计函数覆盖，并明确未覆盖符号、许可证与来源 commit；不移植、不构建、不运行、不操作设备。
- 私有候选源目录：`C:/Users/drq-b/dsh/qin2pro-local/work/e037/cand/`（下载后未入公库；候选仓库与 commit 见 manifest 表）。私有下载脚本 `qin2pro-local/work/e037/gh_search.py` 使用本地 token/代理，token 不入库不打印。

## 候选源码来源（全部文件头含 GNU General Public License 声明）
| 本地文件 | 公共仓库 @ commit | 仓库内路径 | 大小/ SHA-256 |
|---|---|---|---|
| `sprd_mir3da_core.c` | kanadenadi/android_kernel_sprd_sc9832e @ `0575b83dbee83f9bed0d0ab7b71c3876e47ab6d5` | drivers/input/misc/mir3da/mir3da_core.c | 55,590 B / `65a3fd7f2c8eb09af4633840b01330782483fc47a8464954c0a774ef2d26b1e4` |
| `sprd_mir3da_cust.c` | 同上 | drivers/input/misc/mir3da/mir3da_cust.c | 39,617 B / `719596f8d21206e8e6eca3dbdb8a64bc5b8c2f86f0f52bbb9e0a7c3cf5018301` |
| `w250_mir3da_core.c` | linhui200699/w250 @ `1b7992815c9fddc215e5d455bd95a665d7af21d5` | kernel-4.4/drivers/misc/mediatek/sensors-1.0/accelerometer/mir3da/mir3da_core.c | 62,583 B / `d59f8ccf60838484fa3b392355443aa298d35a72f3da7fe3991c3895733db28a` |
| `w250_mir3da_cust.c` | 同上 | .../mir3da/mir3da_cust.c | 32,698 B / `14ce6a0a8b33b5cbc999fee98d58bd78bf98e74ad10236e46befbed65ff5d7fa` |
| `friendly_mir3da_core.c` | friendlyarm/h3_lichee @ `ff3ae597eb9350d19a20f04f6b5a548e644a59e4` | linux-3.4/drivers/hwmon/da380/mir3da_core.c | 81,388 B / `f75335ecbd1b82fe7f9a03c51c29ea7a9bf7d876f07ed8304ee61a1640f4e11a` |
| `friendly_mir3da_cust.c` | 同上 | .../mir3da_cust.c | 37,491 B / `38ee832f4bb26409c0e738f801acb479d883179577b47b50cdb8458093994d40` |
| `xapp_mir3da_core.c` | xapp-le/kernel @ `59dbf6a4998e967eb9c6bdcc9b506c0d96acb26b` | drivers/input/misc/gsensor/mir3da/mir3da_core.c | 79,126 B / `f4f7118f7df0b9b1fd1b4ca699ccec8f6b4a2ad6872d4f2d652e9b50a82403c2` |
| `xapp_mir3da_cust.c` | 同上 | .../mir3da_cust.c | 35,868 B / `7d5062515cbacd355298c1243d5b24b092ef051dd7253638c2f32e56086b9494` |
| `lenovo_mir3da_core.c` | Lehkeda/kernel_lenovo_sp7731gea @ `719192a3b5bf9ec5b83f5370ed268a4a3f2ca0bd` | drivers/ontim/gsensor/mir3da_core.c | 80,219 B / `9fcc20ced9ecc448af3ef586599293a933b604b9cbececda303f9585bec8cdc3` |
| `lenovo_mir3da_cust.c` | 同上 | .../mir3da_cust.c | 34,858 B / `9f64c0adc489690a653bb2cbf65285d033a7422ec36d11b6e13e2fc5bd197444` |
| `rk_da223_core.c` | rockchip-linux/kernel @ `77168c8d5ab82399f65a80e9f807b50ba37cf483` | drivers/input/sensors/accel/da223_core.c | 62,009 B / `ea43bf53166177a717d9904ddae820a0c2db4ad291bbb07f85d64d6cfd16309e` |
| `rk_da223_cust.c` | 同上 | .../da223_cust.c | 28,548 B / `fe0e0829afa458face852066e78a53a2685f20290746aa17941fe7ec6a8d0517` |
| `nubia_stk3x3x.c` | ztemt/NX659J_Q_kernel @ `6384c171bcca6dc0f01324a50ef8b77748f71cad` | drivers/nubia/sensors/stk3337/stk3x3x.c | 145,482 B / `1a79d29ad10000e506a61bdc41a0a0e0158788aab057063dd03947060eb52c30` |
| `samsung_stk3x3x.c` | topser9/kernel_samsung_universal7885 @ `ae3bd5aef8fd81bff8c8807fa9a16ef47970b9c3` | drivers/sensors/stk3x3x.c | 53,065 B / `d63a3f088169e0157e5c8192217823a2e33351556b060b71362592cc1a362870` |
| `volla_stk3x3x.c` | HelloVolla/android_kernel_volla_mt6763 @ `e14904901fe526651e09c85acee63401bc445024` | drivers/misc/mediatek/sensors-1.0/alsps/stk3x3x/stk3x3x.c | 120,820 B / `9fa2b54500dff95cdf3e1443c7fd4da01e7a72989e36a7239251ec10599128a9` |

## 实际观察（全部来自本轮实测脚本）
- stock ELF 直接证据：`/build/proj/qin2/kernel4.4/drivers/input/misc/mir3da/mir3da_cust.c` 存在（present=True）；字符串 `[MIR3DA] Found Gsensor MIR3DA !`、`[MIR3DA] Probe gsensor module: %s`、`[MIR3DA] Can't parse Mir3da gsensor chipinfo!!`、`stk,transmittance`、`stk,irq-gpio`、`stk,stk3x3x`、`stk3x3x_proc_plat_data` 均存在。`i2c_write_reg` 在 stock nm 中紧邻 `aw87339_get_update`/`aw87339_i2c_remove`，判断属 AW87339 驱动（INFERRED）。
- 基线树（Hadenix 02656cbf）无 `drivers/input/misc/mir3da`、无 `stk3x3x.c`、无 `stk3x1x.c`；E-036 resolved config：`# CONFIG_ZTE_SENSOR_COMMON is not set`、`# CONFIG_STK3310 is not set`、`CONFIG_SPRD_SENSOR_HUB=y`、`CONFIG_INPUT_MISC=y`、`CONFIG_IIO=y`。
- 缺失名分组（脚本解析 E-036 对账报告的 143 个唯一基名）：MIR3DA 56、MIR3DA_HELPER 8、NSA 4、STK 47、STK3X3X 18、AW87339_HELPER 1、F2FS 4、OTHER_SOURCE_PRESENT_OR_UNKNOWN 5。注意 E-036 口径为 base-absent 150，143 与 150 的差异来自脚本对 `ABSENT:` 行的解析/去重及分组启发式，仅为来源核对索引，不替换 E-036 的 171/150 统计。
- 函数定义覆盖（仅按缺失基名在源码中用 `\\bname\\s*\\(` 匹配，非编译/非等价证明）：
  * `SPRD_MIR3DA`（sprd core+cust）：MIR3DA 41/56、NSA 4/4、helper 7/8；未覆盖 15 个 MIR3DA（`clear_step_data/get_sm_enable/get_step_data/get_step_enable/get_tilt_enable/irq_init/pm_resume/pm_suspend/set_sm_enable/set_step_enable/set_tilt_enable/step_clean_show/step_clean_store/step_show/step_work_func`）及 `register_step_count_input`。该树路径与 stock 嵌入路径最接近。
  * `W250_MIR3DA`：MIR3DA 43/56、NSA 4/4、helper 7/8；未覆盖 13 个 MIR3DA（含 `mir3da_detect/direction_remap*/misc_*/work_func` 等），但唯一包含 `mir3da_step_clean_store`。
  * `MIR3DA_ALL`（全部 12 个 MIR3DA/DA223 源并集）：MIR3DA 50/56、NSA 4/4、helper 7/8；仍缺 `mir3da_clear_step_data`、`mir3da_get_step_data`、`mir3da_pm_resume`、`mir3da_pm_suspend`、`mir3da_step_clean_show`、`mir3da_step_work_func`、`register_step_count_input`。
  * `NUBIA_STK`（nubia 单文件）：STK3X3X 15/18（缺 `stk3x3x_open/release/unlocked_ioctl`）、STK 45/47（缺 `stk_als_delay_show/store`）。
  * `STK_ALL`（nubia+samsung+volla 并集）：STK3X3X 18/18、STK 45/47；仅缺 `stk_als_delay_show`、`stk_als_delay_store`。
- 日志字符串命中 stock ELF（去重源文件字面量、长度>=12、无转义）：nubia_stk3x3x 15（含 ` probe successfully`、`fail, err=0x%x`、`fail, ret=%d`、`gpio_direction_input, err=%d`）；w250 core 13、rk_da223 core 13、sprd core 11、friendly core 11、xapp core 10、lenovo core 10；cust 文件 1–4（如 `%s: mir3da_dev register failed`、`accelerometer`、`reading failed!`）；samsung/volla 各 3。
- 关键判断：SPRD SC9832E 树路径/命名最接近 stock 且 `mir3da_cust.c` 对应 stock 嵌入路径，但其缺少 step/tilt 等较新 feature；W250 有 step_clean_store；Rockchip da223 有 tilt/irq_init 等；Nubia STK 覆盖最高但缺 3 个 VFS 操作与 2 个 delay sysfs，STK_ALL 可补齐 18 个 `stk3x3x_*` 主体但仍有 2 个 `stk_als_delay_*` 缺失。未找到任何单一公开源与 stock 的所有 133 个传感器基名完全重合（最多 61/133 或 63/133，分属不同分组）。

## 结论
- **PARTIAL（静态来源核对 PASS，移植/等价/运行时未开始）**：H-048 部分成立——公开 GPL-2.0 厂商树可覆盖 MIR3DA/NSA 与 STK3X3X/STK 的大部分缺失符号，且 stock ELF 路径/字符串与候选同族；但不构成任何候选与 stock 符号齐全、指令等价或可工作的证明。
- E-038 建议以 `sprd_mir3da_core.c`/`sprd_mir3da_cust.c`（路径对齐最好、基础功能完整）做首个隔离移植构建，记录缺失 15 个 MIR3DA/1 helper 的配置/编译处理（不得用假成功 stub 掩盖电源/IRQ/step 关键路径）；E-039 以 Nubia STK + samsung/volla 补齐做 STK 移植，重点核对 3 个 VFS 操作与 2 个 delay sysfs。任何移植前需先确认基线 Kconfig/Makefile/输入子系统接口与 `sensor_common` 依赖。
- 未完成/未证明：未下载/替换基线源码、未改配置、未构建、未加载/运行模块、未测任何传感器 probe/IRQ/sysfs/输入事件；未实机连接/写/刷写/重启；runtime NOT_TESTED。

## 替代解释 / 局限
- 覆盖统计是函数名声明/调用文本启发式，可能漏掉宏/内联/条件编译/静态函数；不同内核版本（3.4/4.4/4.9/5.x）、不同 SoC 的寄存器/供电/GPIO/input 接口可能不兼容，需逐函数核对后再移植。
- 候选树许可证头均为 GPL-2.0（文件头检测），但每文件版权/作者与仓库 LICENSE 仍需移植前逐一复核；公开仓库的 `README` 硬件描述未用于 Qin 设备适配。
- stock ELF 字符串匹配只能证明日志/常量同族，不能证明控制流或硬件行为等价；stock 的 `i2c_write_reg` 归属 AW87339 仅为邻接推断（INFERRED）。
- E-037 仅新增脚本与证据文件；未修改内核源码/补丁，未重封 boot，未操作设备。

## 下一步
1. 为 E-038 在 clean baseline+0001..0012 上移植 SPRD MIR3DA（`drivers/input/misc/mir3da/` Kconfig/Makefile + 配置），先做编译/符号核对并如实记录缺失与接口差异。
2. E-039 设计 STK3x3x 驱动移植（Nubia 主体 + samsung/volla 对照），先核对 `stk3x3x_proc_plat_data`、DTS properties 与 input/sysfs 依赖；持续保留 runtime NOT_TESTED 标记。
3. 每次构建继续用 johnsmith gcloud/los-b1 经 `cloud-idle/project-build.sh --project qin2pro`，证据落库并推送。
4. P3 方案 B（recovery+vbmeta，boot 不动）仍等待用户确认先做 recovery→Android 重启循环与操作窗口（m04849）；授权前不写设备/不重启。