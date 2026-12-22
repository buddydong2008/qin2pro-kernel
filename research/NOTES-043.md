# NOTES-043 — E-043：E-039 自研内核 + E-042 TWRP ramdisk 的最小启动尝试

## 实验 ID / 日期 / 当前 commit
- 实验 ID：E-043（2026-12-22，UTC 05:31–05:38）。
- 项目仓库起点 HEAD：`fcc362b`（E-042 文档/README 更新，main）。
- 设备：Qin 2 Pro，recovery=/dev/block/mmcblk0p3，vbmeta=/dev/block/mmcblk0p34，boot 未写。

## 主假设及可证伪条件
H-054：把 E-039 自研 4.4.147 内核替换进 E-042 TWRP recovery（ramdisk/DTBO/vbmeta 保持不变），设备应能启动到 TWRP 并通过 USB ADB 提供 shell；可证伪条件为刷入后设备无 USB 枚举、无 ADB、无 fastboot，或启动后 `uname -r` 不显示自研内核构建标记。

## 对照组及已知状态
- 对照：E-042 signed recovery（kernel `d33c86fa…`，TWRP 3.5.0_9-20210125）可启动，且自动 USB ADB 持久化；刷前 recovery 分区哈希 `be7c24f3…`，boot `e0a0a46c…`，vbmeta `b8e0bf43…`。
- 刷前设备在 TWRP，ADB 在线，`uname -r`=4.4.147；Android 侧可正常启动（GSI，`adb devices` 为 device）。

## 唯一因果变量 / 其余组件是否哈希相同
- 唯一变量：recovery 内核由 TWRP 预编译内核（17,357,464 B，sha `d33c86fad5cb1f025fdbd3a120adc5abf1227aac5779666c068f6d8542b761d4`）替换为 E-039 自研 Image（17,354,848 B，sha `5b46a1f80bb899903df2cf4d0ca0fba127c68e1dd707aad873dfa71ca19361c4`）。
- 其余保持：ramdisk sha `aa93ef94d0d2f522b8faafb9203513068366c7e7ded3672c7eac83f8b1bc3b4a`（与 E-042 相同）；recovery_dtbo sha `67523e7baa3a6f5a1ccacb52f8844c3c339fd46d83b37909a28ddad19fb155af`（与 E-042 相同）；vbmeta 未写，保持 `b8e0bf43…`。
- 打包脚本 `scripts/pack_bootimg_qin_full.py` 以 E-042 signed 为 template；因内核尺寸变化，ramdisk_off 由 17,360,896 变为 17,358,848，recovery_dtbo_offset 由 31,270,912 变为 31,268,864；header id 更新为 `c39de6d9…`。

## 原厂/实验镜像 SHA-256 与大小
- E-043 signed：`qin2pro-local/E-043/recovery/recovery-qin2pro-e043-signed.img`，41,943,040 B，sha256 `f66c27d677e91141abd8f4d804638e0baa65dc384089b216c126a0c0a107f180`。
- E-043 payload（AVB 前）：31,275,008 B，sha256 `22ca467b362c9b9cdf99bf3a280e95eee28fcc4267dcd641ee5290ac1288626a`。
- E-043 unsigned padded：41,943,040 B，sha256 `5bae4a88f8282781a1387fdc6fd3200dfdd6be8207016d06dd2b0be52250ad5a`。
- 签名：avbtool 1.3.0，`add_hash_footer --partition_size 41943040 --partition_name recovery --algorithm SHA256_RSA4096 --key keys/sign.pem --rollback_index 0 --flags 0 --salt 792b4a012f9b1a7f2b94791ee5cfbacf36eb26c65cd69bb9eb8df7a04ca05164 --internal_release_string 'avbtool 1.1.0'`；verify_image RC=0（footer + SHA256_RSA4096 + 31,275,008 B hash 全过）。

