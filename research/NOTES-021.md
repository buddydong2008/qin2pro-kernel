# NOTES-021 — E-021：Windows ADB 空序列号根因与 scheme B 签名 recovery+vbmeta 候选（2026-12-20）

```text
实验 ID / 日期 / 当前 commit: E-021 / 2026-12-20 / f0c472c8ace6359c0803ba120489ee6e2dd6691a（E-020）
主假设及可证伪条件: H-032 — Windows adb 在 Qin USB gadget 序列号为空时丢弃 ADB interface（trace: cannot get serial number 87）；向 configfs serialnumber 写入非空 ro.serialno 后 Windows adb 应恢复正常。反证：serial 已非空仍无法上线，或 serial 为空时 Windows adb 正常。H-033 — 以 sign.pem 重签 recovery 并生成只把 recovery chain 公钥换成 sign.pem、其余 10 个 descriptor 保持的 vbmeta，可得到结构/签名自洽的 scheme B 包；bootloader 接受性待实机，反证为静态校验失败或 descriptor 意外变化。
对照组及已知状态: 当前 TWRP recovery（sha 44d3c87c…，AVB footer 公钥 29dc6574…，original image size 31,309,824）与 active vbmeta（qin2pro-local/work/vbmeta-pull.img sha 2c4b4561…，顶层公钥 7728e30f…，11 chain descriptors）。Windows 修复前 adb devices -l 为空，但 MTP 正常、ADB interface PnP problem 0。
唯一因果变量 / 其余组件是否哈希相同: (A) Windows ADB：只读观察 serialnumber 空与 Windows adb 丢弃；运行时修复只写入 configfs serialnumber（设备临时脚本已删除），未改内核/分区/系统文件。(B) 签名：recovery payload 前缀与 E-019 unsigned 逐字节相同，仅追加 AVB footer；vbmeta 仅 auth、recovery descriptor 公钥、DHTB hash 改变，其余 10 个 chain descriptor 与 header 字段相同。
原厂/实验镜像 SHA-256 与大小: E-019 unsigned recovery 41,943,040 B sha256 dd55fa68632ec2914327a6a2612b9ef0c1d1fbb09c9ab6aecbd10516e76bbb09；E-021 signed recovery 41,943,040 B sha256 80a1367160ca92aa7530d756d1e886d7e5d340f51003aa3ada6fd9a98ab484f9；E-021 vbmeta 1,048,576 B sha256 b8e0bf43a1dc5f10947d152088cd98b6c84e2427442c4256abb826d4d1e429a2。以上均为私有候选/产物，不入公库。
构建环境、命令、退出码: 未做内核构建。Pi 上 python3 + avbtool.py 1.3.0（Windows 上 avbtool extract_public_key 因找不到 openssl 失败，改在 Pi /usr/bin/openssl 执行）；recovery add_hash_footer 与 vbmeta make_vbmeta_image 退出码 0；verify_image 对 vbmeta（带 11 个 --expected_chain_partition）与 recovery 均 RC=0。
操作与真实设备身份/分区（脱敏）: 设备 Qin 2 Pro s9863a1h10（序列号不入库），Android 11 GSI（Phh-Treble vanilla）+ Magisk；Windows adb 37.0.0-14910828。对设备的操作仅为 root 读取/写入 configfs serialnumber 文件并在验证后删除 /data/local/tmp/qin_fix_serial.sh；未写任何块设备/分区，未刷写，未重启，未进 fastboot。
预期结果: Windows ADB 在 serialnumber 非空后上线并获得授权弹窗；avbtool 验证新 vbmeta 顶层签名、11/11 chain descriptor，recovery footer/hash 全部通过；实机 TWRP 能否被展讯 bootloader/AVB 接受仍未知。
实际观察与完整日志链接: 见 research/evidence/2026-12-20/e021_windows_adb_serial_rootcause.txt、e021_scheme_b_signing.txt；工具原始输出在 logs/E-021/（verify_summary.txt、structural_check.txt、recovery_footer_compare.txt、new_recovery_footer_info.txt、orig_twrp_footer_info.txt、README.md、SHA256SUMS）。
结论: PASS（Windows ADB 空序列号根因已由 trace + 修复后行为确认；scheme B 产物静态签名/结构验证通过）；实机刷写/启动/AVB 接受性/TWRP USB 运行时 NOT_TESTED。
替代解释 / 局限: Windows ADB 失败发生在 ADB 用户态 serial 查询，不是 Windows USB 枚举或线缆（PnP MTP/ADB interface 均正常）；Linux adb 对空序列号容忍并显示 (no serial number)。scheme B 未验证展讯 bootloader 是否要求 DHTB trailer 之外的校验、flags=2 的实际行为、vbmeta 写入失败/断电恢复；方案 B 同时写 recovery+vbmeta，boot 镜像不写但共享 vbmeta 的 boot chain descriptor 必须保持不变。未找到 64ed81bb 私钥的既有结论不变。
回退结果: 未改设备分区，无需分区回退；已删除设备端临时 serial 修复脚本。原 TWRP recovery（44d3c87c…）与 active vbmeta（2c4b4561…）备份保留在本地/Pi。
下一步: (1) 将本实验记录入库并推送；(2) 用户确认恢复链与明确写 recovery+vbmeta 的操作窗口后，使用可用的 Windows fastboot 路径写入 E-021 signed recovery 与 vbmeta（boot 不动），重启到 recovery 实测 USB ADB/触控/挂载，并准备好原 recovery+vbmeta 回退镜像与恢复路径；(3) 实机验证成功后再将该 ConfigFS 修复迁回自研内核启动链。
```

