# NOTES-012 — E-012：P3 单变量候选 boot.img 静态封装（当前 boot 模板 + E-010 Image）

- 实验 ID：E-012
- 日期：2026-12-19
- 当前 commit：`b9fa0aad28f8c75426ba07b470bce7272ceb475a`（E-011；本轮证据后续提交）
- 阶段：P3 准备（静态封装；**未刷写、未重启、未操作设备写入**）

## 主假设及可证伪条件
- H-023：当前设备 `boot` 分区是有效的 Magisk 修补版 boot v1 镜像（36,700,160 B，gzip ramdisk，含 recovery_dtbo）；仅将其中的 kernel 替换为 E-010 `Image`（`a9e0c502…`），保留 ramdisk/recovery_dtbo/其他 header 字段并移除 AVB footer/vbmeta 后，可得到结构自洽的 unsigned P3 单变量候选 boot.img。
- 可证伪条件：输出 header/偏移/哈希与模板不一致、ramdisk/recovery_dtbo 未逐字节保留、或 kernel 不是 ARM64 Image。bootloader 实际接受与启动不在本静态验证范围（H-023 运行时部分 OPEN）。

## 对照组及已知状态
- 对照：设备当前 `boot` 分区只读拉取 `boot-current-readonly.img`，36,700,160 B，sha256 `e0a0a46cca7b5aab38b065f78e408ff9fd52cc643e49b2a3ff908e7dc7ee284a`；其 header v1/page 2048/header_size 1648，kernel_size 17,357,464（inner kernel sha `d8fd3603…`，banner `4.4.147 #2 Sat Nov 7 11:19:39 CST 2020`），ramdisk_size 7,202,610（sha `05a40aad…`，gzip 有效，含 Magisk 文件），recovery_dtbo_size 5,933（sha `67523e7b…`），cmdline `console=ttyS1,115200n8 buildvariant=user`；末尾 64 B 为 AVBf footer（original_image_size 24,569,856，vbmeta_offset 24,571,904，vbmeta_size 2,112）。
- 对照来源：2026-12-19 经 Pi ssh → 无线 adb → `su -c` 只读读取 `/dev/block/by-name/boot`（`blockdev` + `base64` 流），本地解码后与设备 `sha256sum` 一致；副本保存在 `C:/Users/drq-b/dsh/qin2pro-local/device-backup/boot-current-readonly.img` 与 Pi `/home/pi/spd-tools/qin2pro/device-backup/boot-current-readonly.img`。
- 旧备份 `boot-active.img`（36,781,224 B，sha `6f0f72b6…`）与 `boot-trim.img`（36,700,160 B，sha `6358568e…`）的 ramdisk 首字节均为 `ff 00 00…`，不是有效 gzip；按 C-013 不可用作模板（其大小甚至超过设备 boot 分区 36,700,160 B）。
- 设备 active `vbmeta` 备份 flags=2（verification disabled），cmdline 曾观测 verifiedbootstate=orange/flash.locked=0；但 bootloader 对 unsigned boot 的接受行为未测。

## 唯一因果变量 / 其余组件哈希相同
- 变量：boot 内 kernel 由当前内核（inner sha `d8fd3603…`，17,357,464 B）替换为 E-010 自编 raw arm64 Image（`a9e0c502ec498bd22e6a38dd216e1fc95cf93b3bd7a67416ac1debbf333e9c1d`，17,304,800 B）。
- 保持：ramdisk 字节（sha `05a40aad…`）、recovery_dtbo 字节（sha `67523e7b…`）、header 其他字段（cmdline/id/地址/版本等）逐字节相同；由于 kernel_size 变小，按 boot v1 版式重算 ramdisk/recovery_dtbo 偏移并写入 header 的 `recovery_dtbo_offset`。
- 为 unsigned 镜像：输出全文件 36,700,160 B 零填充，end_off 之后的原嵌入 vbmeta/AVB footer 被清零（无 AVBf/AVB0）。header 的 stock `id` 保留不变（vendor 算法 UNKNOWN，E-008 已记录）。

## 构建环境、命令、退出码
- 工具：Python 3（Windows，工作区），新脚本 `scripts/pack_bootimg_qin_full.py`。
- 命令（cwd `C:/Users/drq-b/dsh/qin2pro-kernel`）：

