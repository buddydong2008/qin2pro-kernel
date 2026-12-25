# CHANGES.md — 变更清单（P5 交付，2026-12-25 E-097，Round 83）

对象：Qin 2 Pro（Qin2Pro，SC9863A / s9863a1h10，Linux 4.4.147）。本清单描述「最终候选内核」相对基线的全部变更；诊断专用变更单列，不进入候选。

## 1. 源码基线与补丁（最终候选）
- 基线：`Hadenix/android_kernel_zte_sc9863a` 分支 `4.4.147` @ `02656cbf2b9dfde4bbfc8fe584a02e25943d2144`（`kernel/BASE.txt`）。
- 补丁（11 个，位于 `kernel/patches/`）：
  1. `0002-sound-soc-codecs-add-aw87339-driver.patch` — 新增 AW87339 智能 PA 驱动。
  2. `0003-e010-aw87339-receiver-and-board-hook.patch` — receiver PA 与板级 hook。
  3. `0004-aw87339-restore-chained-firmware-loading.patch` — 恢复链式固件加载（对齐 stock）。
  4. `0005-fts-v22-enable-auto-lic-upgrade.patch` — FTS V2_2 自动 LIC 升级。
  5. `0006-fts-v22-add-ft8006p-support-and-export-crc16.patch` — FT8006P 支持 + 导出 crc16。
  6. `0007-fts-v22-align-stock-resume-work-and-features.patch` — resume work / 特性对齐 stock。
  7. `0008-fts-v22-add-ft8006p-chip-config-and-mapping.patch` — FT8006P chip config 与 mapping。
  8. `0009-fts-v22-use-stock-match-ft8006p-pramboot-v1-3.patch` — 使用 stock 同款 FT8006P pramboot v1.3。
  9. `0010-fts-v22-align-ecc-poll-delay-with-stock.patch` — ECC 轮询延时对齐 stock。
  10. `0017-power-sprd-battery-guard-adapt-fun.patch` — sprd 电池 guard/fun 适配。
  11. `0018-power-sprd-battery-weike-adapt.patch` — sprd 电池 weike 适配。
- 其余补丁（0001、0011..0016）属早期实验路径，**不在**最终候选内（见 `research/NOTES-*.md`）。
- 源码状态可用 `source.diff` 校验：sha256 `572189e9eeb874d8979e14a15a561c24e6258a8299b66c72798d7429756b4d50`（= E-056 构建所用 diff，见 C-169）。

## 2. 配置
- `kernel/configs/qin2pro_touch_audio_led_vib_defconfig`，sha256 `2c37de91291fe84e42e39f47e7b35be8a75fc727a7e479bc2803bc06aac9172d`（108,651 B）。
- 构建后 `.config`（resolved）sha256 `affb55c49f262b6062b531710e3bc3deb03c5d0dc230e2aaf67e4ebe5ef887e9`（109,261 B），与 E-056 完全一致。

## 3. 构建参数（可复现口径）
- `ARCH=arm64`，`CROSS_COMPILE=<toolchain>/aarch64-linux-android-4.9/bin/aarch64-linux-android-`，`LOCALVERSION=`
- `KBUILD_BUILD_TIMESTAMP='2026-12-23 06:00:00 UTC'`、`KBUILD_BUILD_USER=builder`、`KBUILD_BUILD_HOST=qin2pro-build`、`KBUILD_BUILD_VERSION=1`
- `make O=<out> LOCALVERSION= qin2pro_touch_audio_led_vib_defconfig && make O=<out> LOCALVERSION= olddefconfig && make O=<out> LOCALVERSION= LDFLAGS_BUILD_ID= -j$(nproc) Image`
- kernel release：`9dc2bc9aa4ac1517118a14274d6b6a3a1b80f3e4b190a18038c89a01b7f6c12c`；两次独立构建逐字节相同（C-169）。

## 4. 最终候选产物
| 产物 | 大小 | sha256 |
|---|---|---|
| Image（LDFLAGS_BUILD_ID=） | 17,306,720 B | `0cdfa3fb110e5514835f75f9124e70955becc0449fc52620072179ca403e8da1` |
| Image.gz | 6,999,015 B | `feb81ff620b5f2019b51f3ffd0e98031e2c776656f1f107aff98d4c41e2e7101` |
| recovery 未签名（分区大小） | 41,943,040 B | `17e25b830f32ab09288c97a3853d5b66029de27c7318d08e7d34058ffc3bfc8c` |
| recovery 签名前 payload | 31,225,856 B | `56d33fa28fa6d4e19084440dca024d917fecd02e21a802f313774afd4aba9aef` |
| **recovery 最终候选（已签名）** | 41,943,040 B | `56a63bd43627db360bf9c3f8b46eb97972b329178ea2fb74d28e26c94c78cfb3` |

签名：`avbtool add_hash_footer --partition_size 41943040 --partition_name recovery --algorithm SHA256_RSA4096 --key qin2pro-local/keys/sign.pem --rollback_index 0 --flags 0 --salt c3e93496… --internal_release_string 'avbtool 1.1.0'`，`verify_image` RC=0（C-169）。

## 5. 诊断专用变更（不进入候选）
- `quiet-saudio.patch`（sha256 `f74b293d…`）：把 saudio/sblock 的 pr_err 降为 pr_debug（E-089）。
- `pm-print-err.patch`（sha256 `a7b103f4…`）：把 PM calling/returned/dpm_show_time/suspend debug/marker 打到 KERN_ERR（E-090）。
- 上述两补丁只用于设备挂死时的 pstore 取证；最终候选不含它们。详见 `handoff/DIAGNOSTIC-IMAGES.md`。

## 2026-12-25 补充（Round 90-91）
- 新增 `scripts/udc_adb_guard.sh`（设备端守护：检测到 `unbind function 'Function FS Gadget'` 后自动重绑 UDC，恢复 ADB；本轮修正为启动时先取基线，避免历史条目触发无谓重绑）。
- 新增 `scripts/e107_guard_cycles.sh`（nohup 分离跑 N×(devices,platform) 并采集 RC/uptime/UDC/dmesg，用于验证守护；E-107 尚未上机）。
- 打包/签名可复现（E-108）：固定 salt `c3e93496…` 下两次 pack+avbtool 得 unsigned `17e25b83…`、signed `56a63bd4…`（= E-105 实刷镜像），avbtool verify RC=0。复现命令见 `research/NOTES-104.md` 与 `research/evidence/2026-12-25/e108_pack_sign_repro.txt`。
