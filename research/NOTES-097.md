# NOTES-097 — E-097 E-056 生产源逐字节可复现重建 + 最终候选签名（Round 83）

实验 ID / 日期 / 当前 commit: E-097 / 2026-12-25 00:15–00:40 UTC+0800 / 基线 @02656cbf + E-056 11 补丁（source.diff `572189e9…`）+ defconfig `2c37de91…`（仓库 main f2946cc）
主假设及可证伪条件: H-095 — 以 E-056 生产源（无诊断补丁）在同一 worktree 加 `LDFLAGS_BUILD_ID=` 两次构建，可得逐字节相同的最终候选 Image；反证＝两次 Image sha 不同 / warning / resolved.config 不一致。
对照组及已知状态: E-056 Image `249b9929…`（2026-12-23 06:00:00 UTC 构建，17,306,720 B）；E-095/E-095B 在 E-090 诊断源已证 bit-for-bit（`17b6ad94…`）。
唯一因果变量 / 其余组件是否哈希相同: 三次构建同一 src-e056 worktree（source.diff `572189e9…` = E-056 同值）、同一 defconfig（`2c37de91…`）、同一 gcc 4.9.x 与 KBUILD_BUILD_TIMESTAMP；仅 R2/R3 加 `LDFLAGS_BUILD_ID=`（R1 作默认为对照）。
原厂/实验镜像 SHA-256 与大小: R1 Image `998126d1…` / Image.gz `e5413331…`；R2=R3 Image `0cdfa3fb…` / Image.gz `feb81ff6…`（均 17,306,720 B）。
构建环境、命令、退出码: VM los-b1 /home/drq-b/projects/qin2pro，gcc 4.9.x toolchain；`make O=... LOCALVERSION= qin2pro_touch_audio_led_vib_defconfig` → olddefconfig → `make O=... LOCALVERSION= [LDFLAGS_BUILD_ID=] -j$(nproc) Image`；3 次均 BUILD_RC=0、WARNINGS=0、ERRORS=0；resolved.config 均 `affb55c4…`、kernel-release 均 `9dc2bc9a…`。
操作与真实设备身份/分区（脱敏）: 无设备操作（设备 `qin2pro offline`），未刷写/未重启。
预期结果: R2/R3 逐字节相同；R1 与 E-056 只差 build-id。
实际观察与完整日志链接: R2=R3（Image 与 Image.gz 0 差异）→ bit-for-bit PASS；R1 vs E-056 仅 1 处 20 字节 [12827280,12827300) 的 build-id；R1 vs R2 8 段 29 字节（note 区 + 12866224/15661856/16280134 同 E-095 同构）。证据 `research/evidence/2026-12-24/e097_production_source_repro.txt`；本地 `qin2pro-local/E-097/logs/E-097{,-R1,-R2,-R3}/`、`qin2pro-local/E-097/build/Image`。
结论: PASS
替代解释 / 局限: build-id 依赖构建路径，E-056 signed 的 `249b9929` Image 不能逐位再生成（只差 20 B build-id）；最终候选采用 `LDFLAGS_BUILD_ID=` 的 `0cdfa3fb`；尚未刷写/未做 runtime。
回退结果: 无设备改动。
下一步: 用 `recovery-qin2pro-e097-signed.img`（`56a63bd4…`）作为 P5 最终候选（待设备恢复后按授权决定是否刷写）；G4 交付四件文档；设备恢复后 platform/noirq A/B。