## 1. Windows ADB 空序列号（H-032，CONFIRMED，运行时修复）
- 现象：Windows 上同一根线 MTP 正常，`adb devices -l` 为空。PnP 显示 Qin 复合设备 `VID_1782&PID_4002` 的 MTP 接口 MI_00 为 WPD、ADB 接口 MI_01 为 `Android Composite ADB Interface`（provider OPLUS，oem54.inf，WinUSB 11.0.0.0，problem 0）。
- trace：`usb_windows.cpp:571 adding a new device ...` 后 `usb_windows.cpp:603 cannot get serial number: 参数错误。 (87)`，随后 `usb_windows.cpp:442 usb_cleanup_handle`，设备被循环丢弃。
- 设备侧：`sys.usb.config=mtp,adb`、`sys.usb.state=mtp,adb`、`sys.usb.configfs=1`、`sys.usb.ffs.ready=1`、`init.svc.adbd=running`、`ro.adb.secure=0`；`/config/usb_gadget/g1/strings/0x409/serialnumber` 实际内容长度 1 字节（仅换行）。`ro.serialno`/`ro.boot.serialno` 有值，vendor init `/vendor/etc/init/hw/init.s9863a1h10.usb.rc:9` 虽有写 `$ro.serialno` 的行，但运行时 gadget 文件为空。
- 修复：root 把 `ro.serialno` 写入该 configfs serialnumber 文件；首次写 UDC 绑定返回 EBUSY，随后 Android 框架自动重新绑定 UDC；Windows 弹出 USB 调试授权并正常上线。2026-12-20 复查 serialnumber 内容长度 20 字节、`mtp,adb`、adbd running、Windows `adb devices -l` 可见 Qin。临时脚本 `/data/local/tmp/qin_fix_serial.sh` 已删除。
- 机制对照：Linux adb 允许空 USB serial，并在设备列表打印 `(no serial number)`；Windows adb 调用 WinUSB/AdbWinApi 查询 serial，失败即清理句柄。这是 adb 平台实现差异，不是 USB 枚举/线缆问题，也与 Pi 侧旧线枚举失败是独立层。
- 边界：只验证当前 Windows 主机与该设备；序列号值不写入仓库；未重启、未刷写。该写入是运行时 configfs 修复，重启后 gadget 重建时 serialnumber 是否仍为空未验证；持久化需在 vendor init 时序/权限或内核 gadget 路径中修复，列入后续。

