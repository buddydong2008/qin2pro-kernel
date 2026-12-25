# NOTES-105 — E-109 内置 UDC/ADB 守护的 recovery 镜像（已构建签名，未刷写）

实验 ID / 日期 / 当前 commit: E-109 / 2026-12-25 / 62bc3f8
主假设及可证伪条件: H-100 —— 把 udc_adb_guard.sh 作为 init 服务放进 recovery ramdisk，可在设备端自动完成 platform resume 后的 UDC 重绑，使 ADB 无需手工操作即恢复。反证：刷入后任一轮 platform resume 后 host adb 持续 offline >10 s，或 ps 中无守护进程，或守护日志无 rebind 记录。
对照组及已知状态: E-097（无守护）platform 后 ADB offline 直至手工写 UDC 或拔插（E-104/E-105）；E-102 手工重绑 1–3 s 恢复；E-107 脚本已备但未上机。
唯一因果变量 / 其余组件是否哈希相同: 仅 ramdisk 增加 1 个文件与 1 个 service 段；内核 Image 仍为 0cdfa3fb…（与 E-097 相同），dtbo 恒为 67523e7b…。
原厂/实验镜像 SHA-256 与大小: unsigned 508988a30dc02297589fe7d6969e09c50855bd4c351f82224f2c58069cacde5b；signed 3b152d152ba4a206cb84b15bdb5b1b7ded8524a37ff828fe792c6102586d765f（41,943,040 B；payload 31,225,856 B）。
构建环境、命令、退出码: repack RC 0（entries 467，ramdisk gz 13,909,129 B sha256 ab547824…）；pack PACK_RC=0（new_end 31,225,856，kernel/dtbo 偏移不变）；avbtool SIGN_RC=0、verify VERIFY_RC=0；salt 见 E-109/logs/sign.log。
操作与真实设备身份/分区（脱敏）: 本实验仅离线构建，无设备操作。
预期结果: 守护由 init 在 boot 后启动，基线静默；platform resume 触发 unbind 后 2 s 内检测并重绑，ADB 3–5 s 内恢复。
实际观察与完整日志链接: NOT_RUN（设备不在 USB 总线）。构建证据见 research/evidence/2026-12-25/e109_builtin_guard_recovery.txt。
结论: NOT_RUN（镜像已就绪）
替代解释 / 局限: 若 init 的 oneshot 语义或 recovery 下 SELinux 拒绝执行 /sbin 脚本，服务可能起不来；守护依赖 dmesg 文本匹配。
回退结果: 仅写 recovery 分区；可随时刷回 E-097（56a63bd4…）或 E-056（bd31e489…），boot/vbmeta 不动。
下一步: 设备恢复后按 evidence 文档 Planned validation 执行；保留 E-097 作回退。
