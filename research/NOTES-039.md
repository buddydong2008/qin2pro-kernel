# NOTES-039 — STK3x3x ALS/PS 传感器驱动移植与隔离构建（E-039）

> **历史更正（2026-12-21，E-040）**：本记录第 11/16/18 行关于候选 `stk_als_delay_store` 下限为 110 ms、仅缺三 int 清零的描述不准确。E-040 对 E-039 产物反汇编实测：E-039 候选阈值为 `0x39386ff/0x3938700`（60,000,000 ns，60 ms），且缺 FIR 三字段清零；stock 为 110,000,000 ns 并清 `fir.sum/number/idx`。E-040 补丁 0015 已修正，详见 `research/NOTES-040.md`、C-100/C-101。以下原始记录保留作历史。

- 实验 ID：E-039 / 日期：2026-12-21（UTC 构建时间戳 2026-12-22 00:00:00）/ 当前基线：Hadenix 4.4.147 @02656cbf2b9dfde4bbfc8fe584a02e25943d2144 + 补丁 0001..0014
- 主假设（H-050）：把公开 Nubia STK3x3x 驱动（补 sensor_common、ASUS poll_delay 逻辑与按 stock 反汇编补的 misc fops）适配进 Hadenix 4.4.147 基线并启用 CONFIG_INPUT_STK3X3X=y，可以在 clean 基线上编译通过，并补齐 stock/设备的 STK/STK3X3X 内置文本符号。
- 可证伪条件：若补丁 0014 不能在 clean baseline 应用/构建；或 vmlinux.nm 未出现 stk3x3x_open/release/unlocked_ioctl、stk_als_delay_show/store；或符号基名覆盖 STK 47/47、STK3X3X 18/18 失败；或引入 CONFIG_INPUT_STK3X3X 以外的配置差异，则假设降级/拆分。

## 对照组及已知状态
- 对照候选：E-038 产物（clean-e038 @02656cbf + 0001..0013，GCC 4.9）：Image 17,286,880 B sha a8d2b533…、vmlinux.nm 4,052,216 B sha 8bc4a31174ffc997da6acaea36144a6c4d60e2926f1b007828ca1a951e6be8b5、resolved.config 109,186 B sha b3fcdd9e…；候选相对设备 built-in missing=119（clone-only 21 + base-absent 98），其中 STK 65、MIR3DA 15 等缺口；E-038 候选 stk_*/stk3x3x_* 文本符号均为 0。
- 符号 oracle：stock 12117 nm（私有 qin2pro-local/work/e010_cmp/stock_12117_vmlinux.nm sha 468eec66…）与设备 kallsyms（sha e5a5bd99…）的 STK 家族文本符号集合逐项相等：stk_ 47、stk3x3x_ 18，共 65。
- 候选源（私有，不入库）：qin2pro-local/work/e039/nubia/（公开 ztemt/NX659J_Q_kernel @6384c171bcca6dc0f01324a50ef8b77748f71cad 的 drivers/nubia/sensors/{sensor_common.c,sensor_common.h,Kconfig,Makefile} 与 stk3337/{stk3x3x.c,stk3x3x.h,Makefile}）、qin2pro-local/work/e039/asus/（LineageOS android_kernel_asus_sdm660 lineage-18.1 @e26f265140972b3fc24b583790d7910d907eb580 的 stk3x3x.c/.h，仅作 poll_delay 逻辑对照）；本地 staging qin2pro-local/work/e039/stage/stk3x3x/。
- stock 12117 ELF（私有 qin2pro-local/work/e030/stock_12117_vmlinux.elf sha 57468574…）反汇编佐证：misc_register（minor 0xff，name als_ps，fops 含 open/release/unlocked_ioctl）；ioctl 命令 0x40041c04 SET_LFLAG、0x40041c03 SET_PFLAG、0x80041c01 GET_PFLAG、0x80041c02 GET_LFLAG、0x40011c05 GET_DATA；poll_delay show 为互斥锁下读 ktime_t 并按 %lld 输出，store 为 kstrtoull(...,10,...)，小于 110,000,000 ns 时夹到 110,000,000 ns，并清 stk_data+636/+640/+632 三个 int（E-040 已把这三个 int 映射为 `struct data_filter.fir` 的 number/idx/sum；候选 E-040 偏移 +796/+800/+792）。

