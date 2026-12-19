# NOTES-019 — E-019：从公开 TWRP 设备树溯源 Qin 2 Pro，定位 USB 根因并静态生成 ConfigFS 修复候选（2026-12-20）

```text
实验 ID / 日期 / 当前 commit: E-019 / 2026-12-20 / 5a421793067a6811e05f2d1244067cf2984003df（E-018）
主假设及可证伪条件: H-030 — 当前 TWRP 触控/挂载正常但 USB 完全不工作，是因为 ramdisk 的 init.recovery.usb.rc 驱动已不存在的 legacy android_usb（/sys/class/android_usb/android0），而内核仅有 CONFIG_USB_CONFIGFS=y；改用 ConfigFS（g1/ffs.adb、musb-hdrc.0.auto）并设 sys.usb.config=adb 后应能枚举 ADB。可证伪条件：设备上 USB 仍无枚举、adbd 未启动、ffs.ready 不置位或写 UDC 失败。
对照组及已知状态: 当前 Qin 2 Pro TWRP recovery（Pi /home/pi/spd-tools/qin2pro/device-backup/raw/small/recovery，41,943,040 B，sha256 44d3c87c245a04acf5528f095657b840ad9b10bb364be457ef2cb821d55f107e）；用户现场确认触控和分区挂载正常，USB 完全不工作。
唯一因果变量 / 其余组件是否哈希相同: 仅破坏性变量为 recovery ramdisk 的两个文件：init.recovery.usb.rc（替换为 ConfigFS 版本）与 prop.default（sys.usb.config mtp→adb）。kernel（d33c86fa…）、recovery_dtbo（67523e7b…）、header 固定字段与模板一致（diff 仅 ramdisk_size offset 16/17、header id 576..595、recovery_dtbo_offset 1637）。
原厂/实验镜像 SHA-256 与大小: 实验候选 recovery-qin2pro-e019-twrpconfigfs-unsigned.img，41,943,040 B，sha256 dd55fa68632ec2914327a6a2612b9ef0c1d1fbb09c9ab6aecbd10516e76bbb09；无 AVB footer。
构建环境、命令、退出码: Pi（aarch64，10.144.144.2）本地静态打包，未做完整 TWRP/AOSP 构建。magiskboot unpack 原 recovery RC=0；magiskboot cpio extract/add/test RC=0；magiskboot compress=gzip RC=0；gzip -dc sha 与 ramdisk.cpio 一致；pack_bootimg_qin_full.py --template recovery-current-twrp.img --kernel kernel --ramdisk ramdisk-new.gz --out … 退出码 0；magiskboot unpack 候选 RC=0，cpio extract RC=0。
操作与真实设备身份/分区（脱敏）: 无实机操作；未写/刷/重启任何分区，未进 bootloader/fastboot（仅查询 Pi 侧，Qin 不在线）。用户报告先前进过 fastboot（18d1:0fff），但 2026-12-19T18:57:28Z Pi 上 lsusb 无 Qin/Google/Spreadtrum，fastboot devices 空，192.168.1.147 ping 失败，adb 只有 PLK110。
预期结果: 若 H-030 成立，在具备 fastboot/可用刷写链后把该候选（经合适 AVB 签名流程）写入 recovery，重启到 recovery 应能在 Pi 上枚举 18d1:4ee7（或 18d1:0fff 之后正常 gadget）并通过 adb 连接，TWRP 触控/挂载不受影响。
实际观察与完整日志链接: 静态证据见 research/evidence/2026-12-20/e019_usb_root_cause.txt、e019_twrp_device_tree_sources.txt、e019_candidate_build.txt；完整日志在 logs/E-019/（pack.log、unpack.log、cpio.log、verify_summary.txt、ramdisk_prop.diff、device_state.txt、new_init.recovery.usb.rc、device_tree_sha256.txt、SHA256SUMS）。
结论: PASS（仅静态构建/打包/根因证据与设备树重建）；实机 USB 功能 NOT_TESTED。
替代解释 / 局限: 仅静态推断，未实测；ConfigFS gadget 创建可能在 init 脚本阶段遇到 mount/时序/SELinux 或 sysfs 权限差异；TWRP 的 UI/其它 init 片段可能改写 sys.usb.config；adbd 是否设置 sys.usb.ffs.ready 未实测；仅修复 ADB，不含 MTP/OTG/大容量存储。AVB 要求：候选无 footer，不能直接刷入当前 64ed81bb recovery chain；需先完成 Plan B（重签 vbmeta+recovery）或 dis_avb 路线，且等待用户授权。
回退结果: 未改设备，无需回退；Pi 上保留原 TWRP recovery 副本 recovery-current-twrp.img。
下一步: (1) 用户让 Qin 重新在 Pi 上以 fastboot 可见（换线/直插/确认驱动）；(2) 在刷写前构建并验证 Plan B 签名 vbmeta+recovery（仅改 recovery chain descriptor，boot descriptor 不变；boot 镜像不写）；(3) 用户明确授权后只写 recovery 和 vbmeta，先做最小启动/ADB 实测，失败则按恢复链回退；(4) 成功后可把 ConfigFS 修复迁回自编内核启动链。
```

