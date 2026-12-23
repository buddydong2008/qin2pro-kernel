# NOTES-077 — E-076 静态反汇编复核：platform/noirq 候选路径 E-056 vs 原厂 #2（INCONCLUSIVE）

## 实验 ID / 日期 / 当前 commit
- 实验 ID：E-076；日期：2026-12-24 07:08–07:12 UTC+0800；基线 commit：`26807d0`（E-075 文档/打包脚本已提交）。
- 目的：承接 E-074/E-075（`pm_test platform` 后 ADB offline），静态核对 E-056 与设备原厂 #2 的 PM noirq 路径及 SPRD I2C PM 回调是否存在逻辑差异，进一步缩小候选范围。

## 主假设及可证伪条件
- 主假设：E-056 在 `dpm_suspend_noirq`/`dpm_resume_noirq`、`pm_runtime_force_suspend`/`pm_runtime_force_resume` 及 `sprd_i2c_{suspend,resume}_noirq`/runtime PM 回调上的源码/二进制逻辑与原厂 #2 一致，E-056 的这些改动不是 platform/noirq 失败的可归因差异。
- 可证伪条件：若归一化反汇编出现控制流或操作差异（除 struct 偏移/rodata/字符串/编译器后缀），则存在代码差异需进一步定位。

## 对照组及已知状态
- 对照：设备原厂 #2 `qin2pro-local/E-059/stock/stock-boot-vmlinux.elf`（`b8b9762d…`，Linux 4.4.147 #2 SMP PREEMPT Sat Nov 7 11:19:39 CST 2020）与 `E-059/logs/vmlinux.nm`。
- 实验：E-056 Image `249b9929…` 与 `E-056/logs/vmlinux.nm`；设备当前仍 ADB offline，本次为离线静态比对。

## 唯一因果变量 / 其余组件是否哈希相同
- 静态对比固定输入：`work/audio_disasm_diff2.py`（sha256 `d5ed88a5…`）+ 两侧 vmlinux.nm/ELF/Image；无设备变量，无构建产物变化。

## 构建环境、命令、退出码
- 无构建。命令（qin2pro-local 下）：`python work/audio_disasm_diff2.py sprd_i2c_suspend_noirq sprd_i2c_resume_noirq sprd_i2c_runtime_suspend sprd_i2c_runtime_resume pm_runtime_force_suspend pm_runtime_force_resume dpm_suspend_noirq dpm_resume_noirq` → RC=0；输出 `E-076/logs/pm_noirq_disasm_diff.txt`（5,087 B，sha256 `e47b362e…`）。
- 归一化：分支目标映射到符号名并去 `.constprop/.isra/.part/.cold` 后缀；绝对地址映射符号；对 arm64 指令用 Capstone 反汇编后 SequenceMatcher 比对。

## 操作与真实设备身份/分区（脱敏）
- 无设备操作；设备 `qin2pro offline transport_id:1`（07:00 复测），fastboot 空。E-075 调试镜像未刷写。

## 预期结果
- 若静态逻辑一致：各函数两侧指令数相同，ratio 高，剩余差异只出现在结构体偏移、rodata/字符串或符号命名。

## 实际观察与完整日志链接
- 结果：`sprd_i2c_suspend_noirq` 5/5 instructions ratio 1.000；`sprd_i2c_resume_noirq` 5/5 1.000；`sprd_i2c_runtime_suspend` 13/13 1.000；`sprd_i2c_runtime_resume` 61/61 1.000；`pm_runtime_force_suspend` 59/59 0.966（差异仅 struct 偏移 0x1a8/0x218→0x328/0x8f0）；`pm_runtime_force_resume` 66/66 0.955（同上 + rodata 地址）；`dpm_suspend_noirq` 235/235 0.872、`dpm_resume_noirq` 220/220 0.895（struct/rodata/字符串偏移，控制流一致，与既往一致）。
- 范围：源码树 `drivers/` 中 ARM64/SPRD 实际用到的 `suspend_noirq` 回调为 `drivers/base/power/domain.c`（genpd）与 `drivers/i2c/busses/i2c-sprd-v2.c`；v3 驱动无 `suspend_noirq`。运行时 DTS 含 7 个 `sprd,r8p0-i2c` 节点与 1 个 `sprd,r9p0-i2c` 节点；E-056 resolved.config:503 `CONFIG_PM=y`、1716-1718 `CONFIG_I2C_SPRD/V2/V3=y`。
- E-056 resolved.config 未启用 `CONFIG_SPI_SPIDEV`，E-056 vmlinux.nm 无 mir3da/stk3x3x 符号 → 补丁 0012/0013/0014 新增的 suspend/resume 驱动不在 E-056 中，不参与本路径。
- 证据：`research/evidence/2026-12-24/e076_pm_noirq_static.txt`（3,330 B，sha256 `0fb2e361…`）与 `e076_pm_noirq_disasm_diff.txt`（5,087 B，sha256 `e47b362e…`）；本地 `E-076/logs/pm_noirq_disasm_diff.txt`。

