# NOTES-089 — E-089 quiet-saudio 诊断 recovery 构建（E-074 platform 挂死 pstore 取证准备）

实验 ID：E-089（离线准备，NOT_FLASHED）｜日期：2026-12-24 18:30–19:12 UTC+0800｜仓库基线 commit：ba56bbb7dad5482cadfa3504cfbf85cbc1aadb3d

## 主假设及可证伪条件
- 主假设（H-091）：E-074 `pm_test platform` 挂死后，E-056 内核的 32 KB ramoops console 环会在约 74 s 内被 saudio/sblock 的 1 Hz `pr_err` 刷屏覆盖；把 3 处刷屏日志降为 `pr_debug`（no-op）并沿用 `loglevel=0 no_console_suspend initcall_debug` cmdline 的诊断 recovery，可在用户延迟长按重启后仍保留最后一条 PM `calling <dev>+` 行，从而由 `scripts/e083_parse_pm_pstore.py` 定位挂点设备。
- 可证伪条件：挂死后重启，E-089 的 `/sys/fs/pstore/console-ramoops*` 中仍无 PM calling/returned 行（说明日志被其它源覆盖或 pm_print_times 未生效），或 marker 出现 RETURNED（说明挂点在 resume 之后而非 noirq 阻塞）。

## 对照组及已知状态
- 对照：E-056 signed recovery `bd31e489b3341414989464c9985c6280ba0c36f8cb4e62ee32456cb642b5f65f`（E-056 Image `249b9929…`、ramdisk `aa93ef94…`、dtbo `67523e7b…`，4.4.147 #1 2026-12-23 06:00:00 UTC）。
- 设备自 Round 52（E-074 platform 测试）后一直 `qin2pro offline`（末次 transport_id 6116 @18:27），未重启；分区哈希未再核对（离线）。

## 唯一因果变量 / 其余组件是否哈希相同
- 相对 E-056：kernel 重建（源码仅 4 处日志宏改动，见 quiet-saudio.patch，1,886 B sha256 `f74b293d7a3d3cd30f8349e32bbe16bba738fa9c455b0a4a828538649c3b7331`）；cmdline 追加 `loglevel=0 no_console_suspend initcall_debug`。
- ramdisk `aa93ef94d0d2f522b8faafb9203513068366c7e7ded3672c7eac83f8b1bc3b4a` 与 recovery_dtbo `67523e7baa3a6f5a1ccacb52f8844c3c339fd46d83b37909a28ddad19fb155af` 与 E-056 哈希相同；resolved.config sha256 `affb55c49f262b6062b531710e3bc3deb03c5d0dc230e2aaf67e4ebe5ef887e9` 与 E-056 完全相同（config_vs_e056.diff 0 B）。
- 源码改动：`saudio.c:479` ETRACE→pr_debug；`saudio.c:1250`、`saudio.c:1290` pr_err→pr_debug；`sblock.c:770`（sblock_receive）pr_err→pr_debug。`# CONFIG_DYNAMIC_DEBUG is not set`（E-056 resolved.config:3737）且文件无 DEBUG → pr_debug = no_printk（`include/linux/printk.h:284-292`）。

## 原厂/实验镜像 SHA-256 与大小
- E-089 Image：17,306,720 B sha256 `9207c36cba831b4e6eeca8d639859d8aefab7b263d552afd75a443b5df774be5`；Image.gz 6,999,355 B sha256 `752a3c80951b2633176402a5f4fea531752267b4b4563718d8f8e77c6bdb2380`。
- E-089 unsigned diag-unsigned.img 41,943,040 B sha256 `cdb75f022e858b109c5dcde11325c3773cdc4ce8f769060c332517c44c22a1ab`；payload 31,225,856 B sha256 `0e0794024034eace510a77f156fd36664550801882661e4089a1f15847776652`。
- E-089 signed diag-recovery-signed.img 41,943,040 B sha256 `dcebd70555bfafb02250eb13985cd548d7261395c3bd882a275dd54818e17ad4`（同 sign.pem、salt `792b4a01…`、`avbtool 1.1.0`，verify_image RC=0）。

