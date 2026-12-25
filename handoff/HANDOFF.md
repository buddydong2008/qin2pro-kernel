# HANDOFF.md — 项目交接

## Round 127 快照（2026-12-25 23:59）— 最新

- 设备 `Qin2ProSM2001021418`（Android 11 GSI + stock 4.4.147 #2）在线；**当前处于图案锁屏**（E-145 注入短按息屏后回锁），需用户解锁。
- 已完成：E-144 相机真实出帧 PASS（3 帧 4160×3120 JPEG，C-213）；E-146 modem/电池/热区/GPU 只读基线 PASS（C-214）；E-145 电源键框架短按 PASS、物理长按待测（C-215）。
- 录制 job（30 分钟）：event1 getevent → `qin2pro-local/E-145/getevent_event1.log`；logcat PowerManager/WindowManager → `logcat_power.log`；mWakefulness 2s 轮询 → `wake.log`。
- 脚本：`scripts/p4-android-baseline.sh` su 引号已修。
- 待用户：①解锁图案 → 物理电源键短按/再按/长按各一次并告知；②HAL 音频出声待 10:00–12:00 窗口；③SIM 注网需插卡。

## Round 120 收尾快照（2026-12-25）

- 仓库 main = `9a666d4`（round 119 E-137 之后）；P5 最终验收清点见 `research/STATUS-2026-12-25-FINAL.md`。
- 设备在线：`adb -s qin2pro` recovery，运行 E-116 `ced4388f…`，guard running，`pm_test=none`，UDC `configured`（21:20 实测）。
- 候选 E-097 `56a63bd4…`；在机 E-116 `ced4388f…`；回退 E-056 `bd31e489…`；对照 E-059 `00fe6cbf…`。boot `e0a0a46c…`、vbmeta `b8e0bf43…` 未动。
- P5 gate v3 = 4 MET / 1 PARTIAL / 0 NOT_MET（E-135）。剩余 NOT_TESTED：Android HAL 音频、相机真实出帧（需写 JPEG 授权）、BT 配对（需对端）、modem（无 SIM）、电源键语义、传感器实数据（需 Android 环境）。
- 恢复：优先软件重绑 `echo '' > /config/usb_gadget/g1/UDC; echo musb-hdrc.0.auto > /config/usb_gadget/g1/UDC`，或拔插数据线。
- 待用户：E-130「三短一长」节拍音听感；音频声测仅本地 10:00–12:00 / 19:00–23:00（m15480）。


## 现状快照（2026-12-25 Round 117）— **最新，覆盖下方全部旧快照**

- 仓库 main = `90f6215`；设备在线（`adb -s qin2pro`，recovery），运行 **E-116** signed recovery `ced4388f81d7ca11430d046b666e3f701b661cad50d0d0e0488791e8e9e189cd`（E-097 内核 `0cdfa3fb…` + TWRP ramdisk + 内置 UDC/ADB 守护 v5，`init.svc.qin2pro_udc_guard=running`）。
- 永不写的分区未动：boot `e0a0a46cca7b5aab38b065f78e408ff9fd52cc643e49b2a3ff908e7dc7ee284a`、vbmeta `b8e0bf43a1dc5f10947d152088cd98b6c84e2427442c4256abb826d4d1e429a2`。
- 候选/回退镜像：候选 E-097 `56a63bd4…`（生产源 bit-for-bit 可复现，E-108 打包签名可复现）；当前带守护 E-116 `ced4388f…`；回退 E-056 `bd31e489…`；对照 E-059 stock #2 `00fe6cbf…`。
- 设备恢复：优先软件自愈 `echo '' > /config/usb_gadget/g1/UDC; echo musb-hdrc.0.auto > /config/usb_gadget/g1/UDC`（E-102）；物理拔插数据线一次亦可；不再需要长按电源。