## 2. scheme B 签名 recovery 与 vbmeta（H-033，静态 PASS）
- 输入：active vbmeta `qin2pro-local/work/vbmeta-pull.img`（1,048,576 B，sha `2c4b4561…`）；E-019 unsigned recovery（sha `dd55fa68…`，41,943,040 B）；`sign.pem`（私有，AVB 公钥 `2597c218…` / `7728e30f…`）。
- **DHTB trailer 发现**：active vbmeta 分区前 14,336 B 为 vbmeta struct，末尾 512 B（offset 1,048,064）为 `DHTB` trailer：magic `DHTB`、version=1、offset 8..39 为前 16,384 B 的 SHA-256、offset 48 为 LE `0x4000`、其余 0。pulled vbmeta 的 trailer sha 为 `9efa73b2…`，公式重建逐字节一致；PAC `extracted/vbmeta.img` 同样存在（hash `7a68b2a1…`）。该 trailer 是否由 bootloader 强制校验 UNKNOWN。
- recovery：payload 到 31,277,056 B（kernel 17,357,464 + ramdisk 13,908,212 + recovery_dtbo 5,933，page 2048），后续全零；`avbtool add_hash_footer --partition_size 41943040 --partition_name recovery --algorithm SHA256_RSA4096 --key sign.pem --rollback_index 0 --flags 0 --salt 792b4a012f9b1a7f2b94791ee5cfbacf36eb26c65cd69bb9eb8df7a04ca05164 --internal_release_string 'avbtool 1.1.0'`，输出 `recovery-qin2pro-e021-signed.img`（sha `80a13671…`）；footer original size 31,277,056、pubkey sha1 `2597c218…`、digest `eb3b4787…`、release 1.1.0。payload prefix 与 unsigned 一致，尾部原全零。
- vbmeta：从 active vbmeta 提取 11 个 chain 公钥；用 avbtool 1.3.0 以 sign.pem 生成新 struct，`--flags 2 --rollback_index 0 --internal_release_string 'avbtool 1.1.0'`（实际值为 `avbtool 1.1.0`），chain 顺序保持 boot(1)/system(3)/vendor(4)/product(10)/dtbo(9)/recovery(2)/l_modem(5)/l_ldsp(6)/l_gdsp(7)/pm_sys(8)/dtb(11)，其中 recovery 使用 sign.pem 公钥，其余 10 个使用 active vbmeta 原公钥。新 struct 14,336 B sha `77f9b70e…`。
- 组装：struct + 零填充至 1,048,064 + 新 DHTB trailer（SHA-256(first 16,384)=`9f1bd24b…`，version 1，size 0x4000）→ `vbmeta-qin2pro-e021.img` 1,048,576 B sha `b8e0bf43a1dc5f10947d152088cd98b6c84e2427442c4256abb826d4d1e429a2`。
- 结构差分：header 全同（algorithm 2、rollback 0、flags 2、release 1.1.0、libavb 1.0、descriptor 11）；descriptor 0–4、6–10 逐字节相同；recovery 仅公钥变化（29dc6574…→2597c218…）；DHTB magic/version/size 同，reserved 0；分区差异 1,595 字节仅在 auth block、recovery 公钥区、DHTB hash 区。
- 验证：`verify_image --image vbmeta-qin2pro-e021.img --key sign.pem` + 11 个 `--expected_chain_partition` → `Successfully verified SHA256_RSA4096 vbmeta struct`、11/11 `chain partition descriptor matches expected data`、RC=0。`recovery.img`（在 verify 目录命名）`verify_image --key sign.pem` → footer + SHA256_RSA4096 struct + sha256 hash of 31,277,056 B 全部成功、RC=0。
- 产物位置（私有，不入库）：`qin2pro-local/E-021/recovery/recovery-qin2pro-e021-signed.img`、`qin2pro-local/E-021/vbmeta/vbmeta-qin2pro-e021-img`（实际文件名 `vbmeta-qin2pro-e021.img`）及 Pi `/home/pi/qin2pro-e021/`；本地 `qin2pro-local/E-021/SHA256SUMS.txt`。

