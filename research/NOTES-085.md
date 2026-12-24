# NOTES-085 — E-085 GPU/指纹/ALS-PS 厂商模块与公开源码只读盘点（离线）

- 实验 ID / 日期 / 当前 commit：E-085 / 2026-12-24（Round 68）/ 基线 `9a892b786aaecb5e90c189560d8f1430544ed8f6`（提交后见 git log）
- 主假设及可证伪条件：P4 剩余子系统（GPU/指纹/ALS-PS）盘点；若原厂依赖 /vendor 预编译模块（pvrsrvkm.ko、microarray_fp.ko、tcs3430.ko）且 E-056 树无对应源码，则恢复路线需先 ABI 核对（stock #2 CRC 存在性 + E-056 Module.symvers 比对）再决定自建/移植/反汇编；若能在公开源码找到与 4.4.147 同代驱动则改走源码构建。
- 对照组及已知状态：设备仍 `qin2pro offline`（transport_id:1725 @12:17 UTC+0800），fastboot 空；分区未变（E-056 recovery `bd31e489…`、boot `e0a0a46c…`、vbmeta `b8e0bf43…`）；E-070 已验证 WCN 三 vendor 模块对 E-056 存在 CRC mismatch（82/164、40/70、24/55）。
- 唯一因果变量 / 其余组件是否哈希相同：纯只读盘点与公开检索，未改内核源码/未构建/未刷写/未加载模块/未重启/未发声。
- 原厂/实验镜像 SHA-256 与大小：本轮无新镜像产物。
- 构建环境、命令、退出码：无构建；GitHub API 通过临时 python 脚本（qin2pro-local/work/gh_search_e085*.py）+ curl 代理（127.0.0.1:7897/10808）。
- 操作与真实设备身份/分区（脱敏）：仅 `adb devices -l`（offline）与 `fastboot devices`（空）检查。
- 预期结果：明确 GPU/指纹/ALS 三者的模块/固件/DT/配置/源码现状与下一步取证路径。
- 实际观察与完整日志链接：`research/evidence/2026-12-24/e085_gpu_fp_als_inventory.txt` 第 1-6 节。
- 结论：PASS（只读盘点）/ 功能 NOT_TESTED
- 替代解释 / 局限：三模块本体不在本地，未做 vermagic/CRC/符号静态核对；runtime DT 中 fingerprint/tcs3430 status=disabled 而原厂 Android 9 已加载，使能机制 UNKNOWN；公开 rogue 源为 4.14/5.x 代，与 4.4.147 兼容性未验证。
- 回退结果：无设备改动，无需回退。
- 下一步：设备恢复后先完成 clean E-056 platform/noirq A/B（H-086）与 E-079 BT/FM，再从 /tmp/vendor 只读拉取 pvrsrvkm.ko/microarray_fp.ko/tcs3430.ko 到本地私有目录，用 `qin2pro-local/work/check_ko_crc.py` 与 `crc_presence.py` 对照 E-056 Module.symvers 和 stock #2 Image；随后评估源码路线（microarray_fp 有 4.14 MTK 源可参考；rogue 4.14 rgx_sprd 移植成本高；tcs3430 无公开 C 驱动源）。
