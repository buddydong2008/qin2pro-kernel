# NOTES-034 — E-034: 启用 CONFIG_SPI_SPIDEV 单变量构建与符号补齐验证

## 实验 ID / 日期 / 当前 commit
- 实验 ID：E-034（在 E-032 树基础上，仅改变 `CONFIG_SPI_SPIDEV` 的单变量构建）。
- 日期：2026-12-21。
- 当前仓库 HEAD：`dc60c78cb4c63526bf1ae7526efe4a8a1401b268`（E-032 收尾）；基线源码树：`02656cbf2b9dfde4bbfc8fe584a02e25943d2144`。
- 补丁：`kernel/patches/0011-arm64-config-enable-spi-spidev.patch`（修正后 396 B，LF-only，0 CRLF，sha256 `1d221f0f51071180143c7652fe411078c500a7ec3feb2d2d035a341f060fbfd5`）。

## 主假设及可证伪条件
- H-045（新增，构建/静态）：E-032 对设备 built-in 缺失的 12 个 SPIDEV base-absent 文本符号，是因为基线 `CONFIG_SPI_SPIDEV` 未启用；仅将 `CONFIG_SPI_SPIDEV=y` 后应生成完整 `spidev` 驱动符号，且其他 config 不变、构建无新增 warning/error。
- 可证伪条件：若构建失败、出现新增 warning/error、resolved config 出现除 `SPI_SPIDEV` 之外的未解释变化、或 `spidev_*` 符号仍未补齐，则假设不成立。
- 预测：clean 树 @02656cbf + patch 0001..0011，GCC 4.9 构建通过；resolved config 仅 1 行变化；候选 `spidev_*` 文本符号完整（设备/stock 的符号族可由源码解释），missing 中 SPIDEV base-absent 组消失；`spidev` 运行时行为仍未验证。

## 对照组及已知状态
- 对照组 E-032：clean-e032 @Hadenix 02656cbf + patches 0001..0010，配置 `qin2pro_fts_v22_defconfig`（由 qin2pro_aw87339_defconfig 复制并改 `FTS_V2_2=y` / `FTS_V3=n`），GCC 4.9；`BUILD_RC=0`、`WARNINGS=0`、`ERRORS=0`。
- E-032 产物：Image 17,269,088 B sha256 `7c0c822235d1b2992052982e7540fd9520611c076a2de33195fa436b50ccf992`；`resolved.config` 109,171 B sha256 `281b6eabcd9acd4137d1b42531204bb48f13f251354f1e0b8da89921958be73e`；vmlinux 192,648,880 B sha256 `62b7ae4e65a4f1068fc62981ba3a651b31ac098da65ffaac06b6c0ee3d357fec`。
- E-032 对设备 built-in 文本符号缺 190（含 SPIDEV base-absent 12；见 E-033 静态对账）。

## 唯一因果变量 / 其余组件是否哈希相同
- 唯一因果变量：Kconfig 符号 `CONFIG_SPI_SPIDEV` 从 `# CONFIG_SPI_SPIDEV is not set` 改为 `CONFIG_SPI_SPIDEV=y`。
- 其余组件：同一基线 commit `02656cbf2b9dfde4bbfc8fe584a02e25943d2144`，同一 patch 0001..0010（逐一 `git apply` 成功），同一 `qin2pro_fts_v22_defconfig`（仅从 aw87339 defconfig 复制并作与 E-032 相同的 FTS 两行替换），同一 GCC 4.9 交叉工具链，同一固定 `KBUILD_BUILD_TIMESTAMP=2026-12-22 00:00:00 UTC` / `KBUILD_BUILD_USER=builder` / `KBUILD_BUILD_HOST=qin2pro-build` / `KBUILD_BUILD_VERSION=1` / `LOCALVERSION=` / `ARCH=arm64`。
- 构筑树为 clean-e034 独立 worktree；E-032 与 E-034 的源码差异仅为补丁 0011（另见 `logs/E-034/source-diff-stat.txt`，12 files changed，均为 0001..0011 累计变更，不是相对 E-032 的 diff；相对 E-032 源码差仅 defconfig 一行）。