## 1. 设备树溯源
- 匹配公开仓库：https://github.com/depesh1977/Xiaomi-Qin-2 ，路径 `Qin/qin2pro`，commit `5365714a2194757ef29e0d7323f73803dab2deec`（2021-01-25 23:57:55 +0300）；全历史 4 个提交，本实验前无 Qin 2 Pro 专属完整 TWRP 源码树公开。
- 字节级匹配：上游 `prebuilt/zImage` sha256 `d33c86fad5cb1f025fdbd3a120adc5abf1227aac5779666c068f6d8542b761d4` 与当前 TWRP 解包 kernel 相同；上游 `prebuilt/dtbo` sha256 `67523e7baa3a6f5a1ccacb52f8844c3c339fd46d83b37909a28ddad19fb155af` 与当前 recovery_dtbo 相同；`prebuilt/recovery.fstab` 与当前 ramdisk `etc/recovery.fstab` 仅 CRLF/两行空格差异，分区条目一致。
- 上游仓库实际还有 `recovery/root/` 文本文件（init.recovery.SC9863A.rc、ueventd*.rc、sbin/load_modules.sh、vendor/manifest.xml、compatibility_matrix.xml），当前 ramdisk 已包含这些文本文件（sprd_vibrator.ko 未包含）；说明 TWRP 构建设备树时自动拷贝 `recovery/root`，新增修复不需要 PRODUCT_COPY_FILES 机制。
- 上游 prebuilt 与 vendor keymaster 二进制（zImage、dtbo、sprd_vibrator.ko、keymaster*.so 等）不提交公库；私有副本/完整上游克隆保留在 `qin2pro-local/refs/Xiaomi-Qin-2`。

## 2. USB 根因（静态）
- 当前 TWRP ramdisk 的 `init.recovery.usb.rc`（5646 B）为 AOSP SDK28 legacy `init.usb.rc` 风格：`on boot setprop sys.usb.configfs 0`，`on property:sys.usb.config=adb && sys.usb.configfs=0` 写 `/sys/class/android_usb/android0/{enable,idVendor,idProduct,functions}` 并 `start adbd`；它还定义了 `service adbd /system/bin/adbd`，而当前 ramdisk 没有 `/system/bin/adbd`，只有 `/sbin/adbd`，且 init.rc 已定义 `/sbin/adbd` service（重复定义风险）。
- 内嵌内核（TWRP kernel sha `d33c86fa…`）的 config 与设备原厂 config 相同（sha `d5cd8a5c…`）：`CONFIG_USB_MUSB_HDRC=y`、`CONFIG_USB_MUSB_DUAL_ROLE=y`、`CONFIG_USB_MUSB_SPRD=y`、`CONFIG_USB_GADGET=y`、`CONFIG_USB_F_FS=y`、`CONFIG_USB_F_MTP=y`、`CONFIG_USB_CONFIGFS=y`、`CONFIG_USB_CONFIGFS_F_FS/MTP/PTP=y`；没有 `CONFIG_USB_ANDROID` 或 `CONFIG_USB_G_ANDROID`。因此 legacy `/sys/class/android_usb/android0` 路径没有驱动支撑，gadget 不会创建。
- 原厂 Android 9 vendor 的 `etc/init/hw/init.s9863a1h10.usb.rc`（Pi 当前解包副本 `/home/pi/qin_twrp_check/init.s9863a1h10.usb.rc`，从 q2p 国际版 vendor 提取）提供 ConfigFS 模板：`mount configfs none /config`、g1 gadget、idVendor 0x18d1/idProduct 0x4EE7、`functions/ffs.adb`、`configs/b.1`，并在 `on property:sys.usb.ffs.ready=1 && sys.usb.config=adb && sys.usb.configfs=1` 做 symlink 等。
- 当前 TWRP init.rc 已有：`mkdir /dev/usb-ffs`、`mkdir /dev/usb-ffs/adb`、`mount functionfs adb /dev/usb-ffs/adb uid=2000,gid=2000`、`service adbd /sbin/adbd --root_seclabel=u:r:su:s0 --device_banner=recovery`（disabled，socket）。
- 设备实际 UDC 名：设备 getprop `sys.usb.controller=musb-hdrc.0.auto`（本地私有日志 `qin2pro-local/logs/device/getprop`）；内核 `drivers/usb/musb/musb_sprd.c:1090-1091` 的 `pinfo.name="musb-hdrc"` + `PLATFORM_DEVID_AUTO`，`platform.c:327-338` 命名 `%s.%d.auto`。TWRP 没有 vendor USB HAL，需要硬编码此 UDC 名。

