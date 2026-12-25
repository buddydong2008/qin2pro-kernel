# NOTES-109 - E-112..E-116 平台 resume 后 ADB 断链：判别实验与内置守护

实验 ID / 日期 / 当前 commit: E-112..E-116 / 2026-12-25 / 4ac191c + 本轮未提交改动
主假设及可证伪条件: H-101/H-103 - resume 后 adbd 进程不变，仅 FunctionFS 端点需重新 ENABLE；反证=AFTER_RESUME adbd_pid 为空或重绑后 pid 改变。H-102 - 内置守护在每次 resume 后自动重绑即可自动恢复 ADB；反证=守护运行但 resume 后 adb 不恢复。
对照组及已知状态: E-104 不重绑 >=60 s offline；E-102 手工重绑 1-3 s 恢复；E-110 suspend 本身不解绑。
唯一因果变量 / 其余组件是否哈希相同: 仅 recovery ramdisk 内的 init.recovery.usb.rc 与 /sbin/udc_adb_guard.sh 变化；kernel Image 0cdfa3fb... 与 dtbo 67523e7b... 全程不变；boot/vbmeta 未写。
原厂/实验镜像 SHA-256 与大小: 见 evidence e112_e116_guard_cycles.txt（E-116 ced4388f...，当前在机）。
构建环境、命令、退出码: 本地 repack_recovery_ramdisk_qin.py + pack_bootimg_qin_full.py + avbtool add_hash_footer（fixed salt c3e93496...，SHA256_RSA4096，keys/sign.pem）；REPACK/PACK/verify 均 RC=0。
操作与真实设备身份/分区（脱敏）: Qin 2 Pro recovery；`echo platform > /sys/power/pm_test; echo mem > /sys/power/state`；仅写 recovery 分区。
预期结果: 每轮 resume 后守护检测到新的 PM suspend exit，重绑 UDC，host 2-3 s 内重枚举并恢复 adb；adbd pid 不变。
实际观察与完整日志链接: E-112 判别 adbd_pid=299 前后相同；E-114 十轮 rc=0 且守护 10 次重绑、无循环；E-116 三轮 rc=0 delta_ms≈5478，host 每轮自动恢复。
结论: PASS（H-103 CONFIRMED；H-102 CONFIRMED 于 recovery-only 环境；守护 v5 = E-116）
替代解释 / 局限: 仅 recovery(TWRP) 环境；未测 Android 用户态 adbd；rebind 带来 2-3 s 断链；aborted-suspend 跳过分支未在真实 abort 上复现（12 MB 脏页未触发阈值）；adb 恢复以 host 枚举为准，未验证重绑期间 adbd 无数据丢失。
回退结果: 可刷 E-097 56a63bd4...（无守护）或 E-056 bd31e489...；boot/vbmeta 不动。
下一步: 在 Android 用户态验证同一守护思路（需改写为 Android sepolicy 域名或由 init 触发）；把 E-116 作为 P4 可达性候选纳入交付文档。
