# HANDOFF.md — 项目交接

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
