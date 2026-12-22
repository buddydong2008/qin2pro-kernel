# NOTES-042 — E-042：TWRP USB ADB 持久化修复（init.recovery.usb.rc 匹配 mtp,adb）

> 编号说明：NOTES-041 曾将 E-042 预留给 MIR3DA 剩余函数分析；因用户 m11536 授权的 TWRP USB ADB 持久化优先执行，本实验占用 E-042，后续 MIR3DA 实验顺延为 E-043。

## 实验 ID / 日期 / 当前 commit
- 实验 ID：E-042（2026-12-22）。
- 项目仓库起点 HEAD：`88f601ca7b5e13675a6c1b81884dd1800183e904`（main）。
- 设备：Qin 2 Pro，TWRP 3.5.0_9-20210125，ADB 序列号 `qin2pro`（脱敏），recovery=/dev/block/mmcblk0p3，vbmeta=/dev/block/mmcblk0p34。

## 主假设及可证伪条件
H-053：TWRP 启动后把 `sys.usb.config` 设为 `mtp,adb`，而 E-021 ramdisk 的 `/init.recovery.usb.rc` 只在 `sys.usb.config=adb` 时启动 adbd/绑定 UDC，导致自动 ADB 不工作。仅在 rc 中增加匹配 `mtp,adb` 的等价 trigger 后，TWRP 应在无手工 `setprop` 的情况下自动拉起 adbd、绑定 configfs UDC 并被 Windows adb 识别。反证：重启进 TWRP 后 `sys.usb.state` 不是 `adb`、UDC 非 `configured`、adbd 未运行，或 Windows `adb devices` 不出现 recovery。

## 对照组及已知状态
- 对照：E-021 signed recovery（sha `80a13671…`）能启动 TWRP，触控/挂载正常；TWRP 设置 `sys.usb.config=mtp,adb` 后无 ADB；手工 `setprop sys.usb.config adb` 可立即恢复 ADB（NOTES-021 §9）。
- vbmeta 已是方案 B 自定义 vbmeta（sha `b8e0bf43…`），recovery chain 公钥已为 sign.pem；boot 未写（sha `e0a0a46c…`）。

## 唯一因果变量 / 其余组件是否哈希相同
- 唯一变量：ramdisk 内 `/init.recovery.usb.rc`（2672 B sha `108338e5…`），新增两条匹配 `sys.usb.config=mtp,adb` 的 trigger（line 42-43 启动 adbd；line 51-55 绑定 ffs.adb 并写 UDC）。
- 其余保持：kernel sha `d33c86fa…` 与 recovery_dtbo sha `67523e7b…` 与 E-021 相同；vbmeta 未写，保持 `b8e0bf43…`；boot 未写，保持 `e0a0a46c…`。

## 原厂/实验镜像 SHA-256 与大小
- E-042 signed：`recovery-qin2pro-e042-signed.img`，41,943,040 B，sha256 `be7c24f361370637434b79f44a4356486e5d71d6a1e0d3dc448ffc809e5e842e`。
- E-042 payload（AVB 签名前）：31,277,056 B，sha256 `627e0d49fdf0a0f4c52d046e8d1b2b7dcfb8b8967138d85814afeeef6fb25279`。
- E-042 unsigned padded：41,943,040 B，sha256 `86158632a1881ed8eccb5b388b5d703b643aaa3693fb9c90b6fc004dd35b4400`。
- E-021 signed（对照）：41,943,040 B，sha256 `80a1367160ca92aa7530d756d1e886d7e5d340f51003aa3ada6fd9a98ab484f9`。

## 构建环境、命令、退出码
- Windows Python 3.14 + avbtool 1.3.0 + Git for Windows OpenSSL 3.5.9（avbtool 子进程调用 openssl 时需把 `C:/Program Files/Git/usr/bin` 放入 PATH；用 inline `PATH=... python ...` 传入，bash `export` 未传给 Windows Python）。
- 打包：`python qin2pro-kernel/scripts/pack_bootimg_qin_full.py --template E-021-signed --kernel <extracted> --ramdisk <new.gz> --out E-042-unsigned` → RC=0；header 仅 ramdisk_size 与 header id 变化，kernel/dtbo 哈希不变。
- 签名：`avbtool add_hash_footer --partition_size 41943040 --partition_name recovery --algorithm SHA256_RSA4096 --key sign.pem --rollback_index 0 --flags 0 --salt 792b4a01… --internal_release_string 'avbtool 1.1.0'` → RC=0；`verify_image --key sign.pem` → RC=0（footer + SHA256_RSA4096 + 31,277,056 B hash 全部通过）。
- 完整日志：`qin2pro-local/E-042/logs/{pack.log,verify.log,device_post_flash.txt}`；静态/设备证据副本见 `research/evidence/2026-12-22/e042_twrp_usb_persist.txt`。

