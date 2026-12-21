# NOTES-040 — STK3x3x ALS poll delay clamp 与 FIR 三字段复位对齐（E-040）

- 实验 ID：E-040 / 日期：2026-12-21（UTC 构建时间戳 2026-12-22 00:00:00）/ 当前基线：Hadenix 4.4.147 @02656cbf2b9dfde4bbfc8fe584a02e25943d2144 + 补丁 0001..0015
- 主假设（H-051）：E-039 候选的 `stk_als_delay_store` 与 stock 12117 的两处行为差异（实际下限 60 ms 而非 110 ms、缺少 FIR 三字段清零）来自 Nubia 源默认值/未移植代码，而不是 Qin 目标实现；以补丁 0015 单变量将下限改为 110,000,000 ns 并在 store 中清 `fir.sum/number/idx`，即可在不改变配置和符号集的前提下对齐 stock 的功能语义。
- 可证伪条件：补丁 0015 不能在 clean-e040 应用或构建；resolved config 与 E-039 不同；反汇编仍出现 60 ms 立即数或缺少三个 FIR 零写；符号 name/type 集合发生非预期变化；或 FIR 三字段无法从 stock 反汇编映射到 `struct data_filter` 的 sum/number/idx。

## 对照组及已知状态
- 对照候选：E-039（clean-e039 @02656cbf + 0001..0014，GCC 4.9）。其 delay_store 位于 `ffffff800863c2cc`、大小 0xec（236 B），阈值立即数 `0x39386ff/0x3938700`（59,999,999/60,000,000 ns），没有 FIR 三字段零写；resolved config 109,209 B sha256 `2289553f8fce06d43991354cfc52f92edcaa834bcf7ca402d3347d347447e0ff`。
- 行为 oracle：stock 12117 ELF（私有 `C:/Users/drq-b/dsh/qin2pro-local/work/e027/stock_12117_vmlinux.elf`，19,019,574 B sha256 `57468574644541896b15fcc73a68d62dd04a4ff62a4ac2160eb44cc393a6b2e3`）的 `stk_als_delay_store` 位于 `ffffff8008624574`、大小 0x100（256 B）；阈值 `0x68e777f/0x68e7780`（109,999,999/110,000,000 ns），mutex 锁内无条件写 `[x19,#636]`、`[x19,#640]`、`[x19,#632]` 为零。
- stock `stk3x3x_get_als_reading`（`ffffff80086281bc..8340`，见 `logs/E-040/stock_stk3x3x_get_als_reading.dis`）在 `0x86282bc..8330` 读写 `[x21,#632/#636/#640]`，与候选源码 `stk_data->fir.sum/number/idx` 逻辑对应：+632=sum、+636=number、+640=idx。
- E-039 的 `struct data_filter` 定义（`drivers/input/misc/stk3x3x/stk3x3x_main.c:347-352`）：`u16 raw[MAX_FIR_LEN]` (64 B) 后依次 `int sum`、`int number`、`int idx`，源码使用点 `:1727-1738`；`fir` 成员在 `:428-431`。

## 唯一因果变量
- 只新增补丁 `kernel/patches/0015-align-stk-delay-and-fir-reset.patch`（22 行 / 717 B / LF-only 0 CRLF / sha256 `71c193404993e1136ee3ebe464357def9f29feca9fd6b7d7d661ef13c361a2ff`），仅改 `drivers/input/misc/stk3x3x/stk3x3x_main.c` 两处：
  1. `:207` `#define MIN_ALS_POLL_DELAY_NS 60000000` → `110000000`；
  2. `stk_als_delay_store`（`:2370-2392`）中在更新 `als_poll_delay` 后、`mutex_unlock` 前新增 `stk_data->fir.sum = 0; stk_data->fir.number = 0; stk_data->fir.idx = 0;`（`:2387-2389`）。
- 其余组件保持与 E-039 相同：`qin2pro_fts_v22_defconfig`、补丁 0001..0014、工具链、编译参数、模块集合、DTS/DTB 均未改。

