# NOTES-094 — GNU build-id 归一化验证（E-093 后续）

实验 ID：E-094
日期：2026-12-24（Round 80，22:06–22:15 UTC+0800）
当前 commit：26c5549（本轮只新增文档；未构建、未刷写）

## 主假设及可证伪条件
假设（承接 H-094）：E-093B 与 E-090 的差异仅是 20 字节 .note.gnu.build-id；把该 20 字节清零后两份 Image 的 sha256 相同。
可证伪条件：清零后两份 Image 的 sha256 仍不同（说明还有其它差异）；或重放 E-093B 块不能重建出 E-093B 的 hash。

## 对照组
- E-090：792c2693…（worktree src-e090）
- E-093B：722d3ec4…（同 worktree src-e090）
- 中间物：qin2pro-local/work/e093b_blk.bin（E-093B 的 12,582,912 起 1 MiB 块）

## 实际观察
- 把 E-090 的 [12,582,912,13,631,488) 块换成 e093b_blk.bin 后 sha256 = 722d3ec4… = E-093B → 两份 Image 差异恰为那 1 个块。
- 该块内唯一差异 20 字节在 12,827,280：ELF note `04 00…GNU\0` + SHA1（.note.gnu.build-id）。
- 两份 Image 均在 12,827,280 起清零 20 字节后的 sha256 同为 746e9581af02dd36ff2cf64ebce3208e818afe94d21ae23b6c1751d87171ad48。

## 结论：PASS（归一化可行，未重编）
- 统一 worktree 路径 + build-id 清零 → 两次独立构建的 Image 逐字节一致。
- 未做 `--build-id=none` 的实际重编（可选，H-094 保持 HYPOTHESIS→部分支持）。

## 下一步
- 可选用 `--build-id=none` 重编一次确认；优先级低于设备恢复后的 suspend 定位。

