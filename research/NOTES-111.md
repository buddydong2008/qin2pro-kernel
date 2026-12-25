# NOTES-111 / E-117：E-116 内置守护 20 次 suspend 循环 + 冷启动

实验 ID：E-117｜日期：2026-12-25｜当前 commit：35855e1
主假设：H-104（已确认）衍生预测 —— E-116（guard v5）在更长循环与冷启动下仍能每轮恢复 ADB，且不自触发。
可证伪条件：任一轮 RC≠0、ADB 未恢复、或守护出现 4 s 周期重绑日志。
对照组：E-114 十轮（32ac6aaa…）已知 10/10 恢复；E-112/E-113 是自触发反例。
实测：20/20 RC=0（5.49–5.63 s），守护 20 次 resume 触发、0 次异常循环；host 每轮 2–4 s 断链后恢复；冷启动后服务 running、再做一次 platform 仍恢复。
证据：research/evidence/2026-12-25/e117_stability_coldboot.txt（含逐轮 uptime、guard.log 尾部、host 采样时间线）。
结论：PASS（recovery-only）；C-186。
局限：recovery 环境；Android 用户态 adb 未测；每次断链 2–4 s 对自动化的影响需评估。
回退：刷回 E-097 56a63bd4… 或 E-056 bd31e489…（boot/vbmeta 不在写范围）。
下一步：在 E-116 基础上做 Android 侧（正常启动 + HAL）可达性；或把守护策略移植到 boot ramdisk（需另行授权与方案）。
