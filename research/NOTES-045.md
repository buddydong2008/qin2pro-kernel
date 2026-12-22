# NOTES-045 — 救砖材料与 SC9863A FDL 发送地址核对（2026-12-22）

```text
实验 ID / 日期 / 当前 commit: E-045（资料核对，非刷机实验）/ 2026-12-22
主假设及可证伪条件: H-056 — Qin 2 Pro（SC9863A）q2p 国际版 PAC 的 FDL1/FDL2 发送地址为 FDL1 0x5000、FDL2 0x9EFFFE00；若本地 XML Base 与公开 SC9863A 资料不一致则否证。
对照组及已知状态: q2p 国际版 PAC build 12117（sha f3ad3d4e…）在 Pi 解包；本地 XML 与 `unpac list` 条目。
唯一因果变量 / 其余组件是否哈希相同: 不适用（静态资料核对，无设备操作、无刷写）
原厂/实验镜像 SHA-256 与大小: fdl1-sign.bin 51,524 B sha 025a07ec…；fdl2-sign.bin 508,100 B sha bb88da21…；u-boot-sign.bin 508,100 B sha bb88da21…（PAC 内两处偏移直接复核相同）。
构建环境、命令、退出码: 未构建。`unpac list` 导出 PAC 条目；Python ElementTree 解析 XML Base；web_search/web_fetch 核对公开资料；全部只读。
操作与真实设备身份/分区（脱敏）: 未连接设备；仅读取 Pi 上原 PAC 与本地解包件。
预期结果: XML FDL Base=0x5000、FDL2 Base=0x9EFFFE00，且公开 SC9863A 资料一致。
实际观察与完整日志链接: 本地 `qin2pro-local/rescue/q2p-intl/extracted/s9863a1h10.xml`：FDL Base 0x00005000、FDL2 Base 0x9EFFFE00、SPLLoader Base 0x80000000；其余分区 Base 0x0。`pac_list.txt`：FDL offset 0x16908 size 0xc944；FDL2 offset 0x2324c size 0x7c0c4；UBOOT offset 0xbbac1fe8 size 0x7c0c4。
结论: PASS（H-056 CONFIRMED，静态/公开资料交叉核对）
替代解释 / 局限: 未运行 spd_dump、未刷写；`exec_addr` 属 CVE-2022-38694 绕过用途，不是普通 FDL 加载地址，本实验未采用。
回退结果: 不适用
下一步: 如需使用 spd_dump，按 `fdl fdl1-sign.bin 0x5000 fdl fdl2-sign.bin 0x9efffe00 exec`；刷写前仍需设备授权与恢复链确认。
```

## 检索与来源

- 检索式：`sc9863a FDL1 FDL2 address 0x5000 0x9efffe00`、`展讯 FDL1 FDL2 发送偏移 刷机 地址`、`spd_dump fdl1 0x5000 fdl2 0x9efffe00 sc9863a`。
- https://github.com/TomKing062/CVE-2022-38694_unlock_bootloader/wiki/AddSupportToModel — SC9863A 表：FDL1 0x5000，FDL2 0x9efffe00，eMMC。
- https://github.com/TomKing062/spreadtrum_flash/blob/main/README_zh.md — `fdl FILE addr` 与 `exec` 用法。
- https://github.com/ilyakurdyukov/spreadtrum_flash — 从原厂 XML 读取 FDL Base；uboot 可为同二进制不同签名。
- 采用：本地 XML Base 0x5000 / 0x9EFFFE00，与公开资料一致；未采用 `exec_addr` 绕过路径。

## 交付

- `qin2pro-local/rescue/qin2pro-q2p-intl-rescue-files.zip`（sha 88643c4c…）
- `qin2pro-local/rescue/q2p-intl/FDL_ADDRESSES.md`、`README.txt`、`pac_list.txt`、`extracted/SHA256SUMS`

## 补充：两个 PAC 的 U-Boot / FDL2 版本对比（2026-12-22）

| 来源 | 文件 | 大小 | SHA-256 | 版本字符串 |
|---|---|---:|---|---|
| q2p 国际版 build 12117 | u-boot-sign.bin | 508,100 B | bb88da219618d2bbcd032c88d74d8e7915d9aad9b28b806af7a1aedf4dd21f17 | U-Boot 2015.07 (Mar 24 2020 - 11:01:37 +0800)sharkl3 |
| q2p 国际版 build 12117 | fdl2-sign.bin | 508,100 B | bb88da219618d2bbcd032c88d74d8e7915d9aad9b28b806af7a1aedf4dd21f17 | 与 u-boot-sign.bin 字节相同（同版本字符串） |
| Qin2Pro_Ver1.1.8_by_Sillage | u-boot.bin | 511,220 B | f78b33a9485ae74fc2eb342caba3ddd81b7e3acc8e352f344093d3f4df15ba4f | U-Boot 2015.07 (Nov 06 2020 - 13:55:26 +0800)sharkl3 |
| Qin2Pro_Ver1.1.8_by_Sillage | fdl2.bin | 511,908 B | cf60a81fb00a9f17c84873bf1eddb8afd69b05c8c890b7971cf707abd017b8fa | U-Boot 2015.07 (Jul 08 2019 - 16:06:18 +0800)sharkl3 |

- SPL 两份相同：`u-boot-spl-16k-sign.bin` / `u-boot-spl-16k.bin` 均 53,652 B，sha256 `cf9839ed66b4146eadb939207c1b95e42b316f3bfa31f25d636cbfc339f0ae30`。
- 设备当前 uboot 备份字符串为 `U-Boot 2015.07 (Mar 24 2020 - 11:01:37 +0800)sharkl3`，构建时间匹配国际版；但设备 `uboot-trim.img`（1,048,576 B sha256 `72ea4eccdbebd9c6038eb2f12875c339691d82e463a0db7b7fcef3b45bfcd082`）与 PAC 内文件整段哈希不同，不能据此称字节相同。
- 结论：两份 PAC 的 U-Boot 同为 U-Boot 2015.07 sharkl3，但构建时间/二进制不统一；国际版为 Mar 24 2020（且其 UBOOTLoader 与 FDL2 条目字节相同），国内版为 Nov 06 2020，FDL2 为 Jul 08 2019。刷写/救砖时不能把两包的 U-Boot/FDL2 混用。