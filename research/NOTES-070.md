# E-069 — 硬件按键输入路径只读盘点：sprd-gpio-keys 四键已枚举，物理事件未测（PASS 枚举 / NOT_TESTED 物理）

实验 ID / 日期 / 当前 commit: E-069（只读设备盘点） / 2026-12-24 / 项目 HEAD `433a54389b96b33dc97f958ffc458a222979d4f6`（E-068 已提交）。设备 E-056 TWRP，recovery `bd31e489…`、boot `e0a0a46c…`、vbmeta `b8e0bf43…`；未刷写/未重启/未注入按键。

## 主假设及可证伪条件
- 假设 H-076：Qin 2 Pro 的 gpio-keys 驱动已将 Power、Voice（KEY_SOUND）、Volume Up、Volume Down 四个实体键注册为 `sprd-gpio-keys` 输入设备；按下任一键会在 `/dev/input/event1` 产生对应 EV_KEY 事件，并进入 TWRP/Android 的按键处理路径。
- 可证伪条件：`getevent -pl /dev/input/event1` 缺少 DTS 所列键码；input1 未注册/不能打开；实际按键不产生事件或产生不同键码；事件不到达用户态。

## 对照组及已知状态
- 设备 runtime DTS `qin2pro-local/work/dts/dev_runtime.dts:30-67`（gpio-keys 节点）列出 key-power 0x74、key-voice 0xd5、key-volumeup 0x73、key-volumedown 0x72，四键均 `gpio-key,wakeup`。
- E-056 TWRP 基线：自研 4.4.147 #1，触屏 event0 已 PASS；本轮之前未对实体按键做任何运行验证。

## 唯一因果变量 / 其余组件是否哈希相同
- 无因果实验；仅做一次只读枚举。未改变内核/DTB/ramdisk/mixer/分区，未按任何实体按键。
- 读取内容：`/proc/bus/input/devices`、`getevent -pl /dev/input/event1`、`/sys/class/input/input1/{name,phys,uniq,properties,id/*}`、event1 uevent。

## 原厂/实验镜像 SHA-256 与大小
- 无新镜像。设备仍为 E-056 recovery `bd31e489b3341414989464c9985c6280ba0c36f8cb4e62ee32456cb642b5f65f`；boot `e0a0a46cca7b5aab38b065f78e408ff9fd52cc643e49b2a3ff908e7dc7ee284a`；vbmeta `b8e0bf43a1dc5f10947d152088cd98b6c84e2427442c4256abb826d4d1e429a2`（未复核/未改）。

## 构建环境、命令、退出码
- 无构建。主机 `2026-12-24 00:02:44 +0800`；`adb -s qin2pro` 只读 shell 命令。`getevent -pl /dev/input/event1` 使用 2 s 超时，正常打印能力后退回。

## 操作与真实设备身份/分区（脱敏）
- 设备：`qin2pro recovery`（transport_id=2），uname `Linux localhost 4.4.147 #1 SMP PREEMPT 2026-12-23 06:00:00 UTC aarch64`。
- 仅读取输入设备与 sysfs；未写设备、未重启、未加载模块、未播放音频。

## 预期结果
- `/proc/bus/input/devices` 应有 `sprd-gpio-keys`，Handlers 含 `event1`，EV=3（EV_SYN|EV_KEY）；`getevent -pl` 应列出 KEY_VOLUMEDOWN、KEY_VOLUMEUP、KEY_POWER、KEY_SOUND；sysfs 的 bustype/vendor/product/version 应为 0019/0001/0001/0100。

## 实际观察与完整日志链接
- input1/event1: `sprd-gpio-keys`，Phys=`gpio-keys/input0`，Sysfs=`/devices/platform/gpio-keys/input/input1`，Handlers=`sysdump event1`，PROP=0，EV=3，KEY 位图 `200000 0 1c000000000000 0`。
- `getevent -pl /dev/input/event1`：`KEY (0001): KEY_VOLUMEDOWN KEY_VOLUMEUP KEY_POWER KEY_SOUND`，input props `<none>`。
- sysfs：name=sprd-gpio-keys、phys=gpio-keys/input0、uniq=(空)、properties=0；bustype=0019、vendor=0001、product=0001、version=0100；event1 uevent MAJOR=13 MINOR=65 DEVNAME=input/event1。
- 另见同一次采集：event0 fts_ts（EV=b, PROP=2）、event2 sprdphone Headset Jack（EV=21, SW=14）、event3 sprdphone Headset Keyboard（EV=3）。
- 证据：`research/evidence/2026-12-24/e069_gpio_keys_inventory.txt`（3,227 B，sha256 `852fb4598204785d67846998425d1e1973e9eb1fc418c98a9c298dc350e5c723`）；原始设备输出 `e069_key_inventory_raw.txt`（1,756 B，sha256 `7b8d5365ddf029395033cb12f61b0ccd96e8ba7c2d0d9b323294fdb13c34fe78`）。
- 本地原始目录：`qin2pro-local/E-069/logs/key_inventory.txt`；kernel 头文件 `qin2pro-kernel-tree/include/uapi/linux/input-event-codes.h` 中 KEY_VOLUMEDOWN=114、KEY_VOLUMEUP=115、KEY_POWER=116、KEY_SOUND=213。

## 结论: PASS（驱动/枚举）；物理事件 NOT_TESTED
- gpio-keys 已 probe，四个键码与 DTS 一一对应，输入设备可由 getevent 打开；因此“设备没有按键输入节点/驱动未加载”被排除。
- 本轮没有按任何实体键，不能声称物理按键、长按、组合键或唤醒功能可用；H-076 保持 HYPOTHESIS。

## 替代解释 / 局限
- 只验证了输入子系统的注册与能力位图；`sysdump` handler 是 SPRD 扩展，未分析其行为。
- TWRP 可能自行消费音量/电源键，不能由 `getevent -pl` 推断 Android 下的按键语义；未测电源键唤醒/息屏、语音键长按、组合键。

## 回退结果
- 无写入，无需回退；设备仍在线 E-056 TWRP。

## 下一步
- 需要一次人工按键采集：设备上分别短按音量加、音量减、语音键各一次，adb 侧运行 `getevent -lt /dev/input/event1`；电源键短按可能改变 TWRP 界面/息屏，单独确认后再测。
- 采集到事件后核对 EV_KEY code/value、时间与 DTS 对应关系，再决定是否需要按键映射/唤醒修复。
