# NOTES-093 — 构建可重复性实测（determinism gate）

实验 ID：E-093
日期：2026-12-24（Round 79，21:14–21:55 UTC+0800）
当前 commit：5aa7f24（本轮只新增文档；构建在 VM los-b1 上完成，本地未改内核）

## 主假设及可证伪条件
假设：在同一源码 commit、同一组补丁/内联编辑、同一 defconfig、同一工具链、同一 KBUILD_BUILD_TIMESTAMP 下重复构建，得到的 Image 逐字节相同（可复现构建）。
可证伪条件：任一差异字节出现在代码段/数据段，或差异不止 __FILE__ 路径与 build-id 元数据。

## 对照组及已知状态
- E-090（历史构建，2026-12-24 20:39 记录）：Image `792c2693…`，worktree 路径 src-e090，时间戳 2026-12-24 20:00:00 UTC。
- E-093：同输入、worktree 路径 src-e093 → Image `e13d341c…`。
- E-093B：同输入、worktree 路径改回 src-e090 → Image `722d3ec4…`。
三次 resolved.config 均 `affb55c4…`、kernel-release 均 `9dc2bc9a…`、两个 patch 均 `f74b293d…`/`a7b103f4…`、0 warning/0 error。

## 唯一因果变量 / 组件哈希
- 变量 1：worktree 绝对路径（src-e093 vs src-e090）。
- 变量 2（隐含）：链接期 build-id note。
- 恒定项：commit 02656cbf…、defconfig 2c37de91…、工具链 gcc 4.9.x 20150123、KBUILD_BUILD_* 全固定。

## 预期结果
若完全可复现，E-093/E-093B 的 Image sha256 都应等于 `792c2693…`。

## 实际观察
- 不等：E-093 `e13d341c…`、E-093B `722d3ec4…`。
- 分块定位：E-093 vs E-090 仅 3 个 1 MiB 块不同（10/11/12 MiB 段），区间内共 70 字节、43 个 run，全部是 `/home/drq-b/projects/qin2pro/src-e090/...` ↔ `src-e093/...` 的 __FILE__ 字符串（WARN/BUG/panic 用）。
- E-093B vs E-090 仅 1 个 1 MiB 块（12 MiB）不同，块内差异恰好 20 字节、单 run，位于 `.note.gnu.build-id`（`GNU\0` + 20 字节 SHA1）。除此之外 17.3 MB 逐字节相同。
- 首次 E-093 构建失败：`objcopy ... No space left on device`（VM / 194G 用满、仅剩 15M）；清理旧 out-e046..e090、out-e072-stockcfg 与 src-e089/e090 worktree 后释放 28 GB，重跑成功。

## 结论：INCONCLUSIVE（等价可复现，非逐字节可复现）
- 代码/数据/配置完全可复现；差异仅为绝对路径字符串与 20 字节 build-id 元数据。
- 距离 bit-for-bit 只差归一化（统一路径 + 固定/关闭 build-id），列为 H-094 待验证；本轮不改链接参数以免引入未验证变量。

## 替代解释 / 局限
- 未做第三次重复；未比对 vmlinux 本身（.debug_*/符号表），故 build-id 差异的中间来源未定位。
- VM 旧构建产物已清理（out-e090 等删除），本地仅保留 E-090 Image（`792c2693…`）作为对照基准。

## 回退结果
无刷写、无设备操作；设备仍 `qin2pro offline`。VM 侧新增 out-e093/out-e093b（临时，可删）。

## 下一步
1) 若需 bit-for-bit：在统一 worktree 路径下加 `--build-id=none`（或 `-Wl,--build-id=none`）重编一次验证（H-094）。
2) 把“构建前 df -h + 清理旧 out-*”写入 VM 操作清单（LANDMINES），并把 defconfig 固化到 `$ROOT/keep/`。
3) 设备恢复后仍按 E-092 runbook 继续 suspend 定位（优先级高于 build-id 归一化）。