## 原厂/实验镜像 SHA-256 与大小
- 原厂参照：stock 12117 boot/recovery 等见 E-005；stock 12117 ELF sha256 `57468574644541896b15fcc73a68d62dd04a4ff62a4ac2160eb44cc393a6b2e3`。
- E-034 候选（VM `/home/drq-b/projects/qin2pro/out/E-034/` 与 `out/e034-spidev/`；私有本机未整体保存大文件）：
  - `Image`：17,269,344 B，sha256 `9d6e0cc84ce0bd349db6a1e58d98215ef9328c2f2070daa63e6ce08d834177e4`。
  - `Image.gz`：6,986,179 B，sha256 `f444eb00db495ee533948b2e37666150ea52d933a8d49da9d75f12bfc2b78556`。
  - `vmlinux`：192,738,288 B，sha256 `a9b3eac8a303b216b2ec3299b9540a3584d6001586744f797b018a2abad18106`。
  - `vmlinux.nm`：4,047,509 B，sha256 `39afd67e4f0b28cac8da5ac302819084ab412de8e2a763d9e4e61048f22643cd`。
  - `resolved.config`：109,160 B，sha256 `9ac7f0b2e1ee745d9d0209154bc9e0fe0944d11c6d810020ab3bf65008f89751`。
  - `leds-sprd-bltc-rgb.ko`：266,352 B，sha256 `1e492c1317e8905a95bb93b270a0f67068ddda94265f2c1068a9a8ba9d77de16`；vermagic `4.4.147 SMP preempt mod_unload modversions aarch64`。
  - `sprd_vibrator.ko`：234,280 B，sha256 `dd1edaa35de638ca01cb4b464ee309dd4b142386ec4fc4f327f62caa26eef2b0`；vermagic `4.4.147 SMP preempt mod_unload modversions aarch64`。

## 构建环境、命令、退出码
- 云端：`los-b1`（账号 johnsmith，project cloud-engine-4999），`cloud-idle/project-build.sh --project qin2pro`；隔离目录 `/home/drq-b/projects/qin2pro/{src,out}`，clean worktree `clean-e034`。
- 工具链：LineageOS AOSP GCC 4.9（aarch64-linux-android-4.9），`ARCH=arm64`，`CROSS_COMPILE=$T/bin/aarch64-linux-android-`；`LOCALVERSION=`。
- 命令（`logs/E-034/e034_build.sh`）：`git worktree add --detach clean-e034 02656cbf...`；`git apply` 0001..0011；复制 `qin2pro_aw87339_defconfig` 到 `qin2pro_fts_v22_defconfig` 并 sed FTS 两行；`make O="$OUT" LOCALVERSION= qin2pro_fts_v22_defconfig`；`make O="$OUT" LOCALVERSION= olddefconfig`；`make O="$OUT" LOCALVERSION= -j$(nproc) Image modules`。
- 退出码：defconfig 0、olddefconfig 0、build 0；`BUILD_RC=0`，`WARNINGS=0`，`ERRORS=0`，kernel release `4.4.147`。
- 版本/记录：`logs/E-034/build.log`（119,868 B）、`logs/E-034/defconfig.log`（干净，无 override warning）、`logs/E-034/olddefconfig.log`、`logs/E-034/resolved.config`。
- 说明：首轮构建时旧版补丁把 `CONFIG_SPI_SPIDEV=y` 追加在 `# CONFIG_SPI_SPIDEV is not set` 后，`defconfig.log` 出现 `warning: override: reassigning to symbol SPI_SPIDEV`；已修正补丁 0011 为替换该行并重跑 clean 构建，最终 `defconfig.log` 无 warning，产物哈希与首轮一致。旧补丁哈希 `9a9ececd...` 已被修正补丁 `1d221f0f...` 取代。

## 操作与真实设备身份/分区（脱敏）
- 无实机操作；未连接/重启/刷写设备，未写任何分区。

## 预期结果
- resolved config 与 E-032 仅差 `CONFIG_SPI_SPIDEV=y` 1 行；`spidev_*` 文本符号出现（至少覆盖设备缺失的 12 个 base-absent 名称）；missing 中 SPIDEV 组消失，其他缺失组不变。

