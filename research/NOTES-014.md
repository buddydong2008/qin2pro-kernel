# NOTES-014 — E-014 跨 O 目录 build-id 单变量实验

## 实验 ID / 日期 / 当前 commit
- 实验 ID：E-014；日期：2026-12-19（构建 12:40:45Z，详细比较 12:54:12Z）。
- 当前 commit：项目仓库 HEAD `7eaf45ebed4ddf00bbf57aa0d5d9ad58524b1196`（E-013 收尾）；构建源树为 VM `clean-e013`（Hadenix 4.4.147 `02656cbf` + 0001/0002/LF-only 0003，与 E-013 相同）。
- 阶段：P2 可重复构建（仅构建/静态；无实机操作）。

## 主假设及可证伪条件
- H-025：E-013 跨 O 目录 Image 的 20 B 差异来自 GNU build-id note；在保持源码/配置/工具链/固定构建环境不变时，仅向 make 命令行传 `LDFLAGS_BUILD_ID=` 即可使两个独立 O 目录的 Image 与 Image.gz 逐字节一致；vmlinux/模块仍可能因调试信息中的 O 目录路径不同而不同，strip-debug 后应一致。
- 可证伪条件：若 `LDFLAGS_BUILD_ID=` 后跨 O Image 仍不同，或 readelf 仍显示 Build ID，或 strip-debug 后 vmlinux/模块仍不同，则假设不成立/不完整。

## 对照组及已知状态
- 对照：E-013 同一 clean-e013 源树的默认构建（未传 LDFLAGS_BUILD_ID）：跨 O `out/e013-clean-1` 与 `out/e013-clean-2` 的 Image 仅 20 B build-id 不同（E-013 NOTES-013/C-050）；同 O 路径两轮逐字节一致。
- 已有静态事实：kernel `Makefile:855-859` 将 LDFLAGS_BUILD_ID（cc-ldoption -Wl,--build-id）加入 KBUILD_LDFLAGS_MODULE 与 LDFLAGS_vmlinux；`arch/arm64/Makefile:15` 的 OBJCOPYFLAGS 删除 `.note`/`.note.gnu.build-id`/`.comment`；`include/asm-generic/vmlinux.lds.h:656-661` 将 `*(.note.*)` 收进输出节 `.notes`。
- 已知：E-013 跨 O 构建两目录均 RC=0、0 warning/error、resolved config 相同；本实验未改源码。

## 唯一因果变量 / 其余组件是否哈希相同
- 唯一变量：make 命令行加入 `LDFLAGS_BUILD_ID=`（禁用在 vmlinux/模块链接时探测到的 --build-id）；两个全新空 O 目录 `out/e014-bid-1`、`out/e014-bid-2` 并行对照（相互独立）。
- 其余：同一 `clean-e013` 源树（未改动）、同一 `qin2pro_aw87339_defconfig` + olddefconfig、同一 GCC 4.9 工具链、同一固定 KBUILD_BUILD_TIMESTAMP/USER/HOST/VERSION、同一 `LOCALVERSION=`、同一 `-j8` 与 `gzip -n -9`。
- 未对 clean-e013 树做哈希快照（E-013 已验证 clean replay T3=T2 且构建日志在 logs/E-013/）；本实验不修改该树。

## 环境、命令、退出码与产物哈希
- 环境：VM los-b1（johnsmith gcloud、项目 cloud-engine-4999，经 `cloud-idle/project-build.sh --project qin2pro`）；HOST=los-b1；DATE=2026-12-19T12:40:45Z；GCC=real-aarch64-linux-android-gcc (GCC) 4.9.x 20150123 (prerelease)；MAKE=GNU Make 4.3。
- 每目录命令（脚本 `logs/E-014/e014_build_remote.sh`）：
  `make -C $SRC O=$O LDFLAGS_BUILD_ID= qin2pro_aw87339_defconfig`；`make -C $SRC O=$O LDFLAGS_BUILD_ID= olddefconfig`；
  `make -C $SRC O=$O LDFLAGS_BUILD_ID= LOCALVERSION= -j8 Image modules`；`gzip -n -9 -c $O/arch/arm64/boot/Image > $OUT/E-014/Image-N.gz`。