## 构建环境、命令、退出码
- VM：los-b1（johnsmith gcloud / project cloud-engine-4999），经 `cloud-idle/project-build.sh --project qin2pro` 执行；项目根 `/home/drq-b/projects/qin2pro`。
- 树：`clean-e040` 为从 Hadenix `02656cbf2b9dfde4bbfc8fe584a02e25943d2144` 新建的 detached worktree，顺序 apply 0001..0003（patches-e013）+ 0004（E-017）+ 0005..0007（E-025）+ 0008（E-028）+ 0009（E-029）+ 0010（E-032）+ 0011（E-034）+ 0012（E-036）+ 0013（E-038）+ 0014（E-039）+ 0015（E-040），全部 APPLIED。
- 工具链：`$PROJECT_ROOT/toolchain/aarch64-linux-android-4.9`（GCC 4.9.x 20150123 prerelease）；`ARCH=arm64`、`CROSS_COMPILE=...aarch64-linux-android-`、`LOCALVERSION=`、`KBUILD_BUILD_TIMESTAMP='2026-12-22 00:00:00 UTC'`、`KBUILD_BUILD_USER=builder`、`KBUILD_BUILD_HOST=qin2pro-build`、`KBUILD_BUILD_VERSION=1`。
- 脚本：`logs/E-040/e040_build.sh`（4,975 B sha256 `c1778161a9afbf6c4234846d035002b697bc341a0e3a718ae246f03dc24f7fa2`）；在 VM 上以 `bash` 执行（首次误用 `sh` 触发 dash `Illegal option -o pipefail`，改用 `bash` 后完成）。
- 命令：`make O=$PROJECT_OUT/e040-stk qin2pro_fts_v22_defconfig`、`make O=... olddefconfig`、`make O=... -j$(nproc) Image modules`。
- 结果：`BUILD_RC=0 WARNINGS=0 ERRORS=0`；kernel release `4.4.147`；最终 build.log 120,254 B sha256 `97f03b43cb1009dc80e11412793ea9450bcbf59b9dad2592a8f4899e1ae5dafd`；配置 warning 0。

## 产物与哈希（大二进制留 VM，文本证据入库）
| 产物 | 大小 (B) | SHA-256 |
|---|---:|---|
| Image | 17,354,848 | `1f251c182d009b3c093087185554ef00569e9fa53dfb8d2ee7514d77c82abd15` |
| Image.gz | 7,020,952 | `35021eef5d8ed7c3fdcaa7749731f31965bf166c77434e0921d575658d05e8f5` |
| vmlinux | 193,159,864 | `6ebc352ae9f16ca83b5bb9278ea568237b36c09cd87d7e863bb6aba2b4ad7b96` |
| vmlinux.nm (96,060 行) | 4,060,810 | `898348fada7b61fc9a7c286db33407aa5d2226838c055ab5a4806e7a4d56e7df` |
| leds-sprd-bltc-rgb.ko | 266,344 | `d9ff63aebf37daf16d3a8edddd66c110a78dbec87b062718d02ae9512b81977b` |
| sprd_vibrator.ko | 234,272 | `80818b18bbe457a277109871663f685ad778c97affe1f62b10583f895e0eca7d` |
| resolved.config | 109,209 | `2289553f8fce06d43991354cfc52f92edcaa834bcf7ca402d3347d347447e0ff` |

- resolved.config 与 E-039 的 diff 为 0 字节；`CONFIG_INPUT_STK3X3X=y` 仍在第 1620 行；`CONFIG_STK3310` 仍 n。
- 模块 vermagic：`4.4.147 SMP preempt mod_unload modversions aarch64`。
- 大产物留 VM `/home/drq-b/projects/qin2pro/out/E-040/` 与 `/home/drq-b/projects/qin2pro/out/e040-stk/`。

## 预期结果
- 补丁 0015 应用后 delay_store 的阈值立即数应从 E-039 的 60,000,000 ns 变为 stock 的 110,000,000 ns；
- delay_store 中应出现三个 FIR int 的零写；stock 与候选的字段偏移差应能由结构体布局差解释；
- delay_show 的互斥锁/读取/scnprintf/解锁序列应保持不变；
- 配置与符号 name/type 集合不应变化，符号地址可因代码增长发生布局平移；
- 构建 0 warning / 0 error，release 4.4.147。

