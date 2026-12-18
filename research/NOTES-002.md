# NOTES-002 — E-002 P1 离线基线比对（对厂/移植配置与 DTS 初核）

```text
实验 ID / 日期 / 当前 commit: E-002 / 2026-12-19 / 主仓库 55e1469 + 本文件提交
主假设及可证伪条件: H-001（原厂 Qin 4.4.147 与候选 A 同属 Unisoc SharkL3 BSP 主体）；若候选 A 与设备关键配置/驱动结构完全不同则反证或改写为不适用
对照组及已知状态: 无原厂镜像（MISSING）；对照组 = KevinXu07 4.14.199 移植树（第三方声明可启动）与 Hadenix 4.4.147（工作基线候选）
唯一因果变量 / 其余组件是否哈希相同: 不适用（静态配置比对，非构建/启动实验）
原厂/实验镜像 SHA-256 与大小: 无镜像；证据文件哈希见 research/evidence/2026-12-19/SHA256SUMS
构建环境、命令、退出码: 未构建。命令：PYTHONIOENCODING=utf-8 python scripts/diff_configs.py（exit 0）；git clone --depth 1 --branch 4.4.147；checkout 需 -c core.protectNTFS=false -c core.longpaths=true
操作与真实设备身份/分区（脱敏）: 无设备操作
预期结果: 若 A 是合适基线，其 defconfig 应对 SC9863A/SharkL3 与目标外设类别有直接对应支持；差异应可由版本代际解释
实际观察与完整日志链接: 见下（数据来自 research/evidence/2026-12-19/hx_defconfig_sharkl3、hx_defconfig_A1_EU、kx_defconfig、kx_merged-sp9863a-1h10.dts）
结论: INCONCLUSIVE（P1 门槛未过）
替代解释 / 局限: 仅 API/文件级静态比对；未反汇编、未核对原厂符号与 DTB
回退结果: 不适用
下一步: 取得原厂 boot/recovery 或 PAC，提取 config/DTS/符号后再判定；不基于第三方 4.14 配置改基线
```

## 1. 工作基线树已固定克隆
- 位置：`C:/Users/drq-b/dsh/qin2pro-kernel-tree`（独立工作树，不入研究仓库）。
- 命令：`git clone --depth 1 --branch 4.4.147 --single-branch https://github.com/Hadenix/android_kernel_zte_sc9863a.git`。
- 结果：HEAD `02656cbf2b9dfde4bbfc8fe584a02e25943d2144`；`git ls-tree -r HEAD --name-only | wc -l` = 56050；工作树 942 MB（.git 159 MB）。
- 坑：Windows 上含保留名（如 `drivers/gpu/drm/nouveau/nvkm/subdev/i2c/aux.c`）导致 checkout 失败，需 `-c core.protectNTFS=false -c core.longpaths=true`；checkout 后少量文件因大小写/属性显示 modified（仅工作树问题）。
- 树内可见：`arch/arm64/configs/` 存在 5 个 sprd_*sharkl3* defconfig；`drivers/input/touchscreen/adaptive-ts/`（含 vendors/ats_focaltech.c）；`drivers/misc/sprdwcn_bsp/`；`# CONFIG_WCN_BOOT is not set`、`# CONFIG_WLAN is not set`、`CONFIG_SPRD_SIPC_SWCNBLK=y`（Wi-Fi/BT 模块不在 in-tree 构建里，外置模块由 vendor 提供）。

## 2. defconfig 解析计数（脚本 scripts/diff_configs.py，exit 0）
| 文件 | 有效 CONFIG 行数 |
|---|---|
| hx_defconfig_sharkl3（Hadenix） | 1291 |
| hx_defconfig_A1_EU（Hadenix） | 1280 |
| kx_defconfig（KevinXu07 lineage_qin2pro，4.14） | 1480 |
- Hadenix 两个 defconfig 之间有 85 项条目差异。
- kx 相对 hx_sharkl3：kx 多 333 项、少 144 项（仅键集合比较）。