- 退出码/告警（两轮相同）：defconfig=0、olddefconfig=0、build=0、gzip=0；WARN=0、ERROR=0；外层 wrapper rc=0。
- Image（两目录一致）：17,304,800 B，sha256 `46e4ddbde788b086481ffcc698b6acf3b74f8422a1364cd6d702ce7622982920`；Image.gz：6,998,063 B，sha256 `4dd463a0c53fdc029997da179b5d16c8bbb53f51563931d48009919552d36b54`。
- vmlinux：191,815,040 B；build1 sha256 `4e26d862250bf350ea7c1f5f33c5074c051a632591def0c82ee67bf720d65be8`，build2 `6c2a2f2d7e1570e2c00bea831ad9cc89f72bd005e55735379ef2aca321708875`。
- 模块：leds-sprd-bltc-rgb.ko 266,112 B，build1 `858505b6…` / build2 `13ce2855…`；sprd_vibrator.ko 234,176 B，build1 `62b3e097…` / build2 `64d3fe2c…`。
- 跨 O cmp：Image RC=0（逐字节一致）、Image.gz RC=0；vmlinux RC=1。readelf -n vmlinux 的 "Build ID" 行数两目录均为 0。
- 详细对照：vmlinux 中 O 目录路径各 19 次、模块各 1 次（均位于调试信息）；`cmp -l` 差异字节 vmlinux 177,497、leds 模块 2。`.text/.rodata/.data/.init.text/.comment` 分节 sha256 两版相同；`.debug_info/.debug_str` 不同；strip-debug 后 vmlinux 两版同为 `6282ccb2b7b7ab7fedeaa7081954f36d8494e7bed7baae0d483212080c43193e`，leds 同为 `62924259…`，vibrator 同为 `e1b951be…`。
- 补充 Image note 区探测（远端，经 project-build）：e014-bid-1/2 的 Image 在 offset 12810880 起 64 B 均为 0x00；覆盖 E-013 20 B 差异区域（~12810896）；`readelf -S vmlinux | grep -E "\.notes|\.note"` 无匹配（rc=1 仅来自 grep）。

## 操作与真实设备身份/分区（脱敏）
- 本实验无实机操作：未连接/写入/重启设备，未加载模块；仅云端构建与本地/远端静态比对。

## 预期结果 / 实际观察 / 完整日志
- 预期：若 build-id 假设成立，Image 与 Image.gz 跨 O 一致；vmlinux/模块仍会含 O 路径调试信息差异，但 strip-debug 后一致。
- 实际：符合预期（见上）。
- 完整日志：`logs/E-014/wrapper.log`、`logs/E-014/detail.log`、`logs/E-014/inspect-sanitized.log`（去 NUL）、`logs/E-014/e014_build_remote.sh`；证据摘要 `research/evidence/2026-12-19/e014_build_summary.txt`、`e014_detailed_compare.txt`、`e014_image_note_region.txt`；私有目录 `qin2pro-local/E-014/` 与 VM `/home/drq-b/projects/qin2pro/out/E-014/`、`out/e014-bid-1/2`。

## 结论 / 替代解释 / 局限
- 结论：**PASS（构建/静态）**。`LDFLAGS_BUILD_ID=` 足以消除跨 O 目录 Image/Image.gz 的 20 B 差异并使 vmlinux 无 Build ID note；跨 O 的 vmlinux/模块哈希差异由调试信息中的 O 路径导致，strip-debug 后内容一致。E-013 的根因判断（GNU build-id note）由本单变量实验支持。
- 替代解释：Linker/objcopy 其他输入差异未发现；由于仅更改该开关后 Image 字节一致且 Build ID 行消失，其他解释可能性低，但未逐字节反汇编核对所有链接器中间产物。
- 证据更正/局限：`detail.log` 中 `.notes` 行（357,948 B / 8bbb794c…）是 `objcopy --dump-section` 失败后的 `.init.text` 残留，不能作为 `.notes` 证据；有效证据为 readelf Build ID=0、分节/strip-debug 对比、路径计数、cmp 字节数与 Image note 区探测。`flags-*` 列表来自源码路径 grep，未作为链接器命令行证据。仅一组编译器/内核树/两个 O 目录；未改链接脚本；未验证运行时/签名/加载。

## 回退结果 / 下一步
- 回退：本实验不改源码/补丁/配置，仅 make 命令行变量与独立输出目录；删除 `out/e014-bid-1/2` 与 `out/E-014` 即完全回退，无仓库回退需求。
- 下一步：在后续可复现构建记录中可将 `LDFLAGS_BUILD_ID=` 作为固定构建参数以追求跨 O 路径可复现（是否纳入默认入口需在 P2 构建脚本文档中明确）；仍等待 P3 用户授权 A/B/C，不写入/不重启实机。