## 实际观察（静态/反汇编）
- E-039 delay_store：`ffffff800863c2cc`，size 0xec（236 B，下一符号 stk_send_store `ffffff800863c3b8`）；无 FIR 零写；阈值 `0x39386ff/0x3938700`。
- E-040 delay_store：`ffffff800863c2cc`，size 0xf8（248 B，下一符号 stk_send_store `ffffff800863c3c4`）；阈值立即数 `0x68e777f/0x68e7780`，与 stock 一致；出现 `str wzr,[x19,#792/#796/#800]` 三条零写。
- 映射核对：stock `+632/+636/+640`（sum/number/idx）对应 E-040 候选 `+792/+796/+800`，统一加 160；struct 布局上候选 `als_poll_delay` 在 +408（stock +384）、`io_lock` 在 +0x68（stock +0x58），偏移差与 `struct data_filter` 字段映射一致。
- E-040 delay_show 位于 `ffffff800863bf88..bfe4`，23 条指令，与 stock `ffffff8008624674..46d0` 同为 23 条；锁、读、scnprintf、解锁序列相同，仅结构体偏移/格式串重定位地址不同。
- 符号表：`vmlinux.nm` 96,060 行/4,060,810 B，name/type 集合相对 E-039 added 0/removed 0；12,812 个唯一 type+name 符号地址变化（delay_store 增加 12 B 后的布局平移，例如 stk_send_store `ffffff800863c3b8`→`ffffff800863c3c4`）。
- 残余差异：stock delay_store 含 2 次 printk 调用（`kstrtoull` 失败路径 + clamp 路径日志），E-040 仅 1 次 dev_err（`kstrtoull` 失败路径），clamp 路径无日志；stock 函数 256 B vs E-040 248 B。候选 clamp 条件 `value <= MIN-1`（<=109,999,999 → 110,000,000）与 stock `b.ls` 分支语义一致。
- `scripts/stk_delay_check.py`（2,646 B sha256 `b0d3ca838198303ccccabb59e55ac9994a560d1375e91d759e9d84237511de3c`）对 stock/E-040 反汇编输出 `STATIC_CHECK_PASS`（阈值/FIR 偏移/调用集合与残余日志计数）。

## 结论
- **PASS（构建/静态/反汇编）**：patch 0015 clean apply，GCC 4.9 构建 0 warning/0 error，release 4.4.147，配置与 E-039 完全一致，delay_store 的阈值与 FIR 三字段清零已在机器码层面对齐 stock 功能语义；delay_show 序列保持一致。
- **runtime NOT_TESTED**：未加载模块、未运行/启动、未在设备上 probe、未测 ALS/PS 数据、IRQ、delay_store 的实际运行效果、suspend-resume；未重封 boot、未连接/写/刷写/重启设备。
- **非全行为等价**：Nubia+ASUS+stock 反汇编重建的 STK 驱动仍有其他差异（如额外符号、misc/sysfs 细节、struct 布局不同、delay_store 日志路径）；本实验只验证单变量行为对齐。

## 替代解释 / 局限
- stock 的两个 printk 与候选 dev_err/无 clamp 日志可能影响日志文本输出，但不影响阈值与复位功能；若审计要求日志一致，需另行按字符串/调用约定重建。
- FIR 偏移映射来自 stock `get_als_reading`/`delay_store` 反汇编与候选 `data_filter` 定义；实际运行时 FIR 清零对 ALS 读数的影响未验证。
- 偏移差 (+160) 也受整个 `stk3x3x_data` 结构体其它字段布局影响，本实验只确认该差在所有引用字段上一致，不宣称整个 struct 布局等价。
- 构建以 `bash` 执行；VM 的 `/bin/sh` 为 dash，不支持`set -o pipefail`（构建脚本需保留 bash 调用）。

## 回退结果
- 回退方法：从 clean 基线补丁序列中移除 0015（或 `git apply -R kernel/patches/0015-align-stk-delay-and-fir-reset.patch`），即回到 E-039 行为（60 ms 下限、无 FIR 复位）。
- 未涉及设备分区，无需设备回退；无刷写/重启。

## 下一步
- E-041：继续核对剩余 base-absent 34 个符号（F2FS6/HEADSET4/I2C1/MIR3DA15/STK1/UNCLASSIFIED5/VMA2）或 P3 恢复链；P3 方案 B 仍等待用户 m04849 要求的 recovery→Android 重启循环确认与操作窗口。