```bash
python scripts/pack_bootimg_qin_full.py \
  --template ../qin2pro-local/device-backup/boot-current-readonly.img \
  --kernel ../qin2pro-local/E-010/artifacts/Image \
  --out ../qin2pro-local/E-012/boot/boot-qin2pro-e012-e010kernel-unsigned.img
```

- 退出码 0；打包输出与 `bootimg_inspect.py` 解析见 `research/evidence/2026-12-19/e012_boot_candidate_pack.txt`、`e012_boot_candidate_inspect.txt`；哈希清单 `e012_hashes.txt`。

## 操作与真实设备身份/分区（脱敏）
- 仅只读查询设备 boot 分区大小/哈希/前 16 字节与 base64 拉取；**未写设备、未重启、未刷写**。设备序列/地址不写入本证据。

## 预期结果
- 输出尺寸 36,700,160 B；kernel 字节等于 E-010 Image；ramdisk 与 recovery_dtbo 哈希与模板相同；header 仅 kernel_size 与 recovery_dtbo_offset 变化；无 AVB footer/vbmeta；bootimg_inspect 可解析且 offset 一致。

## 实际观察与完整日志链接
- 打包结果：out size 36,700,160 B，sha256 `109eb4b1a476ac53430189279e7a488b88ec3685531d74e630342936edc51c00`；new_kernel_size 17,304,800；new_ramdisk_off 17,307,648；new_second_off/new_dtbo_off 24,510,464；new_end 24,516,608；new recovery_dtbo_offset 24,510,464。
- 保留检查：ramdisk_preserved=True（sha `05a40aad…`），recovery_dtbo_preserved=True（sha `67523e7b…`）；avb_magic_after_end=False，avb_footer_present=False；header_diff_offsets=[8,9,1637]（kernel_size 低 2 字节与 recovery_dtbo_offset 字节 1），header_other_fields_identical=True。
- `bootimg_inspect.py`：kernel_size 17304800、ramdisk_off 17307648、recovery_dtbo_off 24510464、end_off 24516608；kernel/ramdisk/recovery_dtbo sha 与上述一致；ramdisk_sig gzip `1f8b0800…`。
- 静态检查全部通过；未见配置/版式异常。

## 结论: PASS（仅静态封装） | 运行: NOT_RUN
- E-012 候选镜像在 boot v1 版式与字节层面自洽，且相对当前 boot 只改变内核镜像（连同必要的偏移重排）；保留当前 Magisk ramdisk 与 recovery_dtbo。
- 未启动、未刷写、未重启；bootloader 是否接受无 AVB footer 的 unsigned 镜像（尽管 active vbmeta flags=2）仍为 H-023 的运行时未知项。

## 替代解释 / 局限
- 当前 boot 的 `id` 字段未重算（保留 stock id），vendor id 算法未知；若 bootloader 校验 id，则候选会被拒绝——无法在离线阶段证伪。
- 将 kernel 替换后去掉原嵌入 vbmeta/AVB footer 是刻意选择；保留旧 footer 会留下与新 kernel 不匹配的摘要，不作为候选。
- 设备 boot 分区校验值来自设备端 `sha256sum` 与本地解码双重一致；原 `boot-active`/`boot-trim` 为旧 exec-out 损坏备份，已弃用。
- P3 恢复链未确认：当前仅有有效 boot 备份；fastboot/下载模式可用性、仅写 boot 的可回退方式与 ResearchDownload 的 NV/IMEI 行为未验证。禁止在恢复链确认前写入设备。

## 回退结果
- 未执行任何设备写入；回退步骤不适用。恢复资产：`boot-current-readonly.img`（sha `e0a0a46c…`）已在本地与 Pi 保存并校验。

## 下一步
- 等待用户批准 P3 最小启动计划（见 `handoff/P3-REQUEST.md`）：先确认只写 boot 分区方式与救砖路径，再写 E-012 候选并重启，取证 `uname`/`/proc/version`/dmesg/触摸与音频日志；如启动失败，按已确认路径恢复原 boot 备份。
- 仅在授权后操作设备；在此之前可继续离线准备 P3 取证命令与日志比对脚本。
