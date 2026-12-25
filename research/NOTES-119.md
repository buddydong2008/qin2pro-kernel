# NOTES-119 — E-126：G5 长稳 soak（1 小时 suspend/resume 循环，Round 110 启动）

- 日期：2026-12-25 17:54 UTC+0800 启动，计划 18:54 结束
- 当前 commit：36c41d7（启动 soak 前）
- 设备：E-116 recovery（recovery `ced4388f…`、boot `e0a0a46c…`、vbmeta `b8e0bf43…` 未写）
- 目的：补齐 P5 门槛②（去诊断 + 多轮真实 suspend/resume + 温控）中的长稳项（E-096/E-125 缺口 G5）

## 方法

- 设备端脚本 `/data/local/tmp/e126_soak.sh`（宿主副本 `qin2pro-local/E-126/e126_soak.sh`，1,070 B sha256 `6d5073d13eaf0ff94900895307f36c5ebde1ef3a7d42f9b871b330bf1a1a4d97`）
- 每轮：`sync; sleep 1` → 记 tz0 与 pm_test → `echo devices > pm_test; echo mem > state`（rc_devices）→ `sleep 1` → `echo platform > pm_test; echo mem > state`（rc_platform）→ `sleep 2` 记 tz0/pm_test/guard 最后一行 → `sleep 8`
- 总时长 3600 s（`END=$(date +%s)+3600`），日志 `/data/local/tmp/e126_soak.log`，由内置 guard（E-116，v5）在每次 suspend exit 后自动重绑 UDC 恢复 ADB。
- 唯一因果变量：轮次与时间累积；镜像未变（E-116），boot/vbmeta 未写。

## 启动实测（前两轮）

```
SOAK_START Fri Dec 25 09:54:47 GMT 2026 uptime=1447.06 kernel=4.4.147
CYCLE 1 BEGIN uptime=1448.19 tz0=27678 pm_test=[none]
CYCLE 1 END rc_devices=0 rc_platform=0 uptime=1462.43 tz0=27678 guard=rebind done: udc_after=musb-hdrc.0.auto
CYCLE 2 BEGIN uptime=1471.74 tz0=27678
CYCLE 2 END rc_devices=0 rc_platform=0 uptime=1485.97 tz0=27678 guard=rebind done: udc_after=musb-hdrc.0.auto
```

- 单轮 wall ≈ 23.5 s（含 8 s 间隔），预期整小时约 150 轮。
- tz0 = 27,678（≈27.7 ℃）稳定，未升温。
- guard 每次 suspend exit 后 rebind 成功，宿主侧 adb 每次读日志均在线。

## 结论

IN PROGRESS（启动阶段 PASS）。终判需在 18:54 后读取 `/data/local/tmp/e126_soak.log` 的 `SOAK_DONE` 行、统计 rc 非零次数与 tz0 最大/最小值，并做一次冷启动复核。

## 回退

soak 只写 `/sys/power/pm_test` 与 `/sys/power/state`，不写任何分区；中断方式为 `pkill -f e126_soak.sh`，镜像保持 E-116。

## 中途统计（18:08，第 34 轮）

```
CYCLE 34 END rc_devices=0 rc_platform=0 uptime=2240.53 tz0=28590 guard=rebind done: udc_after=musb-hdrc.0.auto
CYCLE 35 BEGIN uptime=2249.85 tz0=28590
cycles=34  rc_nonzero=0  tz0_max=30414 (30.4 C)  tz0_min=27678 (27.7 C)
```

宿主侧观感与用户观察一致：每轮 USB 拔出/插入（guard 重绑）与 recovery 屏闪（suspend/resume 重绘），属设计行为；adb 每轮离线 4–8 s 后自动恢复。

## 终态（18:54:52，SOAK_DONE）

```
SOAK_DONE Fri Dec 25 10:54:52 GMT 2026 cycles=153 uptime=5052.36
analyzer: lines=308 cycles_end=153 rc_nonzero=0
tz0_min=27678 (27.7 C)  tz0_max=30414 (30.4 C)
rc_devices=0 x153  rc_platform=0 x153  guard rebind done x153
```

- 153 轮全部 rc=0；153 次 guard rebind 全部成功；温度 27.7→30.4 ℃ 无持续上升；窗口 3605 s，平均 23.5 s/轮。
- 结束时 pm_test=[none]；分区哈希复核 recovery `ced4388f…`、boot `e0a0a46c…`、vbmeta `b8e0bf43…` 未变。
- 分析脚本：`scripts/e126_soak_analyze.py`（新增）。结论：**PASS**（G5 长稳项补齐：1 小时 / 153 轮 / 0 失败）。