## 实际观察与完整日志链接
- 配置 diff（`logs/E-034/config_vs_e032.diff`）：仅 `@@ -1759,7 +1759,7 @@` 中 `-# CONFIG_SPI_SPIDEV is not set` → `+CONFIG_SPI_SPIDEV=y`；`defconfig` 行 1755 为 `CONFIG_SPI_SPIDEV=y`；resolved config 行 1762 为 `CONFIG_SPI_SPIDEV=y`。
- 符号（`logs/E-034/spidev-symbols.txt`）：`SPIDEV_TEXT_SYMBOLS=15`，地址：`spidev_compat_ioctl 0xffffff80085785d0`、`spidev_exit 0xffffff8008d0ce24`、`spidev_get_ioc_message.part.4 0xffffff8008577d3c`、`spidev_init 0xffffff8008ce5c88`、`spidev_ioctl 0xffffff8008578570`、`spidev_ioctl.part.5 0xffffff8008577de8`、`spidev_message 0xffffff80085779dc`、`spidev_open 0xffffff80085776b8`、`spidev_probe 0xffffff80085774f0`、`spidev_read 0xffffff800857878c`、`spidev_release 0xffffff8008573f58`/`0xffffff800857742c`、`spidev_remove 0xffffff800857737c`、`spidev_sync 0xffffff80085777e8`、`spidev_write 0xffffff8008577888`。
- 相对 E-032 nm 符号差（`logs/E-034/symbols_added_vs_e032.txt`、`symbols_removed_vs_e032.txt`）：`SYMBOLS_ADDED=27`、`SYMBOLS_REMOVED=0`；新增含 16 个 `t`（含 `__initcall_spidev_init6`）、11 个 `b/d/r` 数据符号。
- 用 E-033 同一脚本对 E-034 重新对账（`research/evidence/2026-12-21/e034_missing_reconcile.txt`）：candidate text unique 39,744（E-032 为 39,730）；device built-in missing 总数 190 → 180；clone-suffix-only 19 → 21（其中含新增 `spidev_get_ioc_message.part.4`/`spidev_ioctl.part.5` 与设备/stock 的 `.part.7`/`.part.8` 编号差异）；base-absent 171 → 159，SPIDEV 组消失；剩余 base-absent 分组：F2FS-heuristic 6、HEADSET 4、I2C 4、IR-heuristic 9、MIR3DA 56、NSA 4、STK 65、UNCLASSIFIED 9、VMA 2。
- Image 对比（E-032 vs E-034，`e034_image_diff_summary.txt`）：E-032 17,269,088 B，E-034 17,269,344 B（+256 B）；`cmp -l` 在旧镜像长度内报告 9,611,981 个字节位置不同，合并间隔 ≤64 的区间为 18,002 段，首差 offset 96，最后报告至旧文件末尾 17,269,088（`cmp: EOF on ...E-032/Image after byte 17269088`）。差异遍布文本/数据/地址重定位，不能把 Image 差异解释为单条指令修改；单变量是配置本身。
- 日志与校验：`logs/E-034/SHA256SUMS`（对本目录保存文件逐一校验）；`logs/E-034/README.md` 说明文件清单与过滤项。

## 结论
- **PASS（构建/静态）**：在 E-032 相同基线与补丁 0001..0010 上，仅启用 `CONFIG_SPI_SPIDEV=y` 可 clean 构建成功，0 warning/0 error，resolved config 仅 1 行变化；新增完整 `spidev` 文本符号，E-033 的 SPIDEV base-absent 12 项全部消除。H-045 CONFIRMED（构建/静态）。
- 未验证：`spidev` 驱动运行时 probe/传输；bootloader 接受 E-034 内核；触摸/音频/其他子系统；未重封 boot，未连接/写/刷写/重启设备；runtime NOT_TESTED。
- 矛盾仍未解：stock/设备 IKCONFIG 标 `CONFIG_SPI_SPIDEV` 未设置但二进制含 `spidev_*`（E-033），本实验证明基线源码可由该开关启用得到驱动，但不能证明 stock 的实际构建机制。

## 替代解释 / 局限
- 仅构建/静态/符号核对；Image 大范围二进制差异（因新增 spidev 导致代码/数据布局和地址变化）不能证明与 stock 行为等价；GCC 4.9 结果不代表其他工具链。
- `spidev` 是否在 Qin 2 Pro 上被设备树实例化（是否有 spidev 节点）尚未核对；启用 config 可能带来未预期运行时行为。
- 设备/stock 存在 14 条 spidev 行（含重复名与 part 后缀差异），候选符号的 part 编号不同不等价于逐指令相同；未对 `spidev_*` 做反汇编逐字节比较。

## 回退结果
- 仅仓库补丁与文档改动；无设备改动；移除 patch 0011 即回到 E-032 配置。

## 下一步
1. 对 E-034 的 `spidev_*` 符号/源码行为与 stock 做静态核验（可在后续实验）；确认设备树是否有 spidev 节点/实际需求。
2. 处理 E-033 剩余 159 base-absent：优先有基线源码的 F2FS/HEADSET/ION/CAM，及缺失源码的 IR/STK/MIR3DA/NSA/充电器 helper（先检索公开同 SoC 源码再决定移植）。
3. P3 实机恢复链/方案 B 写入窗口仍需用户确认（m04849：写入前先完成 recovery→Android 重启循环确认）。
