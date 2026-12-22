# NOTES-046 — Bootloop rescue 可行性原型（2026-12-22）

```text
实验 ID / 日期 / 当前 commit: E-046（静态分析与离线原型，非实机写入）/ 2026-12-22
主假设及可证伪条件: H-056 — 可利用 Android BCB（misc 分区 command=boot-recovery）让 stock U-Boot 在多次失败启动后自动进入 TWRP；若 U-Boot 不读取 misc 或 boot-recovery，则否证。
对照组及已知状态: 设备当前在 TWRP recovery，ADB 在线（qin2pro recovery）；misc 1 MiB，首 128 B 与 offset 2048 处 32 B 均为 0；U-Boot 备份位于 Pi `/home/pi/spd-tools/qin2pro/device-backup/raw/small/uboot`。
唯一因果变量 / 其余组件是否哈希相同: 未写入设备；未修改任何分区。
原厂/实验镜像 SHA-256 与大小: 未构建镜像；离线模块 zip `qin2pro-kernel/device/rescue/qin2pro-rescue-v0.1.0.zip`（约 5.5 KB）。
构建环境、命令、退出码: 离线写 Magisk 模块 `device/rescue/qin2pro-rescue/{module.prop,post-fs-data.sh,service.sh,README.md}`；`sh -n` 两个脚本 PASS；在设备 `/tmp` 只读验证 BCB 编码命令（未写 misc）。
操作与真实设备身份/分区（脱敏）: 只读 `adb shell` 读取 `/dev/block/by-name/misc` 首 128 B；只读 `strings` 扫描 Pi 上 uboot 备份；未写任何块设备。
预期结果: U-Boot 含 misc/BCB recovery 读取逻辑且无 bootcount；TWRP toybox dd 不支持 conv=notrunc，需要构造完整 32 字节命令字段。
实际观察与完整日志链接: U-Boot 字符串含 `bootcmd=cboot normal`、`bootdelay=0`、`get_recovery_message`、`set_recovery_message`、`boot-recovery`、`recovery, fastboot, dloader, charge, normal, vlx, caliberation.`；未见 `bootcount`/`altbootcmd`。TWRP `/tmp` 测试 `dd conv=notrunc` 输出 `dd: conv option disabled`；改为 `printf boot-recovery` + 19 个 NUL 生成 32 B 块后回读 13 B 为 `boot-recovery`。
结论: PASS（静态/离线原型）；H-056 部分成立（U-Boot 有 BCB recovery 入口、无 bootcount 支持）；runtime NOT_TESTED。
替代解释 / 局限: 用户态计数只能覆盖进入 Magisk post-fs-data 的启动循环（/data 已挂载、Android 框架崩溃/卡死）；内核早期挂起、/data 挂载失败、TWRP 自身挂起不计入。真正覆盖内核挂起需 U-Boot bootcount 改造（写 uboot/uboot_bak，属高风险，需明确授权与 BROM 救砖验证）。
回退结果: 未触发；模块未安装。
下一步: 获得授权后在设备安装模块并做受控测试（先备份 misc，观察 boot_count/rescue.log）；再决定是否研究 U-Boot bootcount。
```

## 原型设计

- `post-fs-data.sh`：每次启动计数；达到 `QIN2PRO_RESCUE_MAX_BOOTS`（默认 3）时备份 misc 到 `/data/adb/qin2pro-rescue/misc.backup`，向 misc 前 32 字节写入 BCB `boot-recovery`，回读验证后 `setprop sys.powerctl reboot`。
- `service.sh`：等待 `sys.boot_completed=1`，稳定 60 s 后把计数清零。
- 安装前需确认设备有 Magisk（boot ramdisk 已含 Magisk 文件），安装后不改 boot/recovery/vbmeta。
- 关键限制（用户 m12393 指出）：内核不符合/早期 panic/挂死时，init 与 Magisk `post-fs-data` 均未执行，计数不会增加，fallback 不会触发；E-043 这类内核启动失败不在本模块覆盖范围。真正覆盖需 U-Boot 在每次启动早期读写持久 bootcount，Android 成功启动后由用户态清零。

## 证据

- 设备 `misc` 首 128 B：全 0；offset 2048 32 B：全 0。
- U-Boot 备份 strings 扫描：见上；`/build/proj/qin2/u-boot15/...` 路径存在，但本地无 U-Boot 源码。
- 设备 `/tmp` BCB 编码验证：`GOT=boot-recovery`（32 B 块，前 13 B 为命令，后 19 B 为 0）。