### 已实机验证（2026-12-25 新增）
- **suspend/resume**：E-126 1 小时 soak = 153 轮（devices+platform）全 rc=0、guard 153 次自动重绑、tz0 27.7–30.4 ℃、均 23.5 s/轮（C-196/H-109）；E-128 冷启动 35 s 回 ADB 后再做 platform rc=0（C-198/H-110）；E-117 20 轮+冷启动（C-186）。
- **ADB 掉线根因**：suspend 本身不解绑（E-110 对照无 unbind 文案）；是 adbd 的 FFS 端点失效、重绑即恢复（E-112 adbd pid 不变，C-183）；守护 v5 按 `PM: suspend exit` 触发（C-184/H-104）。
- **音频**：播放 E-127（用户听感确认）+ E-130 3 短+1 长节拍（rc=0）；录音 E-133/E-134 并发 hw_ptr 轮询后 47,262 fps、FFT 主峰 996 Hz 声学回环（C-201/H-112）。阻塞式 tinyplay/tinycap 的慢速/-EIO 均为 AON DMA 无 interrupts、无 period 唤醒（C-132/C-163）。
- **按键**：E-123 音量+/−/语音键 getevent+raw hex+中断三路互证 PASS（C-193）；电源键语义未测。
- **硬件盘点**：E-121（Android 只读：accel/光感/接近、相机 1 路 4160×3120、RIL 无 SIM、GPU PowerVR GE8322）、E-122（recovery 下 sensor MCU 停 boot 模式，取数需 Android）、E-124 相机 HAL 元数据、E-106 三模块 modversions CRC mismatch（C-185/H-087）。指纹搁置（C-190）。
- **文档**：handoff/{CHANGES,KNOWN-RISKS,PRE-INSTALL-CHECKLIST,ROLLBACK,DIAGNOSTIC-IMAGES}.md 已齐；P5 就绪度见 `research/NOTES-118.md`（E-125 v2）与 `research/NOTES-125.md`（E-135 v3）。

### 未决 / 下一步
- 用户听感：E-130「三短一长」是否听到（H-111 听感维度）。
- 产品化：内核补 period 唤醒（AON DMA IRQ/VBC 中断）或交付轮询客户端；44.1 kHz 采集未测。
- Android HAL：AudioRecord / AudioTrack 未测；相机真实出帧需授权写 JPEG；BT 配对需对端；modem 无 SIM；电源键语义。
- 音频声测仅在电脑本地 10:00–12:00 / 19:00–23:00（m15480）；窗口外只做只读/离线。
- 录/放测试脚本参考：`qin2pro-local/E-127/e127_audio_acoustic_v2.sh`（放）、`qin2pro-local/E-134/e134_loopback_capture.sh`（录+回环）、`E-133/e133_capture_polled.sh`（纯录）。

---


## 现状快照（2026-12-25 Round 95）
- 仓库 main = ca448a9（E-111 守护 v2 + 镜像）；E-112 判别脚本在 scripts/e112_platform_adb_probe.sh。
- 候选镜像：E-097 signed 56a63bd4…（生产源 bit-for-bit 可复现，E-108 证明打包签名可复现）；E-111 signed f8736ed4…（内含 v2 守护，未刷写）。
- 回退：E-056 bd31e489… / E-109 3b152d15…；boot e0a0a46c…、vbmeta b8e0bf43… 永不写。
- 阻塞：设备自 2026-12-25 10:01 起不在 USB 总线（adb/fastboot/pyusb 全空），需拔插数据线或长按电源 10 s。
- 设备回来后顺序：单轮 devices 复测 → E-112 判别 → 刷 E-111 验证自动恢复 → E-106 模块 ABI 核对 → 物理按键/音频窗测试。

## 2026-12-25 更正与进展（Round 83–88；**覆盖下方 2026-12-24 版中的 suspend 结论**）

### 一句话现状
P0–P3 通过；P4 主体通过（Wi-Fi sprdwl_ng 自建并扫描、BT/FM 自建模块加载注册、音频根因定位并 MMAP+NOIRQ 48 kHz 通过、相机/modem 接口枚举）；**P5 交付候选 E-097 已实机验证**（recovery `56a63bd4…`：5×(devices+platform) 9/10 rc=0、2 次冷启动、温区 31–32.4 ℃），G1–G5 完成，剩 G6（P4 剩余项与 Android 用户态 HAL/声学）。