## 3. 修改内容
- 项目仓库新增 `device/twrp/Qin/qin2pro/`（文本 overlay，LF-only；不包含 prebuilt 专有二进制；上游文本文件来源/哈希见 `logs/E-019/device_tree_sha256.txt` 与 `research/evidence/2026-12-20/e019_twrp_device_tree_sources.txt`）。
- 新 `device/twrp/Qin/qin2pro/recovery/root/init.recovery.usb.rc`（46 行，sha256 `4b0391ba0c794d6544c36852520402895f8ae23970c849ca37d47192676639f1`）：
  - `on init`：mount configfs /config；创建 g1、strings、configs/b.1、functions/ffs.adb；写 idVendor 18d1/idProduct 4EE7/bcdDevice 0404/bDeviceClass 0、configuration "adb"、MaxPower 500、bmAttributes 0xc0；setprop sys.usb.mode normal。
  - `on boot`：setprop sys.usb.controller musb-hdrc.0.auto；sys.usb.configfs 1；sys.usb.config adb。
  - `on property:sys.usb.config=adb && sys.usb.configfs=1`：start adbd（不重定义 service，使用 init.rc 的 /sbin/adbd）。
  - `on property:sys.usb.ffs.ready=1 && sys.usb.config=adb && sys.usb.configfs=1`：rm configs/b.1/f1；symlink functions/ffs.adb configs/b.1/f1；write UDC musb-hdrc.0.auto；setprop sys.usb.state adb。
  - 说明：不重复 mount /dev/usb-ffs/adb（init.rc on fs 已做）；gadget 绑定推迟到 adbd 报告 ffs.ready 后（标准 ConfigFS adb 模式）。
- `device/twrp/Qin/qin2pro/system.prop`：`sys.usb.config=mtp` → `adb`（保留 `persist.sys.usb.config=adb`、`ro.adb.secure=0` 等）。
- 新增 `device/twrp/README.md`：来源、私有二进制处理、叠加组装方法、修复说明、AVB 约束。
- `scripts/pack_bootimg_qin_full.py`：增加可选 `--ramdisk <file>`，替换模板 ramdisk 后按 boot v1 布局重算 ramdisk_size、后续偏移、recovery_dtbo_offset 与 header id；其它字段不变。
- 修改后的 ramdisk：`init.recovery.usb.rc` 新文件（sha 4b0391ba…）；`prop.default` 只改一行（第 106 行 `sys.usb.config=adb`；第 47 行 `persist.sys.usb.config=adb` 原已存在），新 prop sha `50cfcbfc…`；cpio 保留 /sbin/adbd（sha `5ca7ba26…`）。

