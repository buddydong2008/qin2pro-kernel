# NOTES-095 — build-id 关闭后的逐字节可复现验证（E-095 / E-095B）

实验 ID：E-095（含 E-095B 复现）
日期：2026-12-24（Round 81，22:06–22:55 UTC+0800）
当前 commit：328b996（本轮只新增文档；构建在 VM los-b1，未刷写/未重启）

## 主假设及可证伪条件
假设（H-094）：同一 worktree 路径 + 关闭 GNU build-id（`LDFLAGS_BUILD_ID=`）后，两次独立构建的 Image 逐字节相同。
可证伪条件：两次构建 Image 仍有差异；或 `LDFLAGS_BUILD_ID=` 无效（仍带 build-id）。

## 对照组及已知状态
- E-090（带 build-id，src-e090）Image 792c2693…；E-093B（带 build-id，src-e090）722d3ec4…；两者仅差 20 字节 build-id（E-094）。
- E-095 / E-095B：同源码/同补丁/同 defconfig/同工具链/同时间戳，仅 make 命令行追加 `LDFLAGS_BUILD_ID=`。

## 实际观察
- E-095 Image 17b6ad94…、Image.gz 4a8f8df3…；E-095B Image 17b6ad94…、Image.gz 4a8f8df3…（两次构建输出目录不同，Image 逐字节相同）。
- 两次均 BUILD_RC=0、0 warning、0 error、CONFIG_DIFF_LINES=0，resolved.config affb55c4…，kernel-release 9dc2bc9a…，source.diff 3ebbd0d0…（=E-093B）。
- E-095 vs E-093B：29 字节差、4 run —— 36 字节 note 区清零（12,827,264..12,827,299）、3 处单字节（两处地址 -0x24、一处 section index 0x11→0x10）。

## 结论：PASS（bit-for-bit 可复现成立，H-094 CONFIRMED）

## 替代解释 / 局限
- 仅比 Image/Image.gz，未比 vmlinux；两次构建非多次统计。
- E-095 布局与 E-056/E-090 略不同（因缺 build-id 节），仅作可复现性验证，非上机镜像（未签名）。

## 回退结果
无设备操作；VM 新增 out-e095、out-e095b（临时，可删）。

## 下一步
1) 设备恢复后继续 suspend 定位（capture→clean E-056 platform A/B→E-090/E-059）。
2) P5 交付说明里写清两种复现口径（规范化哈希 / LDFLAGS_BUILD_ID=）。
