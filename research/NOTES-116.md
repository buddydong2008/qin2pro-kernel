# NOTES-116 / E-123：物理按键实机捕获（音量±、语音键）PASS

- 日期：2026-12-25 17:15–17:21 UTC+0800（用户 m24422 现场按键）
- commit：main `229543f` 之后；设备：qin2pro recovery（E-116，自研内核 4.4.147 #1 2026-12-23 06:00:00 UTC）
- 主假设 / 可证伪条件：按下音量+/音量−/语音键时，内核经 `sprd-gpio-keys`(input1, /dev/input/event1) 上报 EV_KEY 115/114/213；若无事件则否证。
- 对照组：DT gpio-keys（dev_runtime.dts:30-67）声明 power(0x74)/voice(0xd5)/volumeup(0x73)/volumedown(0x72)。
- 唯一因果变量：现场物理按键（用户确认只按三个键，未按电源键）
- 预期：每键 DOWN + UP，配 SYN_REPORT
- 实际观察（两路独立捕获互证）：
  - `getevent -lt /dev/input/event1`（pty 直连，文件 e123_keys_getevent.txt）：
      3529.327098 EV_KEY KEY_VOLUMEUP DOWN → 3529.549798 UP（222.7 ms）
      3530.983999 EV_KEY KEY_VOLUMEDOWN DOWN → 3531.210423 UP（226.4 ms）
      3532.563131 EV_KEY KEY_SOUND DOWN → 3532.769180 UP（206.0 ms）
  - `dd if=/dev/input/event1 bs=24`（e123_keys_raw_hex.txt）：288 B = 12 条 input_event，解码一致：
      EV_KEY(0x01) code 0x73(115) val 1/0；code 0x72(114) val 1/0；code 0xd5(213) val 1/0，各随一条 EV_SYN(0x00) 全零事件。
  - `/proc/interrupts`（e123_keys_interrupts.txt）：Power Key irq-pmic-eic 1 Level cnt14；Voice Key irq-ap-eic 15 Level cnt10；
      Volume Up Key irq-ap-gpio 124 Edge cnt17；Volume Down Key irq-ap-gpio 76 Edge cnt15。
- 结论：**PASS**（音量+/音量−/语音键物理 → evdev → 键码链路全部成立；电源键本轮未按，其 IRQ 计数 14 为历史值）。
- 替代解释 / 局限：仅 recovery(TWRP) 环境；未测长按/组合键/Android 语义(音量调节、语音助手)；电源键单独待测。
- 回退结果：无写入；仅读取 evdev 与 /proc/interrupts，测试后终止 getevent/dd。
- 下一步：电源键单独测（注意会休眠/重启）；Android 下验证音量键调节与语音键行为。

实验 ID：E-123 / 状态：PASS / 证据：e123_keys_getevent.txt(89cb1360…) e123_keys_raw_hex.txt(88776833…) e123_keys_interrupts.txt(46dba599…)