## 构建环境、命令、退出码
- 内核 E-039：Hadenix 4.4.147 @02656cbf + 补丁 0001..0014，`qin2pro_fts_v22_defconfig`，GCC 4.9，resolved.config 109,209 B sha `2289553f…`，Image 17,354,848 B sha `5b46a1f8…`。
- 打包：`python qin2pro-kernel/scripts/pack_bootimg_qin_full.py --template qin2pro-local/E-042/recovery/recovery-qin2pro-e042-signed.img --kernel qin2pro-local/work/e039/E-039/Image --out ...e043-unsigned.img`，RC=0；`ramdisk_preserved: True`、`recovery_dtbo_preserved: True`。
- 截取 payload：`head -c 31275008 ...unsigned.img > ...payload.img`；签名后 `verify_image` RC=0。
- 证据：`research/evidence/2026-12-22/e043_selfbuilt_recovery.txt`（sha256 `375924ff6d68af3fc2c9ced9cc8d3dc392fbb618cce0cb9313139e36415d9058`）；日志 `qin2pro-local/E-043/logs/{pack,verify,flash,boot_recovery}.log`。

## 操作与真实设备身份/分区（脱敏）
1. 刷前 ADB（TWRP）核对：recovery `be7c24f3…`、boot `e0a0a46c…`、vbmeta `b8e0bf43…`；`adb reboot bootloader`。
2. fastboot 4s 上线（序列号脱敏）；`fastboot flash recovery recovery-qin2pro-e043-signed.img` → `Sending OKAY [1.779s]`、`Writing OKAY [1.643s]`、RC=0。
3. `fastboot reboot` → 约 31s 后 Android ADB 在线（GSI `treble_arm64_bvN`），确认 boot 未受影响。
4. `adb reboot recovery`（05:32:55Z）→ 轮询 75s 无 ADB；继续观察到 05:37Z 仍无 ADB、无 fastboot；Windows PnP 无手机 USB 设备。

## 预期结果
设备进入 recovery，USB ADB 在线；`adb shell` 可读 `uname -r`/`/proc/version` 与 dmesg，证明 E-039 自研内核运行。

## 实际观察与完整日志链接
- E-043 signed 已成功写入 recovery 分区，Android 仍可正常启动。
- 重启到 recovery 后超过 135s 无 ADB、无 fastboot，Windows 无手机 USB 枚举；设备当前不可达，需用户强制重启回 Android。
- 尚未取得 dmesg/串口/pstore，因此不能区分“内核未启动/早期 panic”与“内核已启动但 TWRP 未拉起 USB ADB”。

## 结论: INCONCLUSIVE
- 自研内核镜像已刷入 recovery，但未取得运行时证据；不能声称启动成功，也不能仅凭无 ADB 断言内核未启动。

## 替代解释 / 局限
- E-039 内核可能因缺少板级关键驱动/时钟/regulator 或与 TWRP ramdisk 不兼容而在早期挂起；也可能内核已运行但显示/USB gadget 未初始化。
- 本机无串口采集；下次需优先确认设备能回到 Android，再评估从 Android/pstore 取上次启动日志，或增加早期串口/屏幕可见性。

## 回退结果
- 尚未回退；设备需用户长按电源键强制重启，预期因 boot 未写而回到 Android。
- 回到 Android 后可用 fastboot 重刷 E-042 signed recovery（`be7c24f3…`）恢复已验证的 TWRP 自动 ADB。

## 下一步
1. 用户长按电源键约 10 秒强制重启，确认进入 Android；随后检查 `/sys/fs/pstore`、`/proc/last_kmsg`（若可读）。
2. 恢复 E-042 signed recovery，回到可达的 TWRP ADB 基线。
3. 离线比较 E-039 与 TWRP 内核的启动关键配置/驱动（USB、MMC、display、regulator、clk、pinctrl），并检查 E-039 是否缺少 recovery 所需内置驱动。
4. 再设计下一次单变量最小启动实验（优先增加早期可见证据，避免再次不可达）。
