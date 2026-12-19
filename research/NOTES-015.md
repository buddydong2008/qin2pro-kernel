# NOTES-015 — E-015 boot v1 header id 静态修正（P3 候选）

## 实验 ID / 日期 / 当前 commit
- 实验 ID：E-015；日期：2026-12-19。
- 当前 commit：项目仓库 HEAD `7eaf45ebed4ddf00bbf57aa0d5d9ad58524b1196`（E-013 收尾）及其上未提交的 `scripts/pack_bootimg_qin_full.py` 修改与新增 `scripts/bootimg_id_check.py`（随 E-015 文档一并提交）。
- 阶段：P2/P3 候选静态封装（无实机操作/未刷写/未重启/未启动）。

## 主假设及可证伪条件
- H-026：Android 9 boot v1 的 header id 由 AOSP mkbootimg 公式产生（依次 SHA1(kernel||le32 size, ramdisk||le32 size, second||le32 size, recovery_dtbo||le32 size)，仅 header_version>0 时含 recovery_dtbo；20 B digest 右侧补 0 至 32 B）；E-012 候选因保留模板 stock id 与公式不匹配；以公式重算 id 可得到与当前 boot 模板/C-049 封装流程一致的 E-015 单变量候选。
- 可证伪条件：任一参考原厂/设备 boot/recovery 镜像的 stored id 不等于公式计算；或 E-015 重算 id 不等于计算值；或 E-015 与 E-012 的差异超出 header id 字段。

## 对照组及已知状态
- 对照 1（公式外部验证）：国内 PAC `extracted/boot.img`、`extracted/recovery.img`、q2p 国际版 `intl-boot.img`、设备当前 boot `boot-current-readonly.img`（sha `e0a0a46c…`）。四者 header v1、stored id 全部等于公式计算值（全 32 B 十六进制存储）。
- 对照 2（E-012，C-049）：以当前 boot 为模板、仅替换 E-010 Image 的 unsigned 候选，sha `109eb4b1…`；其 stored id 仍为模板 stock id `1d93e6c3…`，计算值应为 `641aa9fb…`，match=False。
- 已知状态：模板/候选/静态封装校验见 NOTES-012；bootloader 接受性尚未测试（恢复链与用户授权未确认）。

## 唯一因果变量 / 其余组件是否哈希相同
- 唯一变量：相对 E-012 候选，仅将 header offset 576 起 32 B 的 id 字段按公式重写（实际差异 20 B，offset 577..596）；kernel/ramdisk/recovery_dtbo 字节、偏移与其余 header 字段均相同。
- 通过 `cmp -l` 验证：E-012 与 E-015 两个 36,700,160 B 镜像仅 20 行差异（1-based offsets 577..596），其余字节一致。

## 工具修改、命令与退出码
- 修改 `scripts/pack_bootimg_qin_full.py`：新增 OFF_ID=576、ID_LEN=32 与 `boot_id_v1(kernel,ramdisk,second,recovery_dtbo)`，按上述公式写入 header id；打印 template_id/new_header_id，并在 header_diff 预期中包含 ID 区间；docstring 更新。
- 新增 `scripts/bootimg_id_check.py`：独立解析（复用 `bootimg_inspect.py`）并比对 stored 与计算 id；任一 mismatch 退出 1。
- 生成命令：`python scripts/pack_bootimg_qin_full.py --template ../qin2pro-local/device-backup/boot-current-readonly.img --kernel ../qin2pro-local/E-010/artifacts/Image --out ../qin2pro-local/E-015/boot/boot-qin2pro-e015-e010kernel-unsigned.img`（输出日志 `pack-e015.txt`）。
- 静态解析：`python scripts/bootimg_inspect.py ../qin2pro-local/E-015/boot/boot-qin2pro-e015-e010kernel-unsigned.img`。
- ID 核验：`PYTHONIOENCODING=utf-8 python scripts/bootimg_id_check.py <boot.img recovery.img intl-boot.img boot-current-readonly.img E-012 E-015 boot-repro.img>`；前四与 E-015/repro match=True，E-012 match=False，命令退出码 1（仅因 E-012 预期 mismatch）。
- 复现：同模板/同 kernel 再次封装到 `../qin2pro-local/E-015/check/boot-repro.img`，sha256 相同，`cmp` rc=0；再解析结果一致。
- 差异：`cmp -l E-012 E-015` rc=1，输出 20 行（577..596）。

