# NOTES-018 — E-018：sign.pem 密钥归属、恢复链签名缺口与 dis_avb 工具链现状（2026-12-20）

```text
实验 ID / 日期 / 当前 commit: E-018 / 2026-12-20 / 9ecfeda83202f59fb61a0f3f2533e084b676302f（E-017）
主假设及可证伪条件: H-029 — sign.pem 若是当前 vbmeta 恢复链对应私钥，则可仅写 recovery 并保持现 vbmeta 不变；若 AVB 公钥哈希不匹配 64ed81bb，则 recovery-only 签名路径不成立。
对照组及已知状态: active vbmeta sha256 2c4b4561…（flags=2，顶层 pubkey 7728e30f…，boot/recovery chain pubkey 64ed81bb…）；current recovery sha256 44d3c87c…（TWRP，内嵌 pubkey 64ed81bb… 已由 E-012/E-015 静态比对）。
唯一因果变量 / 其余组件是否哈希相同: 仅离线验证 sign.pem 的 AVB 公钥身份与 dis_avb 产物；未改任何源树/镜像/设备。
原厂/实验镜像 SHA-256 与大小: 本实验未构建镜像；验证对象 vbmeta 2c4b4561…（1,048,576 B）、Pi active trustos 7ca8619f…（6,291,456 B）、sml 19632ab0…、recovery 44d3c87c…、boot e0a0a46c…。
构建环境、命令、退出码: 本地 Python（cryptography 51.0.1）静态计算；Pi 只读 ls/sha256sum/grep/sed；无构建、无设备命令写入。
操作与真实设备身份/分区（脱敏）: 无实机操作；未写 recovery/boot/vbmeta/trustos，未重启/进 fastboot。用户在本轮授权仅写入 recovery 做内核调试。
预期结果: 若 sign.pem 为 64ed81bb 对应私钥，则 AVB pubkey sha256 应为 64ed81bb…；实际为 7728e30f…。
实际观察与完整日志链接: research/evidence/2026-12-20/e018_key_disavb_inventory.txt；本地私有 key 路径与下载的 AOSP testkey 比对。
结论: FAIL（recovery-only 使用 sign.pem 签名现有 vbmeta 链的假设）；同时确认 sign.pem 是 AOSP 公开 testkey_rsa4096.pem。
替代解释 / 局限: sign.pem 是有效 RSA-4096 私钥且匹配顶层 vbmeta，但不匹配 recovery chain 子密钥；未在本地/Pi 找到 64ed81bb 私钥；AOSP build 常见证书亦不匹配；不能证明不存在其他来源私钥。
回退结果: 未改设备，无需回退。
下一步: 等待用户选择：(a) 提供 64ed81bb 对应私钥以仅签 recovery；(b) 授权连同 vbmeta 重新签名（更新 recovery chain descriptor）后仅做受控测试；(c) 授权写 trustos 的 dis_avb 旁路测试；此前保持实机只读。
```

## 1. sign.pem 归属（静态、无秘密输出）
- 用户交付文件只读副本：`C:/Users/drq-b/.dsh/attachments/v1/files/6a/6a224754880a57ab9cbd308267cd157d94cf05a1c8cb851aec4090e045d24121/sign.pem`；本地私有副本 `C:/Users/drq-b/dsh/qin2pro-local/keys/sign.pem`（未入库）。
- 大小 3,243 B；sha256 `6a224754880a57ab9cbd308267cd157d94cf05a1c8cb851aec4090e045d24121`；PEM 类型 `RSA PRIVATE KEY`，解析为无口令 RSAPrivateKey，4096 bit，e=65537。
- AVB RSA public key blob（1,032 B）SHA-256 = `7728e30f50bfa5cea165f473175a08803f6a8346642b5aa10913e9d9e6defef6`。与 active vbmeta / 国内 PAC 顶层 pubkey 完全一致；与 active vbmeta 的 boot/recovery chain descriptor 公钥 `64ed81bb5bb60c5bfe48bd941727d9d936f3513a3b56808ac875092af5a581be` 不一致。
- 从 `https://android.googlesource.com/platform/external/avb/+/refs/heads/main/test/data/testkey_rsa4096.pem` 下载的文件同为 3,243 B、sha256 `6a224754…`，与 `sign.pem` 逐字节相同：它是 AOSP 公开的 AVB 测试私钥，不是设备 OEM 专属私钥。
- 其他 AOSP 测试密钥 AVB 公钥哈希：rsa2048 `22de3994…`、rsa8192 `e15e2365…`；AOSP build 常见 security 证书的 AVB 公钥哈希均不匹配 `64ed81bb…`。在 Pi 与本地已检查的 `.pem/.pk8/.key` 目录中未发现匹配 `64ed81bb…` 的密钥。

