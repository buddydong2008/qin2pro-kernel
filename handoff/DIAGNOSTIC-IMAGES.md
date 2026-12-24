# DIAGNOSTIC-IMAGES.md — 镜像与脚本清单（P5 G2）

所有 private 镜像在 `qin2pro-local/`（不入公库）。签名私钥 `qin2pro-local/keys/sign.pem`（公钥 sha1 `2597c218…`）。

## 1. 可刷写镜像（recovery 分区，41,943,040 B）
| ID | 文件 | sha256 | 用途 |
|---|---|---|---|
| E-056 | `E-056/recovery/recovery-qin2pro-e056-signed.img` | `bd31e489b3341414989464c9985c6280ba0c36f8cb4e62ee32456cb642b5f65f` | 生产基线/TWRP（Image `249b9929…`），**回退恒用它** |
| E-097 | `E-097/recovery/recovery-qin2pro-e097-signed.img` | `56a63bd43627db360bf9c3f8b46eb97972b329178ea2fb74d28e26c94c78cfb3` | **最终候选**（Image `0cdfa3fb…`，bit-for-bit 可复现，未刷写） |
| E-059 | `E-059/recovery/recovery-qin2pro-e059-signed.img` | `00fe6cbfa7faf68f9dcd4d3634d3afc2e6a551cd1942de2c7e8ddd31dffe025f` | stock #2 kernel 对照（`#2 SMP PREEMPT Sat Nov 7 11:19:39 CST 2020`） |
| E-080 | `E-080/recovery/diag-recovery-signed.img` | `f5501f04e95c03f58ff7bd889a6be0fcd73159dc23ef3bad14020f54dd8e045d` | pstore 诊断（cmdline +`loglevel=0 no_console_suspend initcall_debug`） |
| E-089 | `E-089/recovery/diag-recovery-signed.img` | `dcebd70555bfafb02250eb13985cd548d7261395c3bd882a275dd54818e17ad4` | quiet-saudio 降噪（补丁 `f74b293d…`） |
| E-090 | `E-090/recovery/diag-recovery-signed.img` | `5980ee2c2840bb2476830738c4e42756da27461a06fdd72b1e5523a4071cd558` | quiet-saudio + PM-at-KERN_ERR（补丁 `a7b103f4…`） |

## 2. 构建产物（不可直接刷写）
- E-097：`E-097/build/Image` `0cdfa3fb…`（17,306,720 B）、`Image.gz` `feb81ff6…`；`E-097/recovery/{unsigned 17e25b83…, presign 56d33fa2…}`。
- E-095（可复现性验证用，诊断源）：Image `17b6ad94…`。

## 3. 辅助脚本（`qin2pro-kernel/scripts/`）
- `capture-after-reboot-pstore.sh <OUTDIR> <SERIAL>` — 设备重启后只读采集（pm_test/uptime/三分区哈希/pstore/marker/e084/e090）。
- `e083_parse_pm_pstore.py <console-ramoops> [marker] [--json]` — 解析 pstore 判定挂死点；单测 `tests/test_e083_parse_pm_pstore.py` 9/9。
- `e084_platform_diag_selfheal.sh`、`e090_platform_diag_pstore_err.sh`、`e080_platform_diag_pstore.sh`、`e077_platform_diag_marker.sh` — platform/noirq A/B 诊断（均 bash -n OK）。
- `e079_bt_fm_insmod_test.sh` — BT/FM 模块 insmod 只读测试（模块 `qin2pro-local/E-078/{sprdbt_tty.ko,sprd_fm.ko}`，CRC 与 E-056 0 missing/0 mismatch）。
- `pack_bootimg_qin_full.py`（支持 `--append-cmdline`）、`diff_configs.py`。

## 4. 关键提醒
- 诊断镜像不含于最终候选；E-090 的 pstore console 环 32 KB 在 loglevel=7 下约 80 s 覆盖（C-161），已用 e090 脚本关 deep-print 线程并设 loglevel=4。
- 宽范围寄存器扫描会挂死设备（E-061），只允许白名单单寄存器读（E-062）。
