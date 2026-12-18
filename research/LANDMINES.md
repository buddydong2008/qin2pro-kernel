# LANDMINES.md — 环境与已知坑

## 执行环境
- **GitHub API**：本机 `curl` 经 `http(s).proxy=http://127.0.0.1:10808` 可直连；token 在 `C:/Users/drq-b/dsh/.gh_token`（**不得打印/提交**），认证后 5000 req/h。`gh` CLI 未安装。
- **Python 默认编码 GBK**：解析 UTF-8 JSON/文件须 `PYTHONIOENCODING=utf-8` 且 `open(..., encoding='utf-8', errors='replace')`，否则 `UnicodeDecodeError`。
- **web_search**：可返回来源列表，但可能 >60s 才返回（单次 query 更稳）；`web_fetch` 本机曾 fetch failed，正文走 curl。
- **fl_bash 传参**：对象里不能带 `undefined` 字段（binding 需 lossless JSON）；`tools.fl_bash` 的 `workdir` 省略即可。
- 工具调用若在 `Promise.all` 中一个 reject，其他仍可能已执行完毕（以文件为准）。

## 数据/安全
- `.dbg/qin2-et.toml`、`.dbg/90-et-qin2.sh` 等历史文件含 EasyTier `network_secret`：**禁止复制到本仓库/日志/报告**。
- `.gh_token` 同属密钥：只引用路径，不进仓库。
- 本仓库不含任何第三方专有二进制（vendor 树的 .ko/.so 仅列路径清单）。

## 第三方仓库中的错误/误导
- `nos1609/qin2pro_devicetree_recovery` 名字带 qin2pro，实为 Realme RMX3231/RMX3235 树（BoardConfig: `DEVICE_PATH := device/realme/RMX3235`）——不采用。
- `KevinXu07/android_device_qin_qin2pro` BoardConfig.mk:16 `TARGET_BOARD_PLATFORM_GPU := mali-g8mp2` 与 Unisoc PowerVR GE8322 不符——不采用。
- 第三方声明（分区大小、offsets、cmdline）一律待实机/原厂镜像复核，不作为刷机参数。

## 未验证的第三方线索
- KevinXu07 4.14.199 移植：声称能启动 LineageOS 19.1，但 README 自述 WIP（touch fail/audio fail/相机/基带未通）。其文档与实际状态可能随时间变化。
- 社区 PAC（v1.1.0/v1.1.6）版本与实机 build 的匹配关系未知。