## 产物哈希与结构参数
- E-015 候选：`C:/Users/drq-b/dsh/qin2pro-local/E-015/boot/boot-qin2pro-e015-e010kernel-unsigned.img`，36,700,160 B，sha256 `6946c6ef1d80f814d95971fa5ccf8d8af46fe98096a4c6c6210218f12b1b857a`。
- 模板：`boot-current-readonly.img` 36,700,160 B sha `e0a0a46cca7b5aab38b065f78e408ff9fd52cc643e49b2a3ff908e7dc7ee284a`；kernel：E-010 `Image` 17,304,800 B sha `a9e0c502ec498bd22e6a38dd216e1fc95cf93b3bd7a67416ac1debbf333e9c1d`。
- 保留：ramdisk_size 7,202,610，sha `05a40aad12ed4fb2ed78f01b66453e408d6550418578b3ab66dd4fb697b14160`（gzip，头 `1f8b0800…`，preserved=True）；recovery_dtbo_size 5,933，sha `67523e7baa3a6f5a1ccacb52f8844c3c339fd46d83b37909a28ddad19fb155af`（preserved=True）；second_size 0。
- 偏移：header v1、page 2048、os_version 0.2.51、header_size 1648、kernel_off 2048、ramdisk_off 17,307,648、second_off/new_dtbo_off 24,510,464、end_off 24,516,608；cmdline `console=ttyS1,115200n8 buildvariant=user`。
- Header id：template `1d93e6c3f180ee34a0b420b7c5f1706a5c5203dd000000000000000000000000`；E-015 stored=calculated `641aa9fbe1ff76e9d64dff9516ad59b44bf32068000000000000000000000000`（match=True）。
- header 相对模板差异 offsets：[8,9,576..595,1637]；header_other_fields_identical=True；avb_magic_after_end=False、avb_footer_present=False。

## 操作与真实设备身份/分区（脱敏）
- 无实机操作：未连接设备、未读取/写入分区、未重启；仅本地脚本与私有镜像静态处理。

## 预期结果 / 实际观察 / 完整证据
- 预期：四个参考镜像公式匹配；E-012 mismatch；E-015 match=True；E-015 与 E-012 仅 id 前 20 B 不同；重复封装哈希一致。
- 实际：全部符合预期（见上）。
- 证据：`research/evidence/2026-12-19/e015_boot_id_check.txt`、`e015_pack.txt`、`e015_inspect.txt`、`e015_cmp_e012_e015.txt`；`logs/E-015/`（pack-e015.txt、pack-repro.txt、inspect-e015.txt、inspect-repro.txt、cmp-e012-e015.txt、boot-id-check.txt、README.md、SHA256SUMS）；私有 E-015 目录。

## 结论 / 替代解释 / 局限
- 结论：**PASS（静态封装/公式核验）**。AOSP Android 9 mkbootimg header id 公式在四个原厂/设备参考镜像上全部吻合，E-015 按公式重算后 stored=calculated；相对 E-012 是仅 header id 的单变量修正。
- 局限：公式验证仅 4 个镜像（含 3 个 stock 镜像与 1 个设备当前 boot），不等于所有 SPRD bootloader 版本的完整规范；header id 不是 AVB/签名，bootloader 是否接受 unsigned boot 或校验 header id/AVB footer 仍 UNKNOWN。未刷写、未重启、未启动；E-012 的静态结论（ramdisk/dtbo/偏移）被 E-015 继承但运行时 NOT_TESTED。

## 回退结果 / 下一步
- 回退：E-015 为独立私有输出文件，未改动模板/设备；若需回退到 E-012 直接用其文件（sha `109eb4b1…`）即可；脚本修改可回退到前一提交（保留 E-015 记录时为永久历史）。
- 下一步：将 `handoff/P3-REQUEST.md` 的 B 选项候选更新为 E-015（sha `6946c6ef…`），注明 E-012 为前身；仍等待用户 A/B/C 与恢复链确认，不写入/不重启实机。