## 3. 结论与边界
- A：空序列号是 Windows adb 丢弃 ADB interface 的直接原因，向 configfs 写入非空序列号后已实测恢复（CONFIRMED，运行时）。
- B：scheme B 的 recovery 与 vbmeta 在 AVB 静态格式/自洽签名层面全部通过，且除 recovery chain 公钥外未改动任何 descriptor（CONFIRMED，静态）。
- 未验证：展讯 bootloader 是否接受重签 vbmeta、DHTB trailer 的强制校验、flags=2 行为、写入恢复链风险、TWRP ConfigFS USB 运行时（H-030/H-033 runtime OPEN）。未写/刷写/重启设备，未进 fastboot。
- 用户 m04849 的恢复链要求仍有效：刷写前需设备处于可恢复状态并明确写 recovery+vbmeta 的授权/窗口；boot 镜像不写。

## 4. 2026-12-22 重启后持久化验证（Windows ADB serial）
- 重启后实测 `serialnumber` 再次为空（1 B newline），确认 E-021 的运行时写入不持久。
- 已安装设备端 `/data/adb/service.d/92-qin-usb-serial.sh`（root:root 0755，内容与仓库 `scripts/qin_usb_serial_service.sh` 相同）：等待 `sys.boot_completed=1` 与 `/config/usb_gadget/g1` 就绪，将 `ro.serialno` 写入 `strings/0x409/serialnumber`，再 `echo > UDC` 触发重新枚举；若 UDC 未自动回绑则写回 `/sys/class/udc` 控制器名。
- 重启验证：`adb reboot` 后脚本日志 `serialnumber written (len 19)` / `done UDC=musb-hdrc.0.auto`；`sys.boot_completed=1`；Pi `adb devices -l` 显示 `Qin2ProSM… device usb:1-1.2`（序列号值不入库）；`SERIAL_LEN=20`（19 字符+换行）、`UDC=musb-hdrc.0.auto`。
- 边界：该脚本位于 /data，删除即可回退，不改 `/vendor`、`/boot`、`/recovery`；Windows 端重启后未换插复测（当前接 Pi USB），Windows adb 行为待换插 Windows 确认。
- 不通过 Magisk 的持久化需改 `/vendor/etc/init/hw/init.s9863a1h10.usb.rc`（现有 `on init write … serialnumber $ro.serialno` 实测未生效，可移至更晚触发；属永久 /vendor 改动且 vendor 在 AVB 链内，未做）或改内核/恢复 ramdisk。TWRP 无 ADB 的根因是 legacy `android_usb` init 与内核仅 `CONFIG_USB_CONFIGFS` 不匹配，不是序列号；E-019 候选已含 configfs gadget 与 `serialnumber qin2pro`，待方案 B 刷写验证。

- 2026-12-22 Windows 复测：重启后把 USB 换插到 Windows，`C:/platform-tools/adb.exe devices -l` 列出 Qin `device product:treble_arm64_bvN model:Phh_Treble_vanilla device:phhgsi_arm64_ab transport_id:2`；`getprop sys.boot_completed`=1；`SERIAL_LEN=20`。确认 Magisk service.d 持久化在 Windows adb 37.0.0-14910828 下生效（序列号值不入库）。

