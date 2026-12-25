# NOTES-108 — E-112 platform resume 后 ADB 判别脚本（已就绪，未运行）

实验 ID / 日期 / 当前 commit: E-112 / 2026-12-25 / ca448a9
主假设及可证伪条件: H-101 —— resume 后 adbd 仍存活但 FunctionFS 端点失效；重绑 UDC 后同一 adbd pid 恢复服务。反证：adbd pid 为空，或 ffs.ready=0，或重绑后 pid 改变。
对照组及已知状态: E-104（不重绑）adb offline ≥60 s 但 UDC/state 正常；E-102 手工重绑 1–3 s 恢复；E-110 证明 suspend 不等于 unbind。
唯一因果变量 / 其余组件是否哈希相同: 无镜像变更；仅新增设备端探测脚本（不写任何块设备）。
原厂/实验镜像 SHA-256 与大小: 不适用（脚本实验）。
构建环境、命令、退出码: 无构建；`bash -n scripts/e112_platform_adb_probe.sh` RC=0；脚本 1,711 B sha256 dcf64f35…。
操作与真实设备身份/分区（脱敏）: 计划在 Qin 2 Pro recovery（E-097/E-111）上以 nohup 分离执行；无分区写入。
预期结果: marker 中 BEFORE 与 AFTER_RESUME 的 adbd_pid 相同且非空、ffs.ready=1；AFTER_REBIND 的 adbd_pid 不变，host adb 在 3–5 s 内恢复。
实际观察与完整日志链接: NOT_RUN（设备不在 USB 总线）。
结论: NOT_RUN（脚本就绪）
替代解释 / 局限: dmesg 环形缓冲可能已覆盖 adbd 相关早期行；`pidof` 在 toybox 下可用但若 adbd 为多线程需确认取到主 pid。
回退结果: 脚本末尾恢复 pm_test=none；异常时拔插数据线即可。
下一步: 设备恢复后按 evidence 文档第 4 节执行；结果用于确认 H-101 并为 E-111 守护的触发策略定稿。