## 结论: PASS（静态一致性） / 根因 INCONCLUSIVE
- 未发现 E-056 在 PM noirq 核心函数或 SPRD I2C PM 回调上的单方面代码差异；E-076 使“自研补丁直接改坏 PM noirq 路径”的候选进一步减弱，但 stock #2 在同一 TWRP 环境下的实际行为尚未测，无法判定失败是 vendor 基线/环境固有还是配置所致。
- 登记 C-145（OBSERVED 静态对比）、H-083（HYPOTHESIS：platform/noirq 失败为 vendor 基线/环境共因，待 clean E-056 vs stock #2 A/B 检验）。

## 替代解释 / 局限
- 结构体偏移变化本身可能改变实际内存布局，但函数控制流和存取序列一致；无法排除跨模块交互/运行时锁竞争。
- `i2c_lock_adapter` 的 noirq 持锁死锁候选（NOTES-075 Round 55）仍为静态推测，未抓到现场。
- 原厂 #2 的 vmlinux.nm 来自 vmlinux-to-elf 恢复，符号边界可能与 E-056 构建符号表存在少量粒度差异（指令数两侧相同，风险低）。

## 回退结果
- 无设备/构建变更，无需回退。

## 下一步
1. 设备恢复后先按 E-075 计划跑 `capture-after-reboot-pstore.sh`、确认 pm_test=none 与三分区哈希，再做 clean E-056 platform A/B（优先运行时 `console_suspend=0` + `pm_print_times=1`，用 `e074_platform_marker.sh` 留 START/RETURNED）。
2. 若 clean E-056 仍挂死，用 E-059 stock #2 signed recovery 做同条件 A/B，验证 H-083；必要时再刷 E-075 调试镜像或考虑串口。

## Round 57 补充：E-077 platform 运行时诊断脚本已准备（未运行）
- 新增 `scripts/e077_platform_diag_marker.sh`：设备端 detached 运行，先写 `/data/local/tmp/e077_platform_diag_marker.txt` 的 START/ARMED（含 cmdline/uname/lsmod/vendor mount 与原始 console_suspend/pm_print_times），运行时写 `console_suspend=0` 与 `pm_print_times=1`（不刷镜像），再写 `platform` + `echo mem`；若 `echo mem` 返回则写 `RETURNED rc=...`、恢复 `pm_test=none` 与两个原始开关、追加 `dmesg | tail -n 200` 并 sync。仅 START 表示内核未从 suspend 返回；有 RETURNED 则看 dmesg/检查 USB/adbd。
- 另：`suspend_late` 枚举（drivers/**/*.c 中 `.suspend_late=`/`SET_LATE_SYSTEM_SLEEP_PM_OPS`）命中 19 文件，均为 ACPI/i915/DMA/IOMMU 等非 SPRD 平台驱动，SPRD/ARM64 相关仍只有 genpd（domain.c）与 `i2c-sprd-v2` 的 noirq 路径。
- 脚本尚未在设备上执行（设备仍 ADB offline）。

## Round 58 离线补充：platform 阶段新增的 genpd/I2C 候选范围
- 运行时 DTS `dev_runtime.dts:1107` `disp-power-domain@402b0058`（phandle 0x5c）仅被 3 个设备引用：`dispc@63000000`（L1772-1777）、`dsi@63100000`（L1862-1868）、`sprd-gsp`（L4728-4733）；全 DTS 无其他 `power-domains` consumer。
- genpd noirq（`drivers/base/power/domain.c:785-810`）：`pm_genpd_suspend_noirq` 先 `genpd_stop_dev`，`suspended_count++`，仅当 `suspended_count == device_count` 且 `sd_count==0` 时（同文件 L592-596）才调用 `genpd_power_off` → `disp_power_off`；`pm_genpd_resume_noirq`（L818-840）反向先 `pm_genpd_sync_poweron` 再 `genpd_start_dev`。
- `disp_pm_domain_sharkl3.c:36-68` 的 power_on/off 仅 mdelay(10)+`regmap_update_bits` 写 `REG_PMU_APB_PD_DISP_CFG` bit25 `BIT_PMU_APB_PD_DISP_FORCE_SHUTDOWN`（off 置 1，on 清 0），并 pr_info；无寄存器状态等待。
- 结论：platform 相对 devices 额外进入的路径中，候选仍为 genpd（disp 域 3 个 consumer）与 `i2c-sprd-v2` noirq；本轮未获得能区分“内核挂死”与“已 resume 仅 USB/adbd 不可达”的新证据（无现场/无 marker/pstore）。设备 07:30 仍 `qin2pro offline transport_id:1`。
