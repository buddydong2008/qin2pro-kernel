# NOTES-106 — E-110 suspend 后 ADB 失联的重新定界（对照组无 FFS unbind）

实验 ID / 日期 / 当前 commit: E-110 / 2026-12-25 / a235eed
主假设及可证伪条件: H-101 —— platform resume 后 adbd 持有的 FunctionFS 端点失效（无新的 FUNCTIONFS_ENABLE 送达 adbd），configfs 仍报 configured 但 adbd 不服务；UDC disable→enable 或 VBUS 重插会重新下发 ENABLE 使 adbd 恢复。反证：设备恢复后测得 adbd 进程不存在，或 sys.usb.ffs.ready=0，或重绑后 adbd pid 变化（即 adbd 被重启而非原进程恢复）。
对照组及已知状态: E-104（platform 后不重绑）= UDC 仍 `musb-hdrc.0.auto`、state=configured、ffs.adb 在、持续 30 s；300 行 dmesg 中无 `unbind function 'Function FS Gadget'`；host adb 6×10 s 全 offline，pyusb GET_DESCRIPTOR 成功（18 B，18d1:4ee7）；物理拔插即恢复。
唯一因果变量 / 其余组件是否哈希相同: 本轮无设备操作；仅复核既有日志（E-102/E-103/E-104 均同镜像 E-090/E-097 系列）。
原厂/实验镜像 SHA-256 与大小: 不适用（仅日志复核）。
构建环境、命令、退出码: 无构建。
操作与真实设备身份/分区（脱敏）: 无（设备自 10:01 起不在 USB 总线）。
预期结果: E-110 实测应显示 adbd 存活但 adb 不服务（支持 H-101）；重绑后 adbd pid 不变且 ADB 恢复。
实际观察与完整日志链接: 复核结论见 research/evidence/2026-12-25/e110_adb_loss_rescope.txt；E-104 原始日志 qin2pro-local/E-104/logs/{e104_marker.txt,dmesg_tail.txt}。
结论: INCONCLUSIVE（原“FFS unbind 为根因”被否证；新机制待 E-110 实测）
替代解释 / 局限: 仅 300 行 dmesg tail，若 unbind 日志落在更早处未覆盖需扩大窗口；adbd 状态未在 E-104 采集。
回退结果: 不适用。
下一步: 设备恢复后按 evidence 文档第 4 节执行 E-110 判别测试；据此再决定 E-109 守护的触发条件（可能改为“adbd 不服务且 UDC 已绑定”）。
