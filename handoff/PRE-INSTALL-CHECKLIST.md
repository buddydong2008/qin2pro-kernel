# PRE-INSTALL-CHECKLIST.md — 安装前检查（刷写 recovery 前逐项打勾）

对象：Qin 2 Pro（fastboot 序列号 `Qin2ProSM2001021418`；TWRP 下 ADB 序列号 `qin2pro`）。单槽设备（无 A/B），boot 与 recovery 为独立分区。

- [ ] 1. 设备身份确认：`adb devices -l` 显示 `qin2pro recovery`（或 fastboot `Qin2ProSM2001021418 fastboot`）；如有其他设备（如 `10.144.144.7:5555`），adb 必须加 `-s qin2pro`。
- [ ] 2. 分区现状只读记录：recovery `bd31e489b3341414989464c9985c6280ba0c36f8cb4e62ee32456cb642b5f65f`、boot `e0a0a46cca7b5aab38b065f78e408ff9fd52cc643e49b2a3ff908e7dc7ee284a`、vbmeta `b8e0bf43a1dc5f10947d152088cd98b6c84e2427442c4256abb826d4d1e429a2`（若与预期不同，先停下核对）。
- [ ] 3. 待刷镜像校验：`sha256sum recovery-qin2pro-e097-signed.img` = `56a63bd43627db360bf9c3f8b46eb97972b329178ea2fb74d28e26c94c78cfb3`（41,943,040 B）；（可选）`avbtool verify_image --image recovery.img --key sign.pem` RC=0。
- [ ] 4. 恢复镜像在位：`qin2pro-local/E-056/recovery/recovery-qin2pro-e056-signed.img`（`bd31e489…`）可立即回退。
- [ ] 5. 负载与连接：电量 > 50%，USB 线稳定，刷写过程中不拔线、不切槽。
- [ ] 6. 刷写命令（仅写 recovery）：`adb -s qin2pro reboot bootloader` → `fastboot devices` → `fastboot flash recovery <e097-signed.img>` → `fastboot reboot`。
- [ ] 7. 判据：重启后 TWRP 起来且 `adb devices` 出现 `qin2pro recovery`（串口日志 `console=ttyS1,115200n8`）；否则按 `handoff/ROLLBACK.md` 回退。
- [ ] 8. 禁止项：不写 boot/vbmeta/super/userdata/preloader；不跑全量 regmap 扫描；音频出声只在本地 10:00–12:00 / 19:00–23:00 窗口（用户 m15480）。
- [ ] 9. 刷后记录：三分区哈希、uname/版本串、dmesg、mixer 原始值，写入 `research/NOTES-*.md`。
