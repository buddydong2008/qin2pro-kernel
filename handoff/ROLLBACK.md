# ROLLBACK.md — 回退说明（2026-12-25）

前提：改动的只有 recovery 分区；boot 与 vbmeta 未动。

## A. 刷入后仍能进 fastboot（正常情况）
1. `adb -s qin2pro reboot bootloader`（或长按电源 10 s 后在开机瞬间进 fastboot）。
2. `fastboot flash recovery C:/Users/drq-b/dsh/qin2pro-local/E-056/recovery/recovery-qin2pro-e056-signed.img`（`bd31e489…`，已验证可用、TWRP 自动 USB ADB）。
3. `fastboot reboot` → 出现 `qin2pro recovery` 即回退成功；核对三分区哈希与 `uname`（`4.4.147 #1 SMP PREEMPT 2026-12-23 06:00:00 UTC`）。

## B. 刷入后 TWRP 不启动但 fastboot 仍在
- 同样重刷 E-056 signed recovery；若仍不行，改刷 E-059 stock #2 对照镜像 `00fe6cbf…`（stock #2 kernel + TWRP ramdisk）验证硬件与 ramdisk，再回 E-056。

## C. fastboot 也不可用
1. 长按电源 ~10 s 强制重启；若回到 Android 11 GSI（ADB 序列号 `Qin2ProSM2001021418`），`adb reboot recovery` 重进 TWRP。
2. 若仍不可达：使用原厂恢复链（SPD 工具 + 原厂 PAC，见 `research/MANIFEST.md`；国内 PAC `Qin2Pro_Ver1.1.8_by_Sillage.pac` sha256 `04c213ec…`、国际 PAC `s9863a1h10_Natv-user-gms_SHARKL3_9863A_9.pac` `f3ad3d4e…`）。此为最后手段，需用户明确授权。

## D. vbmeta 说明
- 当前 vbmeta 为自定义 E-021（`b8e0bf43…`，公钥 sha1 `2597c218…`）。若刷回**原厂** recovery（OEM 签名），需要原厂 vbmeta 才能通过 AVB；本项目日常回退用 E-056（同私钥签名），无需动 vbmeta。

## E. 回退后必做
- 重新采集三分区 sha256、`uname -a`、`dmesg` 尾部、mixer 原值；确认 `/sys/power/pm_test` = `none`；把结果写入对应 NOTES。