## 构建环境、命令、退出码
- VM los-b1，`cloud-idle/project-build.sh --project qin2pro`（wrapper `qin2pro-local/work/e089_vm_build.sh`，`CLOUD_IDLE_NO_GC_PROXY=1`，`PREWARM_SKIP_AOSP=1`）。
- worktree @02656cbf + 11 个 E-056 补丁（aw87339 0002-0004、fts v2_2 0005-0010、battery 0017-0018）+ quiet-saudio.patch；defconfig 复制 E-056 `qin2pro_touch_audio_led_vib_defconfig`；KBUILD_BUILD_TIMESTAMP='2026-12-24 18:00:00 UTC'、USER=builder、HOST=qin2pro-build、VERSION=1。
- BUILD_RC=0，WARNINGS=0 ERRORS=0；版本串 `Linux version 4.4.147 (builder@qin2pro-build) (gcc version 4.9.x 20150123 (prerelease) (GCC) ) #1 SMP PREEMPT 2026-12-24 18:00:00 UTC`。
- 首次构建（18:46–18:51）因 python 断言（old2 实际出现 2 次）补丁为空（sha e3b0c442…），Image `f8ebbe06…`；修正断言并加 `[ $? -eq 0 ] || exit 1` 后 18:53–18:58 重建成功。
- 二进制字符串核对：`saudio_wait_monitor_cmd error` E-056 1→E-089 0；`sblock_receive dst` 1→0；`saudio.c:saudio_snd_notify_mdem_clear out` 1→1；`sblock-%d-%d not ready` 仍 3（其它 sblock_* 函数共用字面量，非 saudio 路径）。
- 打包/签名：`pack_bootimg_qin_full.py --template qin2pro-local/E-056/recovery/recovery-qin2pro-e056-signed.img --kernel qin2pro-local/E-089/build/Image --append-cmdline 'loglevel=0 no_console_suspend initcall_debug' --out qin2pro-local/E-089/recovery/diag-unsigned.img`；`avbtool add_hash_footer --partition_size 41943040 --partition_name recovery --algorithm SHA256_RSA4096 --key qin2pro-local/keys/sign.pem --rollback_index 0 --flags 0 --salt 792b4a012f9b1a7f2b94791ee5cfbacf36eb26c65cd69bb9eb8df7a04ca05164 --internal_release_string 'avbtool 1.1.0'`；verify_image RC=0。
- cmdline：`console=ttyS1,115200n8 buildvariant=user buildvariant=eng` → `... eng loglevel=0 no_console_suspend initcall_debug`；header 差异仅 121..165（45 B）与 boot id 576..595。

## 操作与真实设备身份/分区（脱敏）
- 本轮未操作设备、未刷写、未重启、未构建于设备；设备 `qin2pro offline`。
- 已知分区哈希（未变）：recovery `bd31e489…`、boot `e0a0a46c…`、vbmeta `b8e0bf43…`。

## 预期结果
- 设备恢复后若 clean E-056 platform 再次挂死且 pstore 无 PM 行，刷 E-089 后重跑 `scripts/e084_platform_diag_selfheal.sh`：挂死→长按电源→重启进入 recovery/Android→`capture-after-reboot-pstore.sh` 抓 pstore，`e083_parse_pm_pstore.py` 应给出最后未返回的 `calling <dev>+` 设备。

## 实际观察与完整日志链接
- 未运行（NOT_FLASHED）。离线证据：`research/evidence/2026-12-24/e089_quiet_saudio_diag_recovery.txt`（sha256 见 SHA256SUMS）、`e089_quiet-saudio.patch.txt`。
- 本地产物：`qin2pro-local/E-089/{build,recovery,logs}`。

## 结论: NOT_FLASHED（离线构建/签名/校验完成）
- 新增 C-159（saudio/sblock 刷屏速率与 kthread_stop 危险）、C-160（E-089 构建与镜像哈希）；H-091。

## 替代解释 / 局限
- saudio 线程的 1 Hz 刷屏在 `console_suspend=0` 下仍会写 ramoops console，E-089 已将其降为 no-op；但其它驱动（WCN、sblock 其它函数）若也有周期日志仍可能覆盖 32 KB 环。
- 进入 recovery 的按键组合未验证；若挂死后正常启动 Android，其启动日志仍可能覆盖 ramoops console（cmdline loglevel=0 可降低此风险）。
- 禁止 sysfs unbind saudio（snd_saudio_remove 的 kthread_stop 永不返回）。

## 回退结果
- 无需回退（未刷写）。如已刷 E-089，可按方案 B 用同 sign.pem 重签的 E-056 signed recovery 直接 `fastboot flash recovery` 回退，无需重刷 vbmeta。

## 下一步
- 设备恢复（用户长按电源约 10 s）→ `scripts/capture-after-reboot-pstore.sh` + `e083_parse_pm_pstore.py`；若 pstore 已覆盖，则刷 E-089（`dcebd705…`）做一次带诊断的 platform 测试。
