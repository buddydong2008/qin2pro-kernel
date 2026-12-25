# NOTES-118 — E-125：P5 集成就绪度复评 v2（Round 110）

- 日期：2026-12-25
- 当前 commit：9b07713（本轮工作前）
- 设备：E-116 recovery（recovery `ced4388f…`、boot `e0a0a46c…`、vbmeta `b8e0bf43…` 未写），guard running、pm_test=[none]
- 类型：离线静态复核（无刷写、无构建、无发声）

## 主假设与可证伪条件

H-107：截至 Round 110，P5 五条门槛相对 E-096（1 MET / 3 PARTIAL / 1 NOT_MET）已推进到 3 MET / 2 PARTIAL；若逐条对照 AGENTS.md §3 P5 有任一条仍 NOT_MET，则假设不成立。

## 逐条判定（对照 AGENTS.md §3 P5）

| # | 门槛 | 判定 | 证据 |
|---|---|---|---|
| 1 | 用最终固定 commit 与配置重建干净镜像并记录哈希 | MET | E-097：E-056 生产源（src-e056 @02656cbf + 11 补丁，source.diff `572189e9…`；defconfig `2c37de91…`）R1 默认 Image `998126d1…` 与 E-056 `249b9929…` 仅差 20 B build-id；`LDFLAGS_BUILD_ID=` 的 R2/R3 Image 均 `0cdfa3fb…`（17,306,720 B）、Image.gz `feb81ff6…`，0 warn/0 err；E-108 打包+AVB 固定 salt 两次均 signed `56a63bd4…` |
| 2 | 去临时诊断 + 性能/温度/长期稳定性 + 多轮真实 suspend/resume | PARTIAL | 候选镜像不含诊断补丁（quiet-saudio `f74b293d…`、pm-print-err `a7b103f4…` 只用于诊断镜像 E-089/E-090，已登记 handoff/DIAGNOSTIC-IMAGES.md）；E-103 20 轮 devices+platform 全 PASS（5.49–5.70 s/轮，cpu 33.15 ℃/gpu 33.35 ℃/board 32.5 ℃）；E-117 10 cycles=20 runs 全 PASS（5.49–5.63 s）+ 冷启动 40.25 s 可用 + 开机自启 guard；长期 soak（≥小时级）未做 |
| 3 | 功能矩阵 PASS/FAIL/NOT_TESTED/BLOCKED | PARTIAL | tests/TEST-MATRIX.md 当前表 23 行：purePASS 14 / PASS+含未测 5 / FAIL-only 1（Wi-Fi ABI 负结果）/ 仅未测 3 / SHELVED 1（指纹）；0 BLOCKED；音频声学、相机出帧、BT 协议栈、modem 驻网仍 NOT_TESTED |
| 4 | 变更清单/已知风险/安装前检查/回退说明/研究交接 | MET | handoff/CHANGES.md、KNOWN-RISKS.md（8 条）、PRE-INSTALL-CHECKLIST.md（9 项）、ROLLBACK.md（5 节）、DIAGNOSTIC-IMAGES.md、HANDOFF.md（2026-12-24 版） |
| 5 | 稳定基线前不开大版本升级 | MET | 全程 4.4.147，无 4.14/5.x/GKI 改动 |

## 本轮对矩阵的修正

1. sensorhub 行：并入 E-121（stock 36 sensor / 13 类，acc/prox/light 在位、mag/gyr/prs 缺失）与 E-122（recovery 下 mcu_mode=0 导致 raw_data EPERM，属环境而非内核缺陷 C-192）。
2. GPU/指纹/ALS 行：指纹改为 SHELVED（C-190，用户 m24222 指出无指纹硬件；E-121 stock 侧无输入设备、microarray_fp refcount 0）；GPU=PowerVR Rogue GE8322（E-121 SurfaceFlinger）但 pvrsrvkm CRC mismatch 134、module_layout 0xbcfc8bf4（H-087 CONFIRMED）。
3. 音频 Android HAL/声学行：明确 NOT_TESTED 且受声测时间窗（10:00–12:00 / 19:00–23:00，m15480）约束。

## 结论

PASS（判定层）——3 MET / 2 PARTIAL / 0 NOT_MET，H-107 成立。剩余缺口：
- G5-长稳：≥1 小时 soak + 多轮冷启动矩阵（可离线/实机做，成本低）。
- G6-P4 余项：音频物理出声（窗口内）、相机真实出帧（需授权写一张 JPEG）、BT 配对（需对端设备）、modem 驻网（无 SIM）、电源键语义。

## 替代解释 / 局限

- 判定基于仓库文档与既有实测证据的复核，未新增实机测试；「MET」不等于全部 P4 功能已验证。
- 长期稳定性、温升曲线、真实挂起恢复的批次数量仍属实验计划，不是已测事实。

## 下一步

1. 声测窗口（19:00 后）做一次 MMAP+NOIRQ 客户端出声 + 人耳确认；
2. 设备可用时做 ≥1 小时 soak 与 5 次冷启动矩阵，补齐 G5；
3. 相机出帧与 BT 配对需用户授权/对端设备。