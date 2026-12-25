# NOTES-139 — E-149 Android 下 tinycap 直录失败归因（SIGSEGV）与 mixer 复原

- 实验 ID / 日期 / 当前 commit: E-149 / 2026-12-26 00:38–00:43 UTC+0800
- 主假设及可证伪条件: H-121「手工 tinymix 打开麦克风通路（Mic Function / MIC Bias / ADCL·ADCR Mixer MainMIC / VBC ADCL·ADCR DG Switch）后 tinycap 可采到非零帧」；可证伪：仍 0 帧或进程崩溃。
- 唯一因果变量: 6 个 capture 开关由 Off→On（playback 通路未动）；结束已全部复原。
- 镜像 SHA-256: 未变。
- 操作: tinymix 全量 dump（139 项）→ 开 6 个 capture 开关 → tinycap -D 0 -d 0/1/2/3 多种采样率 → dmesg → 复原 6 开关 → diff 与初始 dump 一致。
- 实测:
  - 初始 dump：Mic Function/MIC Bias/ADCL·ADCR Mixer MainMIC/VBC ADCL·ADCR DG 全 Off；Speaker Function On、DACL/R On、DACLSPKL Enable On（播放默认态）。
  - 开 6 开关后 tinymix 复读：6 项均 On。
  - tinycap -d 0 -c 2 -r 48000 -T 1：Captured 0 frames（44 B 头）；-d 1/-d 3/-d 0 8k/-d 0 1ch 16k 同样 0 帧；-d 2 仍 No such device。
  - dmesg 末尾：`[ASoC: VBC] VBC Power REF: 0`、`VBC Close Captrue`、`[ASoC:SC2721] ADC Off`、`init: Untracked pid 11868 received signal 11` → tinycap 进程 SIGSEGV 崩溃。
  - 复原后 tinymix dump 与初始 diff 为空（逐字节一致）；设备端临时 wav 已删。
- 结论: FAIL（直录路径）：0 帧根因为 tinycap 在 Android 环境崩溃（SIGSEGV），非纯路由问题；路由开关已证可写可复原。
- 替代解释/局限: 未抓 tombstones 栈；未尝试 AudioRecord（需应用/框架）；tinymix 可写说明 mixer 节点可用。
- 下一步: 10:00–12:00 窗口内用 AudioTrack/AudioRecord 或应用层测试；tinymix 全量 dump 可用于对比 HAL 配置的路由。