## 唯一因果变量
- 只新增补丁 kernel/patches/0014-input-misc-add-stk3x3x-als-ps-driver.patch（5500 行 / 163,467 B / LF-only 0 CRLF / sha256 2a6afc4e6e255100dcf7c767e1c0105d144da92f9980347abf786d17291b7c20 / 9 files +5440）。
- 补丁改动：arch/arm64/configs/qin2pro_aw87339_defconfig 追加 CONFIG_INPUT_STK3X3X=y；drivers/input/misc/Kconfig 新增 INPUT_STK3X3X（tristate, depends on I2C, default n）；drivers/input/misc/Makefile 增加 obj-$(CONFIG_INPUT_STK3X3X) += stk3x3x/；新增 drivers/input/misc/stk3x3x/{Kconfig,Makefile,sensor_common.c,sensor_common.h,stk3x3x.h,stk3x3x_main.c}（5176 行主驱动）。
- 适配/重建内容：主驱动由 Nubia stk3x3x.c 改名/修改，include 本地 sensor_common.h 与 <linux/miscdevice.h>；移植 sensor_common.c（sysfs helpers）；按 stock 反汇编补 stk3x3x_open/release/unlocked_ioctl、global_stk3x3x_i2c_client、miscdevice als_ps（MISC_DYNAMIC_MINOR）及 stk_als_delay_show/store（poll_delay 属性，NS 单位、%lld；**E-040 历史更正：E-039 候选实际为 60 ms 下限，E-040 才改为 110 ms**）；probe 中 misc_register 并设置全局 client，错误/remove 路径清理。
- 4.4 编译适配（仅本地 stage，重新上传生成最终补丁）：stk_alscode2lux 两处 64 位打印改 %llu + (unsigned long long)；去掉日志串中误写 %write 的 %；stk3x3x_get_als_reading 未初始化 ret 改为先赋值再判错；int64_t 打印改 %lld；ps_tune0_delay*2 改 ktime_add(...)；ktime_to_ns 打印加 (long long) 转换。
- 已知与 stock 的差异（必须保留）：未实现 stock stk_als_delay_store 对 stk_data+636/+640/+632 三个 int 的清零（**E-040 历史更正：E-039 候选还实际使用 60 ms 下限；E-040 已按 stock 映射/修正为 110 ms 并清零 fir.sum/number/idx**）；Nubia 源并非 stock 权威源，misc fops 是从 stock 反汇编重建；未做逐指令等价或全行为等价声明。
- 其余组件是否哈希相同：项目 kernel/configs/qin2pro_fts_v22_defconfig 不动；clean 副本内由 post-0011 aw87339 defconfig 复制后再 sed 设置 FTS_V2_2=y/FTS_V3=n，实际以 resolved config 核对。
## 构建环境、命令、退出码
- VM：los-b1（johnsmith gcloud / project cloud-engine-4999），经 cloud-idle/project-build.sh --project qin2pro 执行；项目根 /home/drq-b/projects/qin2pro。
- 树：clean-e039 = Hadenix 02656cbf2b9dfde4bbfc8fe584a02e25943d2144 + 0001..0003（patches-e013）+ 0004（E-017）+ 0005..0007（E-025）+ 0008（E-028）+ 0009（E-029）+ 0010（E-032）+ 0011（E-034）+ 0012（E-036）+ 0013（E-038）+ 0014（E-039），全部 APPLIED。
- 工具链：$PROJECT_ROOT/toolchain/aarch64-linux-android-4.9（GCC 4.9.x 20150123 prerelease）；ARCH=arm64、CROSS_COMPILE=...aarch64-linux-android-、LOCALVERSION=、KBUILD_BUILD_TIMESTAMP='2026-12-22 00:00:00 UTC'、KBUILD_BUILD_USER=builder、KBUILD_BUILD_HOST=qin2pro-build、KBUILD_BUILD_VERSION=1、O=$PROJECT_OUT/e039-stk。
- 命令：make O=... qin2pro_fts_v22_defconfig、make O=... olddefconfig、make O=... -j$(nproc) Image modules；脚本 logs/E-039/e039_build.sh（4,892 B sha fe0a0136d178f22f09564f113207a81d28cbb62e1b64845357d87c8912560c0c）。
- 结果：BUILD_RC=0 WARNINGS=0 ERRORS=0；最终 kernelrelease=4.4.147；首次带 -Werror 的编译错误（格式/未初始化）已修复后重建，最终 build.log 覆盖为成功日志。