## 操作与真实设备身份/分区（脱敏）
1. TWRP（E-021）ADB 在线，`adb reboot bootloader` → fastboot `Qin2ProSM… fastboot`。
2. `fastboot flash recovery recovery-qin2pro-e042-signed.img` → `Sending OKAY [1.781s]`、`Writing OKAY [1.638s]`、RC=0；`fastboot reboot` → Android ADB 在线。
3. `adb reboot recovery` → 不执行任何手工 `setprop`，约 15 s 后 Windows `adb devices` 自动出现 `qin2pro recovery`。
4. 再从 TWRP `adb reboot` 回 Android，再 `adb reboot recovery` → 约 16 s 自动 ADB 在线，复现。
5. 只读核对分区哈希：recovery=`be7c24f3…`（E-042），vbmeta=`b8e0bf43…`（未变），boot=`e0a0a46c…`（未变）。

## 预期结果
重启进 TWRP 后无需手工操作：`sys.usb.config=mtp,adb`、`sys.usb.state=adb`、UDC=`configured`、adbd 运行，dmesg 显示 `/init.recovery.usb.rc:51` 的 `mtp,adb` trigger 被执行，Windows `adb devices` 列出 recovery。

## 实际观察与完整日志链接
- 实际：`TWRP=3.5.0_9-20210125`，`CONFIG=mtp,adb`，`STATE=adb`，`CONFIGFS=1`，`CONTROLLER=musb-hdrc.0.auto`，`UDC=configured`，`ADBD=root 292 ... adbd`；dmesg 记录 `processing action (sys.usb.config=mtp,adb && sys.usb.configfs=1) from (/init.recovery.usb.rc:42)` 与 `processing action (sys.usb.config=mtp,adb && sys.usb.configfs=1 && sys.usb.ffs.ready=1) from (/init.recovery.usb.rc:51)`，随后 `USB_STATE=CONNECTED`、`high-speed config #1: b`、`USB_STATE=CONFIGURED`。
- 第二次 Android→TWRP 循环同样自动上线（16 s），`CONFIG=mtp,adb`、`STATE=adb`、`UDC=configured`、adbd pid 293。
- 日志：`research/evidence/2026-12-22/e042_twrp_usb_persist.txt`、`qin2pro-local/E-042/logs/device_post_flash.txt`、`pack.log`、`verify.log`。

## 结论: PASS
- H-053 CONFIRMED（运行时）：仅修改 ramdisk 的 init.recovery.usb.rc 即可持久修复 TWRP 自动 USB ADB；无需修改 vbmeta、boot 或内核。
- 同时验证用户 m11536 所述：方案 B 自定义 vbmeta 已接受 sign.pem 后，同私钥重签的 recovery 可直接刷写 recovery，无需再动 vbmeta。

## 替代解释 / 局限
- 只验证了 Windows 主机 + 该 TWRP 3.5.0_9-20210125 + 当前 gadget 序列号 `qin2pro` 的组合；未测其他主机、其他 TWRP 版本或禁用 MTP 的其他路径。
- 未验证 MTP 功能本身（TWRP legacy MTP 仍报错，与本修复无关）；本实验只确认 ADB 自动可用。
- 未测试换密钥/换 vbmeta 的场景；后续同私钥重签 recovery 可直接刷，换密钥仍需按先 vbmeta 后 recovery。

## 回退结果
- 未触发回退；如需回退，可用 E-021 signed recovery（`80a13671…`）同私钥刷回 recovery，vbmeta 仍无需改动。

## 下一步
- 更新项目 AGENTS.md 持久规则：实机操作优先保持可达性、避免不可达状态；记录同私钥 recovery 重签无需改 vbmeta。
- 设备当前在 TWRP 且 ADB 在线；后续按用户安排进行 P3/P4 或返回 Android。