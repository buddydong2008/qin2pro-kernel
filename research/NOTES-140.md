# NOTES-140 — E-150 音频时间窗门禁脚本 audio-window-gate.sh

- 实验 ID / 日期: E-150 / 2026-12-26 00:47 UTC+0800
- 目的: 把用户 m15480 的音频测试时间窗（本地 10:00–12:00、19:00–23:00）落成可执行门禁，后续任何出声脚本先跑本脚本；窗口外退出码 1。
- 内容: `scripts/audio-window-gate.sh`（POSIX sh，无依赖）：默认取 `date +%H%M`，`--check HHMM` 供离线自测，`--quiet` 静默；窗口内 exit 0 并打印 `IN_WINDOW HHMM`，窗口外 exit 1 打印 `OUT_OF_WINDOW HHMM`，参数错误 exit 2。
- 实测: `sh -n` 通过；0959/1200/1859/2300/2330/0000 → OUT rc=1；1000/1130/1159/1900/2259 → IN rc=0；当前时刻 0047 → OUT rc=1。
- 结论: PASS（工具）。