## 产物与哈希（大产物留 VM，文本证据入库）
| 产物 | 大小 (B) | SHA-256 |
|---|---|---|
| Image | 17,354,848 | 5b46a1f8… |
| Image.gz | 7,021,265 | 84343a5c… |
| vmlinux | 193,159,864 | 1a28d208… |
| vmlinux.nm | 4,060,810 | ce7b8088… |
| leds-sprd-bltc-rgb.ko | 266,344 | 0921afce… |
| sprd_vibrator.ko | 234,272 | af5be280… |

- 两个模块 vermagic 均 4.4.147 SMP preempt mod_unload modversions aarch64。
- logs/E-039/ 21 个文件（build/defconfig/olddefconfig/worktree-add.log、resolved.config、config_vs_e038.diff、vmlinux.nm、nm-name-type、e038-nm-name-type、symbols_added/removed_vs_e038、stk-symbols、modules-info/list、source-diff-stat、kernel-release、sha256sums、README.md、e039_build.sh）全部入库，SHA256SUMS 20 项校验通过；大二进制不入公库，保留 VM /home/drq-b/projects/qin2pro/out/E-039/ 与 out/e039-stk/。

## 静态结果（配置 / 符号 / 缺失对账 / 绑定）
- 配置：resolved.config 109,209 B sha 2289553f8fce06d43991354cfc52f92edcaa834bcf7ca402d3347d347447e0ff；相对 E-038 仅第 1620 行 CONFIG_INPUT_STK3X3X=y（config_vs_e038.diff 单行）；CONFIG_STK3310 仍 n；MIR3DA/FTS/AW87339/SPIDEV 配置不变。
- 符号增量（E-038→E-039 nm）：raw added 220 行（t109/r86/b9/T7/d4/B3/D2）、removed 0；去重后 218 个 (name,type)（多出的 2 为 module metadata 重复）；文本符号新增 116；候选 STK 家族文本符号 111（stk_ 81 + stk3x3x_ 30）。
- 关键符号地址：stk3x3x_open @ffffff800863c5bc、stk3x3x_release @ffffff800863b574、stk3x3x_unlocked_ioctl @ffffff8008641a1c、stk_als_delay_show @ffffff800863bf88、stk_als_delay_store @ffffff800863c2cc、stk3x3x_probe @ffffff800863e534、stk3x3x_miscdev @ffffff80090a7b98、stk3x3x_fops @ffffff8008a52aa0。
- 覆盖（scripts/stk_symbol_check.py）：stock/设备/候选基名归一（去 .part/.isra/.constprop/.cold.N）：STK 47/47、STK3X3X 18/18，base_missing 均为空；raw 精确名缺 6 个变体：stk_ps_val.isra.18（候选 plain stk_ps_val）、stk3x3x_enable_als（候选 .part.23）、stk3x3x_enable_ps.isra.22（候选 .isra.30）、stk3x3x_i2c_read_data.isra.14（候选 .isra.13）、stk3x3x_set_ps_thd_h.isra.12（候选 .isra.11）、stk3x3x_set_ps_thd_l.isra.13（候选 .isra.12）。候选额外基名 STK 34 个、STK3X3X 12 个。
- 设备 built-in 缺失对账（scripts/missing_source_reconcile.py）：E-038 119 → E-039 60（clone-only 21→26；base-absent 98→34：F2FS-heuristic=6、HEADSET=4、I2C=1、MIR3DA=15、STK=1、UNCLASSIFIED=5、VMA=2）；候选 text unique 39,930；vmlinux.nm 96,060 行。STK 组仍列 stk3x3x_enable_als 为源码文本缺失，但 clone 匹配确认候选有 .part.23（启发式口径差异）。
- 绑定/运行时边界：research/evidence/2026-12-19/dev_runtime.dts 无 stk,stk3x3x/stk3337/stk3x3x/als_ps 节点（i2c@70900000 只有 tcs3430@39 disabled，compatible ams,tcs3430）；device_modules.txt 仅有 tcs3430 ... Live，无 stk/als_ps；device_input_devices.txt 仅 fts_ts/gpio-keys/headset/keyboard；驱动可编译但不代表设备会 probe，实际绑定/probe 路径 UNKNOWN，runtime NOT_TESTED。
## 预期结果
- 构建/静态预期（本轮验证）：0014 在 clean baseline 可重放；GCC 4.9 0 warning/0 error；resolved config 仅多 CONFIG_INPUT_STK3X3X=y；STK/STK3X3X 基名覆盖 47/47 与 18/18、built-in 缺失从 119 降到 60；既有 FTS/AW87339/SPIDEV 符号与配置不漂移。
- 运行时预期（未测）：驱动在 DT 有匹配节点/注册路径时 probe、I2C 读 chip id、输入设备注册（ABS_DISTANCE/ABS_MISC）、misc /dev/als_ps open/ioctl、sysfs poll_delay、ALS/PS 数据与 IRQ、suspend/resume。

