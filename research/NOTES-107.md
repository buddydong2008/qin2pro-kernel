# NOTES-107 — E-111 守护 v2（按 PM suspend exit 触发）与 recovery 镜像（已构建，未刷写）

实验 ID / 日期 / 当前 commit: E-111 / 2026-12-25 / 2dd9d09
主假设及可证伪条件: H-102 —— 以 `PM: suspend exit` 为触发做 UDC 重绑，可在每次 platform resume 后自动恢复 ADB（无需手工写 UDC/拔插）。反证：刷入后某轮 resume 后 10 s 内 host adb 仍未恢复，或守护日志无 resume/rebind 记录。
对照组及已知状态: E-104（不重绑）offline ≥60 s；E-102 手工重绑 1–3 s 恢复；E-109（unbind 触发）因触发条件与根因不符（C-180）预计不会在 resume 后动作。
唯一因果变量 / 其余组件是否哈希相同: 仅 ramdisk 内守护脚本换成 v2（触发条件变化）；kernel Image 0cdfa3fb… 与 dtbo 67523e7b… 与 E-097/E-109 相同。
原厂/实验镜像 SHA-256 与大小: unsigned 1b729eb8…；signed f8736ed4c874accf2430651820ec05033803649c10f96404caed465f953fa27f（41,943,040 B；payload 31,225,856 B）。
构建环境、命令、退出码: ramdisk gz 13,909,403 B sha 37874522…；REPACK_RC=0（entries 467）；PACK_RC=0；avbtool verify RC=0；salt 见 E-111/logs/sign.log。
操作与真实设备身份/分区（脱敏）: 仅离线构建；设备自 10:01 起不在 USB 总线，未操作。
预期结果: 每次 resume 后 host 观察到 2–3 s USB 重枚举，随后 ADB 自动恢复；守护日志出现 resume detected / rebind done。
实际观察与完整日志链接: NOT_RUN；构建证据 `research/evidence/2026-12-25/e111_guard_v2_recovery.txt`。
结论: NOT_RUN（镜像已就绪）
替代解释 / 局限: 每轮 resume 无条件重绑会短暂断链；recovery SELinux/oneshot 语义未经实测；dmesg 环缓冲若被刷屏（saudio/PM dump）覆盖可能影响检测到新行（守护 2 s 轮询，风险低）。
回退结果: 仅 recovery 分区；可回刷 E-109（3b152d15…）、E-097（56a63bd4…）或 E-056（bd31e489…）。
下一步: 设备恢复后先做 E-110 判别测试（确认 H-101），再刷 E-111 验证 H-102；若 adbd 端点失效成立，后续可评估更轻量的“仅 reconfigure 端点”方案。