### 关键更正（务必按此）
- **suspend 没有内核挂死**：E-074/E-101 的 `adb offline` 是 `pm_test platform` resume 后 `configfs-gadget gadget: unbind function 'Function FS Gadget'`（USB 层）导致，内核 `PM: suspend exit` 正常、uptime 连续（C-174/C-175）。H-089/H-090/H-096 REFUTED。
- **恢复设备不再需要长按电源**：①物理拔插一次 USB（VBUS 边沿）即可；②**软件自愈**：设备端执行 `echo '' > /config/usb_gadget/g1/UDC; echo musb-hdrc.0.auto > /config/usb_gadget/g1/UDC`，1–3 s 内 host `adb` 恢复（E-102/E-103）。
- **suspend 测试必须在设备端 nohup 分离进程里跑**；用交互式 `adb shell` 会在 suspend 时断链、heal 不执行，设备退出 USB 总线（pyusb `dev=False`），只能拔插恢复。
- 若 `/sys/class/udc/*/state=configured` 且 `ffs.adb` 存在，**不代表** host 侧 ADB 可用（E-104）。

### 当前设备与资产
- 设备现在运行 **E-097 交付候选** recovery（`56a63bd4…`），boot 原厂 `e0a0a46c…`、vbmeta `b8e0bf43…` 未变。回退仍用 E-056 `bd31e489…`。
- 诊断/对照镜像：E-059 `00fe6cbf…`、E-080 `f5501f04…`、E-089 `dcebd705…`、E-090 `5980ee2c…`、E-097 `56a63bd4…`（清单 `handoff/DIAGNOSTIC-IMAGES.md`）。
- 相关文档：`research/NOTES-097.md`（可复现+候选签名）、`NOTES-099.md`（BT/FM 运行时）、`NOTES-100.md`、`NOTES-101.md`（ADB 真因+自愈）、`NOTES-102.md`（对照+候选多轮+冷启动）。

### suspend 测试脚本（设备端 nohup）
- `qin2pro-local/E-103/e103_suspend_cycles.sh <N>`：N×(devices+platform)，每轮后 UDC heal；marker `/data/local/tmp/e103_marker.txt`。
- `qin2pro-local/E-105/e105_candidate_cycles.sh <N>`：同上，供交付候选使用；marker `/data/local/tmp/e105_marker.txt`。

## 2026-12-24 交接刷新（Round 81；给下一个陌生 Agent）

### 一句话现状
Qin 2 Pro（s9863a1h10 / SC9863A / Linux 4.4.147）自研内核：P0–P3 已通过（recovery-only 最小启动 + TWRP ADB 持久化 + 触摸/电池/AW87339/LED/sensorhub/背光/振动/音频内核路径实机验证），当前 P4 剩余子系统与 suspend-resume 定位，P5 未开始。设备在 E-074 `pm_test platform` 后处于 `qin2pro offline`（USB 仍枚举 18d1:4ee7，ADB bulk 超时），需人工长按电源 ~10 s 重启。

### 关键资产（本地私有 `qin2pro-local/`，不入公库）
- 当前设备分区（未改）：recovery `bd31e489b3341414989464c9985c6280ba0c36f8cb4e62ee32456cb642b5f65f`（E-056 signed，含自研 Image `249b9929…` + E-042 TWRP ramdisk + 原厂 dtbo）；boot 原厂 `e0a0a46cca7b5aab38b065f78e408ff9fd52cc643e49b2a3ff908e7dc7ee284a`；vbmeta 自定义 `b8e0bf43a1dc5f10947d152088cd98b6c84e2427442c4256abb826d4d1e429a2`（E-021，接受后同私钥重签 recovery 可直接刷）。
- 设备恢复用镜像：E-056 `qin2pro-local/E-056/recovery/recovery-qin2pro-e056-signed.img`（回退恒用它）；对照/诊断：E-059 stock #2 `00fe6cbf…`、E-080 `f5501f04…`、E-089 `dcebd705…`、E-090 `5980ee2c…`（PM-at-KERN_ERR，配 `scripts/e090_platform_diag_pstore_err.sh`）。签名：`qin2pro-local/keys/sign.pem` + `qin2pro-local/work/avbtool/avbtool.py`（须用 wrapper 设 PATH 含 `C:/Program Files/Git/usr/bin`，见 `qin2pro-local/E-090/run_avb.py`）。
- 构建：源码 `C:/Users/drq-b/dsh/qin2pro-kernel-tree` @`02656cbf2b9dfde4bbfc8fe584a02e25943d2144`；构建在 VM los-b1（必须经 `cloud-idle/project-build.sh --project qin2pro -- '...'`），项目目录 `/home/drq-b/projects/qin2pro/{src,out-*,keep,toolchain}`；defconfig 固化在 `keep/qin2pro_touch_audio_led_vib_defconfig`（sha256 `2c37de91…`）；gcc 4.9.x `toolchain/aarch64-linux-android-4.9`。构建脚本模板：`qin2pro-local/work/e093b_samepath_build.sh`、`e095_build_remote.sh`。
- 构建可复现（E-093/E-094）：同输入两次构建的 Image 只差 __FILE__ 路径串与 20 字节 `.note.gnu.build-id`（偏移 12,827,280）；清零 build-id 后 sha256 同为 `746e9581…`。E-095 正在验证 `LDFLAGS_BUILD_ID=` 直接关闭 build-id。
- 设备离线取证：`scripts/capture-after-reboot-pstore.sh <OUTDIR> <SERIAL>`（自动识别 qin2pro / Qin2ProSM2001021418，收集 pm_test/uptime/三分区哈希/pstore/marker/e084/e090 产物）；解析器 `scripts/e083_parse_pm_pstore.py <console-ramoops> [marker] [--json]`（单测 `tests/test_e083_parse_pm_pstore.py` 9/9）。

