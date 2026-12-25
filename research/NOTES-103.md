# NOTES-103 — E-107 准备：suspend 后 FunctionFS unbind 的设备端 UDC/ADB 守护（未上机）

实验 ID / 日期 / 当前 commit: E-107 / 2026-12-25 / 64ab120（本轮新增两个脚本，尚未提交时的基线）
主假设及可证伪条件: H-098 —— 仅靠设备端 udc_adb_guard.sh 守护（不手工写 UDC、不拔插）即可在 devices+platform 循环中让 ADB 每轮自动恢复。反证：任一轮 resume 后 host `adb devices` 持续 offline >10 s，或 guard.log 无 rebind 记录。
对照组及已知状态: E-104（platform 后不重绑，E-090）= ADB offline ≥60 s，`adb reconnect`/`kill-server` 无效，pyusb 仍能 GET_DESCRIPTOR（18 B, 18d1:4ee7），物理拔插立即恢复；E-102（手工写 ''→UDC 名）= 1–3 s 恢复；E-103 20 轮手工 heal 全 RC=0。
唯一因果变量 / 其余组件是否哈希相同: 治疗手段由“手工/拔插”改为“守护进程自动 rebind”；内核与镜像不变（设备当前为 E-097 候选，recovery 56a63bd4…，boot e0a0a46c…，vbmeta b8e0bf43…）。
原厂/实验镜像 SHA-256 与大小: 不适用（本轮不刷写）；设备 recovery 56a63bd43627db360bf9c3f8b46eb97972b329178ea2fb74d28e26c94c78cfb3（41,943,040 B）。
构建环境、命令、退出码: 无构建；脚本 bash -n 通过（udc_adb_guard.sh 1,359 B sha256 706fb127…；e107_guard_cycles.sh 1,640 B sha256 94267e9b…）。
操作与真实设备身份/分区（脱敏）: 计划设备 Qin 2 Pro（Qin2ProSM2001021418 / TWRP serial qin2pro），仅写 /data/local/tmp 与 sysfs pm_test/UDC，不写任何块设备分区。
预期结果: 每个 platform resume 触发一次 FFS unbind → 守护 2 s 内检测并 rebind → host 在 3–5 s 内重新看到 qin2pro recovery。
实际观察与完整日志链接: NOT_RUN —— 设备自 2026-12-25 10:01 起不在 USB 总线（adb devices 空、fastboot 空、pyusb dev=False），需用户拔插一次数据线。
结论: NOT_RUN
替代解释 / 局限: 守护用 dmesg 文本匹配定位事件，若 kernel 日志级别过滤掉 dev_err（loglevel 极端设置下仍会保留 KERN_ERR）或环缓冲覆盖过快，可能漏检；轮询间隔 2 s 带来的额外恢复延迟未量化。
回退结果: 守护只做 UDC 卸载/重绑，等价于 E-102 已验证的手工操作；如出现异常可直接 `kill` 守护并物理拔插。
下一步: 设备恢复后按 evidence/e107_guard_cycles_prep.txt §4 执行；同时补做 E-106（GPU/指纹/ALS 模块 ABI 与 /vendor/etc/init）。

## 本轮新增静态结论
- `configfs-gadget gadget: unbind function '%s'/%p` 为 dev_err，位于 drivers/usb/gadget/configfs.c:1267-1269 purge_configs_funcs()；调用点 configfs.c:1420（bind 失败清理）与 configfs.c:1492（configfs_composite_unbind）。即解绑是 configfs gadget 驱动从 UDC 注销的结果，而不是某个 resume 回调里的独立动作。
- 重新核对 E-103 dmesg 时间序（2410.008 enable → 2410.080 unbind → 2411.133 enable → 2411.383 CONNECTED）与 heal 脚本“写 ''、睡 1 s、写 UDC 名、睡 1 s”的节奏一致，pid 1242 为 heal 进程；因此“resume 自身解绑”缺乏证据，仍标 UNKNOWN。
- musb_sprd.c 仅注册 runtime PM 回调（1321-1325），系统 suspend 期间 UDC 解绑的更直接解释是：system suspend 使 USB 控制器进入低功耗、gadget 侧 FFS 不再被服务，恢复后需要重新绑定 UDC 才恢复 adbd 的用户态连接（INFERRED）。