## 5. 2026-12-22 方案 B 状态复核
- 复核候选文件仍存在且哈希一致：signed recovery `80a13671…`（41,943,040 B，AVB footer pubkey sha256 `7728e30f…`）、new vbmeta `b8e0bf43…`（1,048,576 B，recovery descriptor pubkey sha256 `7728e30f…`，其余 10 个 descriptor 不变）。
- 复核 active vbmeta（`2c4b4561…`）recovery/boot chain descriptor 公钥均为 `64ed81bb…`；E-021 将 recovery descriptor 改为 sign.pem 公钥 `7728e30f…`，boot descriptor 保持 `64ed81bb…`。
- 用户已确认 recovery→Android 重启循环可用（m11038）；Windows fastboot.exe 37.0.0-14910828 已存在；当前设备在 Windows Android 模式，尚未进 bootloader 做 fastboot 只读探测。实机写入窗口仍待用户明确指令。

## 6. 方案 B 回退矩阵（2026-12-22）
- fastboot 可用：刷回原 recovery（`44d3c87c…`，41,943,040 B）与原 vbmeta（`2c4b4561…`，1,048,576 B），逐字节恢复。
- 写入中断/仍停留在 fastboot、或新 vbmeta 导致启动失败但 fastboot 可进：同上。
- fastboot 不可进：Pi `spd_dump` 支持 `write_part`，国内/国际 PAC 与 ResearchDownload 可用；下载模式仅写 recovery+vbmeta 的路径未实机验证，整包 PAC 涉及重分区/NV 风险。
- 建议预检：先做一次只读 fastboot 往返（`adb reboot bootloader` → `fastboot devices/getvar` → `fastboot reboot`），确认救援通道；写入前核对当前分区 sha256 与备份一致；一次会话写 recovery+vbmeta，不中途重启；先重启 Android 验证 boot，再进 recovery 测 TWRP。

## 7. 2026-12-22 方案 B 首次实机尝试中断记录
- 写入前核对：设备 `/dev/block/by-name/recovery` sha256 `44d3c87c…`、`vbmeta` sha256 `2c4b4561…`，与备份一致。
- `adb reboot bootloader` 成功；Windows `fastboot devices` 返回 `Qin2ProSM… fastboot`；该 bootloader 对 `getvar current-slot`/`partition-size:*`/`getvar all` 返回空值，`oem device-info` 返回 `FAILED (remote: 'unknown cmd.')`，`fastboot reboot` 尚未测试。
- 发出 `fastboot flash recovery …` + `fastboot flash vbmeta …` 后，工具调用被中断；Windows 于 2026-12-22 07:18:27 重启（事件日志 07:17:55 停止/07:18:40 启动，未见 6008/41 记录，触发原因未确认）。
- 重启后复查：Qin 已启动 Android 11（Phh-Treble vanilla，`sys.boot_completed=1`），Windows ADB 在线；设备端 `sha256sum /dev/block/by-name/recovery` 仍为 `44d3c87c…`，`vbmeta` 仍为 `2c4b4561…`。结论：本次 flash 未写入任何分区，设备保持原状态；方案 B 仍未实机验证。