### 设备恢复后的 runbook（按顺序）
1. 用户长按电源 ~10 s → 预期进 Android 11 GSI（ADB serial `Qin2ProSM2001021418`）或直接 TWRP（`qin2pro`）。
2. 只读采集：`bash qin2pro-kernel/scripts/capture-after-reboot-pstore.sh qin2pro-local/E-096/logs qin2pro`，再跑 `python qin2pro-kernel/scripts/e083_parse_pm_pstore.py <console-ramoops> <marker>` 看是否 HANG_IN_CALLBACK 及候选设备（目标：定位 E-074 platform 挂死点）。
3. clean E-056（不加载 sprdwl_ng、不挂 /vendor）跑 `scripts/e084_platform_diag_selfheal.sh`（或 E-090 脚本 + `LOGLEVEL=4`）做 platform A/B；挂死再长按电源恢复。
4. 仍挂死：刷 E-090 `5980ee2c…`（`fastboot flash recovery`，boot 不动），跑 `scripts/e090_platform_diag_pstore_err.sh`；必要时刷 E-059 stock #2 `00fe6cbf…` 做同条件对照（stock #2 的 TWRP 为 `Linux 4.4.147 #2 SMP PREEMPT Sat Nov 7 11:19:39 CST 2020`）。
5. 设备稳定后：E-079 BT/FM 加载测试（`scripts/e079_bt_fm_insmod_test.sh`，模块 `qin2pro-local/E-078/{sprdbt_tty.ko,sprd_fm.ko}`）；拉 `/vendor/lib/modules/{pvrsrvkm,microarray_fp,tcs3430}.ko` 做 E-070 同流程 CRC/ABI 核对（H-087）并查 `/vendor/etc/init`（H-088）。
6. 物理按键：用户说“开始”后 20 s `getevent -lt /dev/input/event1`，短按音量加/减/语音键，电源键单独测；音频声测仅在本地 10:00–12:00 / 19:00–23:00 窗口（用户 m15480），窗口内从低音量起步、结束恢复 mixer。

### 未决问题（按优先级）
- suspend/resume platform/noirq 挂死根因（C-143/H-081/H-083/H-089/H-090/H-092）：候选为 5×r8p0 i2c-sprd-v2 `i2c_lock_adapter`/clk prepare_lock、musb wakeup IRQ `synchronize_irq`、display genpd（已静态排除 hwlock 与 genpd lock）。
- P4 未完成子系统：Android HAL/声学验证、相机实际取帧/ISP、modem 驻网/通话/数据、BT/FM 运行时、GPU/指纹/ALS 模块 ABI 与绑定、真实多轮 suspend/resume、温控。
- P5：干净重建（含 E-095 的 build-id 关闭验证）、最终功能矩阵 PASS/FAIL/NOT_TESTED、交付说明与回退文档。

