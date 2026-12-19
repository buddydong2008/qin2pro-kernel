# logs/E-014 — 跨 O 目录 LDFLAGS_BUILD_ID= 单变量实验日志

来源：VM los-b1 `/home/drq-b/projects/qin2pro/`（经 cloud-idle/project-build.sh --project qin2pro）；本地副本 `C:/Users/drq-b/dsh/qin2pro-local/E-014/`。

- `e014_build_remote.sh`：实际执行的远端脚本（两轮全新 O 目录 `e014-bid-1/2`；make 命令行均带 `LDFLAGS_BUILD_ID=`）。
- `wrapper.log`：project-build 外层日志，含两轮退出码/告警计数/产物 sha256/cmp 结果（prewarm 基础设施行仅在此原件）。
- `detail.log`：2026-12-19T12:54:12Z 的 ELF 大小、分节哈希、strip-debug 哈希、模块调试节与路径字符串探测原始输出。
- `inspect-sanitized.log`：跨 O `strings`/节表/`cmp -l | wc -l` 检查（原 inspect.log 含 NUL，已用 `tr -d NUL` 去 NUL；不改内容）。
- `bootid_probe.py`、`bootid_probe2.py`、`bootid_verify.py`：构建期间本地/远端探测与 boot id 公式核对脚本。

重要说明：`detail.log` 第 21/60 行的 `.notes` size/hash 实际是 `objcopy --dump-section` 失败后残留的前一节临时文件（与 `.init.text` 357,948 B / 8bbb794c… 相同），不可引用为 `.notes` 证据。有效结论依据见 `research/evidence/2026-12-19/e014_detailed_compare.txt`（readelf Build ID=0、strip-debug 后一致、路径计数与 cmp 字节数）。

私有大文件（Image/Image.gz/vmlinux/模块）在 VM `$PROJECT_OUT/E-014/` 与 `out/e014-bid-1/2`，不入公库。