## 8. 2026-12-22 方案 B 实机写入：先 vbmeta 后 recovery 成功
- 第二次尝试（先刷 recovery）结果：`fastboot flash recovery` 在写入阶段挂起 120 s 被超时终止；设备仍停留 fastboot 但 `fastboot devices` 变为 `????????????`，命令通道无响应；用户长按电源重启后回到 Android 11，分区哈希仍为原厂 `44d3c87c…` / `2c4b4561…`，确认未写入。
- 联网核实（Hovatek）：Unisoc/Spreadtrum SC9863A 的 fastboot 对镜像有签名/AVB 校验；`fastboot flash recovery` 卡在 `Writing 'recovery'` 的公开案例（Itel L6005 SC9863A）答复为 TWRP 必须签名并使用 custom signed vbmeta；Hovatek 教程明确要求先把 custom signed vbmeta 刷入，否则设备不会接受新签名的 recovery。来源：https://www.hovatek.com/forum/thread-32674.html 、https://www.hovatek.com/forum/thread-32664.html 、https://www.hovatek.com/forum/archive/index.php/thread-46895.html 、https://www.hovatek.com/forum/post-244165.html 。
- 按“先 vbmeta 后 recovery”执行（boot 未写）：`fastboot flash vbmeta vbmeta-qin2pro-e021.img` → `Sending 1024 KB OKAY [0.044s]`、`Writing OKAY [0.377s]`、RC=0；随后 `fastboot flash recovery recovery-qin2pro-e021-signed.img` → `Sending 40960 KB OKAY [1.758s]`、`Writing OKAY [1.604s]`、RC=0。两条命令均出现 fastboot 客户端提示 `Warning: skip copying … image avb footer (… partition size: 0, …)`，因该 bootloader 不返回 `partition-size`；镜像仍按完整大小发送。
- 重启 Android：ADB 在线（`Qin2ProSM2001021418`，Phh-Treble vanilla，`sys.boot_completed=1`，`ro.boot.verifiedbootstate=green`）；设备端 `sha256sum` 实测 `recovery=80a1367160ca92aa7530d756d1e886d7e5d340f51003aa3ada6fd9a98ab484f9`、`vbmeta=b8e0bf43a1dc5f10947d152088cd98b6c84e2427442c4256abb826d4d1e429a2`，与 E-021 产物一致。结论：方案 B 的写入与 Android 启动已 PASS。
- `adb reboot recovery` 后等待约 2 分钟：Windows `adb devices` 为空、`fastboot devices` 为空、PnP 未见 `VID_18D1/VID_1782/VID_0000` 设备；TWRP 是否已启动、屏幕内容、USB gadget 是否枚举待用户观察；TWRP 运行验证状态 UNKNOWN。
- 回退路径仍有效：fastboot 可用时刷回原 recovery `44d3c87c…` 与原 vbmeta `2c4b4561…`（逐字节恢复）。

## 9. 2026-12-22 TWRP 实机启动与 USB ADB 根因（H-030 runtime 部分证实）
- 用户等待后确认 TWRP 界面已出现；随后 Windows 侧 `adb devices` 为空、`fastboot devices` 为空、PnP 无 Qin 设备。
- TWRP Terminal 实测：`sys.usb.config=mtp,adb`、`sys.usb.configfs=1`、`sys.usb.controller=musb-hdrc.0.auto`、`sys.usb.ffs.ready=1`、`sys.usb.state` 为空；configfs 已挂载，`/config/usb_gadget/g1` 与 `/sys/class/udc/musb-hdrc.0.auto` 均存在；`ps | grep adbd` 无输出。
- 在 TWRP Terminal 执行 `setprop sys.usb.config adb` 后：`sys.usb.state=adb`，UDC state=`configured`；Windows 立即出现 `qin2pro recovery model:qin2pro`，PnP 为 `VID_18D1&PID_4EE7` ADB Interface。
- `adb shell` 只读确认：`uid=0(root)`、TWRP 3.5.0_9-20210125、内核 `4.4.147 #1 SMP PREEMPT Fri Jul 24 10:14:27 CST 2020 aarch64`、`adbd` 进程运行；dmesg 显示 `/init.recovery.usb.rc:39` 与 `:42` 被触发，gadget `high-speed config #1: b`、`USB_STATE=CONFIGURED`。
- 根因：E-021 ramdisk 的 `/sbin/recovery` 内含 `mtp,adb` 与 `sys.usb.config` 字符串；TWRP 启动后把 `sys.usb.config` 写成 `mtp,adb`，而当前 `init.recovery.usb.rc` 的两条 trigger 只匹配 `sys.usb.config=adb`，因此 `adbd`/UDC 绑定动作未命中。手动改成 `adb` 即恢复 ADB，证明 E-019 的 ConfigFS gadget 路径本身可用。
- 证据：`research/evidence/2026-12-22/e021_twrp_usb_runtime.txt`。持久化修复需让 init 规则同时匹配 `mtp,adb`（或阻止 TWRP 改写），重打包并签名新 recovery 后只刷 recovery（vbmeta 公钥不变）再验证；在用户明确授权前不刷写。
