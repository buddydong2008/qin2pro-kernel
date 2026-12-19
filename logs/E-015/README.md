# logs/E-015 — boot v1 header id 单变量修正（静态封装）日志

来源：本机 `C:/Users/drq-b/dsh/qin2pro-kernel`（工具脚本）与 `C:/Users/drq-b/dsh/qin2pro-local/E-015/`（私有镜像与原始输出）。

- `pack-e015.txt`：E-015 候选封装输出；`pack-repro.txt`：同模板/同 kernel 重封装的复现输出（哈希相同）。
- `inspect-e015.txt` / `inspect-repro.txt`：`bootimg_inspect.py` 解析输出。
- `cmp-e012-e015.txt`：E-012 与 E-015 的 `cmp -l` 原始输出（仅 20 行，offset 577..596）；比较返回 rc=1 表示存在差异，预期。
- `boot-id-check.txt`：`scripts/bootimg_id_check.py` 对四个参考镜像（PAC boot/recovery、国际版 boot、设备当前 boot）、E-012、E-015 与复现镜像的实测输出。

私有镜像不入库：E-015 候选 `qin2pro-local/E-015/boot/boot-qin2pro-e015-e010kernel-unsigned.img`（36,700,160 B，sha256 `6946c6ef…`），模板 `qin2pro-local/device-backup/boot-current-readonly.img`（sha256 `e0a0a46c…`），kernel `qin2pro-local/E-010/artifacts/Image`（sha256 `a9e0c502…`）。本实验仅静态封装/解析；未刷写、未重启、未启动，bootloader 接受性 UNKNOWN。