## 实际观察与完整日志链接
- 构建/符号/缺失证据：research/evidence/2026-12-21/e039_build_summary.txt（4,310 B sha 96f8d373…）、e039_symbol_check.txt（7,524 B sha 01336e6e…，102 行）、e039_missing_reconcile.txt（6,587 B sha d70f4984…）；脚本 scripts/stk_symbol_check.py（7,580 B sha 38060028…，py_compile 通过且生成证据可复现）；完整日志 logs/E-039/（README、build.log、resolved.config、vmlinux.nm、symbols_added_vs_e038.txt 220 行、symbols_removed_vs_e038.txt 0 行、SHA256SUMS 等）。
- research/evidence/2026-12-21/SHA256SUMS 已更新为 49 项且全量 sha256sum -c 通过（最新大小/hash 见 MANIFEST §4ah）。

## 结论：PASS（构建/静态）；runtime NOT_TESTED
- 构建与静态：补丁 0014 在 clean baseline + 0001..0013 上成功应用；GCC 4.9 构建 0 warning/0 error、release 4.4.147；配置仅新增 CONFIG_INPUT_STK3X3X=y；设备/stock 的 STK 家族文本符号基名覆盖 47/47 + 18/18，原始精确名缺 6 个仅因编译器 clone 后缀差异；整机 built-in 缺失 119→60。证据和校验和已落库。
- 运行时：未加载驱动、未运行/启动、未在设备上 probe/测 ALS/PS/IRQ/睡眠唤醒；不得把符号补齐或编译成功当作传感器功能可用。

## 替代解释 / 局限
- 候选源是 Nubia 4.x 驱动 + ASUS poll_delay 兼容实现 + 按 stock 反汇编补的 misc fops/delay，不是 stock 权威源码；基名覆盖不等于指令/行为等价。
- 与 stock 的已知缺口：stk_als_delay_store 未清 stock 三个 int（+636/+640/+632）；struct 布局与部分字段语义可能不同；ACPI/DT 属性名与硬编码阈值（如 transmittance/PS 阈值、state-reg 等）可能需按 Qin2Pro 实际硬件调整，全部未测。
- 设备 runtime DT 无 STK/als_ps 节点、现有传感器模块是 tcs3430（Live），STK 极可能不 probe/甚至被设备树禁用；此驱动的符号补齐只解决“设备内置代码存在”问题，不证明设备真的使用 STK。
- 仅增加驱动源/配置与补丁，不改项目 FTS v22 配置快照、不重封 boot.img、不写/不刷/不重启设备。

## 回退结果
- 回退 = 逆 apply kernel/patches/0014-input-misc-add-stk3x3x-als-ps-driver.patch（或从 clean-e038 状态重建）；不影响既有 0001..0013 补丁、构建流程或设备。未操作设备，无需设备回退。

## 下一步
1. E-040：核对 STK 6 个 raw 变体与 delay_store 三字段/struct 差异，按 stock 反汇编做行为级差异表；继续量测 DT 是否需要在板级 DTS 增加 STK 节点（需设备/原理图证据，不猜测）。
2. 继续剩余 base-absent 34：F2FS6/HEADSET4/I2C1/MIR3DA15/UNCLASSIFIED5/VMA2（STK1 为克隆变体启发式），并评估 SPIDEV 扩展与 MIR3DA 剩余符号。
3. P3 仍等待用户确认恢复链与操作窗口（m04849 要求先完成 recovery→Android 重启循环确认）；授权前不写/不刷/不重启设备。
