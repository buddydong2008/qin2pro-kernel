# NOTES-121 — E-128：soak 后冷启动复核（Round 113）

- 日期：2026-12-25 19:16–19:18 UTC+0800
- 当前 commit：c8756a6
- 设备：E-116 recovery（recovery `ced4388f…`、boot `e0a0a46c…`、vbmeta `b8e0bf43…` 未写）
- 目的：E-126 一小时 soak（153 轮）结束后做一次冷启动，确认 guard 自启、pm_test 复位、suspend 循环仍可自愈。

## 实测

| 阶段 | 观察 |
|---|---|
| reboot 前 | uptime 6302.42 s，pm_test=none，kernel 4.4.147 |
| `adb reboot recovery` 后 ~35 s | uptime 34.98 s，uname 4.4.147，`init.svc.qin2pro_udc_guard=running`，pm_test=[none] |
| 开机后 1 轮 devices+platform | `D1=0 P1=0`（rc 均 0），guard 日志 `resume detected delta_ms=5685` → `rebind: udc_before=musb-hdrc.0.auto` → `rebind done: udc_after=musb-hdrc.0.auto`（11:17:46–11:17:48 GMT） |
| 宿主侧 | adb 自动恢复，uptime 139.58 s，guard running |

- guard 日志文件跨重启保留（soak 最后一条 `10:54:48 GMT rebind done` 仍在），新条目追加在后。
- 小瑕疵：内联 `for i in 1 2` 循环因 adb 重试被提交两次，日志出现两次 D1/P1，均 rc=0，不影响结论。

## 结论

PASS：soak 后冷启动 guard 正常自启、pm_test 复位 none、suspend/resume 循环继续自愈。E-126 长稳结论在冷启动后依然成立。

## 局限

仅 recovery 环境；未验证 Android 冷启动（需换 boot/内核，非本轮范围）。