## 3. 关键子系统配置差异（节选）
| 子系统 | Hadenix 4.4.147 (sharkl3) | KevinXu07 4.14.199 (lineage_qin2pro) | 备注 |
|---|---|---|---|
| 触摸（FocalTech） | `CONFIG_TOUCHSCREEN_ADAPTIVE=y`、`..._VENDOR_FOCALTECH=y`、`CONFIG_TOUCHSCREEN_PROPERTIES=y` | `CONFIG_TOUCHSCREEN_FOCALTECH_TS=y`（另有 adaptive 宏存在？kx-only 列出 FOCALTECH_TS；两表均含 ADAPTIVE 相关 grep 只匹配 hx，见下注） | 驱动接口不同（ats_* vs fts 类）；改名/迁移需按原厂 DTB compatible 判定 |
| 显示 | `DRM=y`、`DRM_BRIDGE=y`、`FB=y`、`FB_CMDLINE=y` | `DRM_SPRD=y`、`DRM_SPRD_GSP=y`、`DRM_MIPI_DSI=y`、`DRM_PANEL=y` 等 | kx 启用完整 DRM 面板栈；hx 是否用 FB/SPRD 面板驱动待查源码 |
| 音频 | `SND_SOC_SPRD`、`SND_SOC_SPRD_CODEC_SC2721` 等 | 同左 + `SND_SOC_SPRD_SHARKL3=y` | 4.14 配置名更细分 |
| 充电/PMIC | `CHARGER_SC2721=y`、`CHARGER_FAN54015=y`、`CHARGER_BQ2560X=y`、`REGULATOR_SC2721=y` | `CHARGER_SC2703=y`、`CHARGER_FAN54015=y`、`CHARGER_ETA6937=y`、`REGULATOR_FAN53555=y`、`REGULATOR_SC2721=y` | SC2721 vs SC2703 等需原厂 config 判定 |
| LED | `LEDS_SPRD_BLTC_RGB=m` | `LEDS_SC27XX_BLTC=y` | — |
| MMC | `MMC_SPRD_SDHCR11` | `+ MMC_CRYPTO`、`MMC_FFU_FUNCTION`、`MMC_SPRD_BOOTDEVICE` | — |
| USB 网络 | — | `USB_MUSB_GADGET`、`USB_NET_*`、`USB_SC27XX_TYPEC` 等 | kx 有 USB 网络/typec 配置 |
| SIPC | `SPRD_SIPC`、`SPRD_SIPC_SWCNBLK=y` 等 | `+ WCN_SIPC` | — |

注：上表 `grep -E '^CONFIG_TOUCHSCREEN_ADAPTIVE...'` 对 kx 的匹配结果为 kx 同样含 ADAPTIVE 两项（diff_configs 的 kx-only 仅列出 FOCALTECH_TS 等）；待原厂 DTB/defconfig 确定实际启用哪一条。

## 4. KevinXu07 DTS（对照，不采用）
- `qin2pro-dtb/merged-sp9863a-1h10.dts`（4758 行，151593 字节）为合并的 4.14 DTS 导出。
- 其中含：`dsi@63100000` / `compatible = "sprd,dsi-host"` / `panel { compatible = "sprd,generic-mipi-panel" }`；触摸 `controller = "focaltech,FT5436"`；DSI 4 lane、rgb888。
- 这些仍是第三方移植文件中的值，需实机 `/sys/firmware/devicetree/base` 或原厂 DTB 复核。

## 5. 判断
- Hadenix 4.4.147 与 KevinXu07 4.14.199 属不同 BSP 代际，defconfig 差异（333/144 项）与驱动接口差异说明不能直接互相移植配置。
- 目前无法用公开材料证明原厂 Qin 4.4.147 与候选 A 的匹配度：缺原厂 boot/recovery/config/DTS/符号。P1 门槛未过。
- 不做任何刷机/设备改动。