### 已知限制 / 坑
- 设备 ADB 同时可能有别的设备（如 10.144.144.7:5555 PLK110），所有 adb 必须 `-s qin2pro`；fastboot 序列号 `Qin2ProSM2001021418`。
- 音频慢速根因已结案（C-163）：AON DMA 无 interrupts → 无 period 唤醒；验证必须用 MMAP+NOIRQ 客户端（E-068）或原厂 HAL 等价方式，不能拿阻塞 tinyplay 判定。
- VM `/home` 194G，构建前先 `df -h` 并清理旧 `out-*`/`src-e*`；不要再全量 regmap 扫描（E-061 事故导致挂死）。

---

# HANDOFF.md — 首次交接（2026-12-19）

## 已完成
- 2026-12-19 追加：仓库已发布于 https://github.com/buddydong2008/qin2pro-kernel（main，autopush hook 已装并验证）；候选 A 已浅克隆到 `C:/Users/drq-b/dsh/qin2pro-kernel-tree`；E-002 配置比对见 research/NOTES-002.md。
- 完整读取并原样保存 AGENTS.md（v1.0）。
- 建立项目目录结构、README/AUDIT/CLAIMS/BASELINE/MANIFEST/HYPOTHESES/NOTES-001/LANDMINES。
- P1 公开源码调查：4 组候选 + 1 个否证；选定候选 A 为工作基线（待原厂比对）。
- P0 材料清点：本机无 Qin 实机在线、无镜像；公开固件社区渠道已定位（未下载）。

## 未完成 / 下一步
1. [Agent] ~~克隆候选 A 到 `../qin2pro-kernel-tree`~~ 已完成（02656cbf，56050 files）。
2. [用户] 连接 Qin 2 Pro 并授权 adb → `scripts/capture-device.sh`（只读，输出到 `logs/`）。
3. [用户] 提供原厂 boot/recovery/DTB 或 PAC（社区 v1.1.x），Agent 做 sha256 + 解包比对。
4. [Agent] 结构化差异表 → 判断 P1 门槛是否通过 → 进入 P2。

## 用户最小动作
- adb 可用后告知（或直接运行脚本）；原厂镜像任何可用来源（官网/网盘/已有本地文件）。恢复链未确认前不进行任何刷写。

## 2026-12-25 Round 89-91 增补
- 交付候选 E-097 的 recovery 镜像可逐字节复现（E-108）：固定 salt `c3e93496…` 下重跑 pack+avbtool 得到同一 `56a63bd4…`（unsigned `17e25b83…`），avbtool verify RC=0。
- 设备端自愈守护 `scripts/udc_adb_guard.sh` 已入库并修正基线逻辑（启动时先取最后一条 unbind 作基线）；`scripts/e107_guard_cycles.sh` 待设备恢复后执行（E-107 NOT_RUN）。
- 设备自 2026-12-25 10:01 起不在 USB 总线，需物理拔插一次数据线；恢复后顺序：E-107 守护测试 → E-106 vendor 模块 ABI 与 `/vendor/etc/init` → 单轮 devices 复测 E-105 首轮 rc=1。

## Round 125 状态快照（2026-12-25 23:10 UTC+0800）

- 设备：`Qin2ProSM2001021418`，已从 E-116 recovery `adb reboot` 进入 **Android 11 GSI + stock 内核 4.4.147 #2**（boot/vbmeta 未写）。
- **阻塞：设备设图案锁**（`dumpsys lock_settings` CredentialType: Pattern）。KEYCODE_WAKEUP 后仍 `isKeyguardShowing=true`；未猜图案、未清凭据。相机真实取帧与 AudioFlinger 播放都需要用户先解锁一次。
- 已取原厂基线：WLAN（连 ASUS，RSSI -8 dBm，Tx 30131）、BT adapter ON、显示 runtime suspend 四段 OK、36 传感器真实值、输入映射（fts_ts 576×1440 / i2c 3-0038 / KEY_POWER 0x74）、相机 API2 静态特性、振动器真实波形。
- 已知失败：系统 STR（`echo mem` → EBUSY -16，abort-on-wakeup；WCN smsg/sbuf + USB gadget 为候选阻塞源）。
- 下一步最小动作（用户）：①解锁一次并保持屏幕常亮 → 相机拍照写 `/sdcard/DCIM` 回拉校验；②短按一次电源键 → getevent + Wakefulness 取证；③HAL 出声仅 19:00–23:00 窗口。
