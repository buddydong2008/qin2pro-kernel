# NOTES-100 — E-090 干净内核 platform(NOIRQ) suspend 测试通过（E-100/E-101）

实验 ID / 日期 / 当前 commit: E-100、E-101 / 2026-12-25 01:43–02:04 UTC+0800 / main bf56732
主假设及可证伪条件: (a) 干净 E-056/E-090 的 `pm_test platform` 可完整返回（若挂死即反证）；(b) E-074 挂死需附加条件。定向复现假设 H-096：先 `devices` 再 `platform` 的顺序 + WCN 状态触发挂死。
对照组及已知状态: E-074（E-056 TWRP + sprdwl_ng 已加载、/vendor 已挂载、WCN 经 rebootwcn 启动；`devices` PASS 后 `platform` 挂死 ADB offline）。
唯一因果变量: Run A/B 干净无模块；Run C 仅加载 sprdwl_ng（未 boot）；Run D WCN 已 boot 后单独 platform；Run E 先 devices 再 platform（WCN 已 boot）。
操作与真实设备: E-090 诊断 recovery（recovery `5980ee2c…`，boot/vbmeta 未改），nohup 后台脚本（无交互 adb 会话挂在 suspend 前）。
预期结果: A/B/C/D 返回 rc=0；E 若复现则 ADB 失联。
实际观察: A/B/C/D 全部 RETURNED rc=0；B 完整 dmesg：suspend entry 506.564859 → devices complete 5389.466 ms → 5 s wait → noirq resume 110.598 ms → early resume 48.922 ms → resume complete 4987.230 ms → suspend exit 522.328241；noirq 回调全部 0–70 us；E 在 02:01:00 起 ADB offline >3 分钟（复现 E-074）。
结论: E-100 PASS（干净内核 platform/noirq 正常）；H-089/H-090 作为一般性结论 REFUTED；E-101 复现成功（待 marker/pstore 判读阶段），H-096 待验证。
替代解释 / 局限: Run E 多变量（devices 顺序、WCN boot、/vendor 挂载、模块加载）未消元；需重启后读 marker 区分阶段。E-074 用交互式 adb shell 触发，Run E 用 nohup，故 adbd 会话不是主因。
回退结果: 挂死需长按电源 ~10 s（watchdog 在 syscore 前不触发、无自动复位）；重启后 recovery 仍为 E-090，需按需回刷 E-056（`bd31e489…`）。
下一步: 重启后 `capture-after-reboot-pstore.sh` + `e083_parse_pm_pstore.py` 读 `e101_marker.txt` 与 console-ramoops；若 devices 阶段即挂死 → WCN 的 device-level suspend/resume 路径；若 platform 阶段 → 组合条件；随后消元（无 WCN 的 devices→platform、有 WCN 的仅 devices 等）。