## 4. 候选镜像静态验证
- 模板：当前 TWRP recovery，41,943,040 B，sha `44d3c87c…`；unpack kernel sha `d33c86fa…`、ramdisk gzip 13,941,488 B、recovery_dtbo sha `67523e7b…`。
- 新 cpio：39,361,516 B sha `d854cd9a5cc2dd2cccac17c7e67bbbfb52d502e18d5dc69795d5fb80f2000905`；新 ramdisk gzip：13,908,212 B；gzip -dc sha 与 cpio 一致。
- 候选：`C:/Users/drq-b/dsh/qin2pro-local/E-019/recovery/recovery-qin2pro-e019-twrpconfigfs-unsigned.img`，41,943,040 B sha `dd55fa68632ec2914327a6a2612b9ef0c1d1fbb09c9ab6aecbd10516e76bbb09`；Pi 工作副本 `/home/pi/qin_twrp_e019/recovery-qin2pro-e019-twrpconfigfs-unsigned.img`。
- `pack_bootimg_qin_full.py` 输出：kernel sha `d33c86fa…`、ramdisk sha `a37b1d34…`、recovery_dtbo sha `67523e7b…` 均 preserved；header diff offsets [16,17,576..595,1637]（ramdisk_size、header id、recovery_dtbo_offset）；其它 header 字段 identical；out_size 41,943,040；avb_magic_after_end False；avb_footer_present False；template header id `2be2d4c8…` → new `59a6d555c96e4b5f2e3e1be4c4ea91d07ab2594b000000000000000000000000`。
- 候选 `magiskboot unpack` RC=0：HEADER_VER 1、KERNEL_SZ 17,357,464、RAMDISK_SZ 13,908,212、RECOV_DTBO_SZ 5,933、OS_VERSION 16.1.0、OS_PATCH_LEVEL 2025-12、CMDLINE `console=ttyS1,115200n8 buildvariant=user buildvariant=eng`；输出的 kernel、ramdisk.cpio、recovery_dtbo sha 与源一致（`d33c86fa…`、`d854cd9a…`、`67523e7b…`）。
- 解包候选并 `magiskboot cpio extract` 得到 init.recovery.usb.rc（sha `4b0391ba…`，与项目文件 `cmp` INIT_MATCH）、prop.default（sha `50cfcbfc…`，PROP_MATCH，行 47/106 均为 adb）、sbin/adbd（1,760,736 B sha `5ca7ba26…`）；末尾 64 B 全 0，无 AVB footer。

## 5. 边界与未完成
- 仅静态：未在实机启动该候选，未刷写 recovery/boot/vbmeta/trustos，未重启，未运行完整 TWRP 构建；USB 功能仍需实机验证（H-030 runtime OPEN）。
- 当前候选无 AVB footer，不能通过现行 64ed81bb recovery chain；需 Plan B 重签 vbmeta+recovery（用 sign.pem/AOSP testkey 修改 recovery descriptor，boot descriptor 保持）或 dis_avb 路径，且等待用户明确授权与恢复链确认。
- 设备当前不在线：2026-12-19T18:57:28Z Pi 查询 lsusb 无 Qin/Google/Spreadtrum，fastboot devices 空，ping 192.168.1.147 失败，adb 仅 PLK110。需要用户让 Qin 在 Pi 上以 fastboot（或含 USB 的可控模式）重新可见后才能实测。

## 6. 下一步
1. 用户将 Qin 通过可用 USB 线直插 Pi，确认 `lsusb` 出现 `18d1:0fff`（fastboot）或 `1782:4001`/`18d1:4ee7`；若是 Android 可先回 Android 做重启循环确认。
2. 在离线环境构建 Plan B 签名包（新 vbmeta：只改 recovery chain descriptor 公钥为 7728e30f…，保持 boot descriptor 64ed81bb… 与 flags=2；用 sign.pem 签新 recovery）并用 avbtool/自研脚本静态校验。
3. 经用户明确授权后，只写 recovery + vbmeta 做最小实机测试；写入前备份当前 recovery/vbmeta 并核对哈希、分区尺寸、槽位/分区名与恢复路径。
4. 若实测 ADB 枚举成功，把 ConfigFS init 与 UDC 配置迁回自编内核（P3/P4）并在 Windows/Linux 主机记录完整日志；若失败，按设备状态回退并保留失败日志。