## 2. 对 recovery-only 的结论
- 现有 active vbmeta 的 recovery chain descriptor 固定 `64ed81bb…`；TWRP recovery 内嵌 AVB 公钥也是 `64ed81bb…`。当前仅提供 `sign.pem`（顶层 `7728e30f…`）不能对一个新的 recovery 指纹签名并保持 active vbmeta 不变。
- 仅写 recovery 的可行前提是拿到 `64ed81bb…` 对应私钥（或该链原本使用的签名密钥）。否则需要改变 `vbmeta`（更新 recovery chain descriptor 并用 `sign.pem` 重签顶层 vbmeta）或先通过 `dis_avb` 处理 `trustos`；两者都超出“仅写 recovery”的授权，且用户已指出 boot 验证失败时无法按键进 recovery，必须另行明确确认。

## 3. dis_avb 工具链现状（只读检查）
- Pi `/usr/local/bin/spd_dump`（TomKing062 spreadtrum_flash fork；ELF aarch64，134,008 B，BuildID `430d33929fda41b37dc5e7493bec9edb920fef04`）已支持两种命令：`dis_avb`（通过 CVE 的在线禁用）和 `dis_avb_ex sml_or_teecfg tos`（离线修补分区镜像）。
- 源码（Pi `/home/pi/spd-tools/spreadtrum_flash-main`）：`spd_dump.c:1627` 在线 `dis_avb`、`:1631` `dis_avb_ex`；`common.c:2702` `dis_avb()`、`:2810` `bsp_cve_2img()`、`:2883` `dis_avb_with_cve()`。`dis_avb()` 找到引用 `### enter avb_slot_verify. ###` 的 wrapper，并把补丁位置写成 `0x52800000`（`mov w0,#0`）；`bsp_cve_2img()` 将修补后的 tos 合并进带签名的 sml/tee 镜像并调整头部偏移；`dis_avb_with_cve()` 将 `tos-noavb-bsp-bypassed` 写入 `trustos` 分区。
- 已生成但**未刷入、未在实机验证**的 Pi 产物：
  - `avb-active-test/`：`tos-noavb`（6,291,456 B，sha256 `8970178f78c0e241d094285589d4057c8e2f7e23996c386a246ddabb80ceac51`）、`tos-noavb-bsp-bypassed`（1,294,836 B，sha256 `56b674856cdf8f5be2978663ca8bdf3440b70497dd1f90a85529bf1a27de22e4`）；`dis.log` 显示 marker 0x3b860、xref 0x27920、function 0x277f4–0x28220、patch mov 0x27a04。
  - `offline-test/`：PAC 的 `sml.bin`、`tos.bin` 副本及 `tos-noavb`（1,238,916 B sha `5385b11e…`）、`tos-noavb-bsp-bypassed`（1,294,836 B sha `af8215b6…`）。
- 风险与限制：`dis_avb_ex` 会原地调用 `bsp_chsize()` 截断输入的 sml 到 `0xdf04`（57,092 B）；必须在临时副本上运行。该输出不是 OEM 正常签名，而是依赖 CVE/BSP 旁路的修补镜像；“是否被本机 BootROM/TrustOS 接受”仍为 NOT_TESTED。
- 当前状态：**离线工具与产物就绪，在线禁用未执行，设备未写入**。若走此路径需要额外授权写 `trustos`，且先保留当前 trustos/sml 备份与可恢复方案。

## 4. 下一步
1. 用户选择恢复链签名路径：(a) 提供 64ed81bb 对应私钥；或 (b) 明确授权写 vbmeta+recovery 的重新签名方案；或 (c) 明确授权 trustos 的 dis_avb 方案。
2. 在获得对应授权/材料前不写任何分区；可继续离线准备 recovery/vbmeta 候选与验证脚本。
3. 任何刷写前复查设备身份、当前 vbmeta/boot/recovery 哈希、分区表与恢复路径。
