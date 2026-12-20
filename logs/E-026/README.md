# E-026 logs

E-026：FTS V2_2 补丁 0007 对齐 stock 风格 `fts_resume_work` 与 feature 开关（2026-12-21，仅云端构建/静态）。

- `build.log`：clean-e026（Hadenix 02656cbf + 0001..0007）`qin2pro_fts_v22_defconfig` GCC 4.9 构建日志（BUILD_RC=0，0 warning/0 error）。
- `defconfig.log` / `olddefconfig.log` / `worktree-add.log`：配置与 worktree 创建日志。
- `resolved.config`：109,171 B sha256 `281b6eab…`，与 E-024/E-025 相同。
- `fts-symbols.txt`、`resume-related.nm`、`vmlinux.nm`：符号提取（candidate 153 个 `fts_*`，missing 0）。
- `features-after.txt` / `source-diff-stat.txt` / `modules-info.txt` / `modules-list.txt` / `kernel-release.txt`：补丁后配置、补丁统计、模块/版本信息。
- `dis_stock_fts_resume_work.txt` / `dis_candidate_fts_resume_work.txt` / `candidate_resume.dis` / `dis_cmp.txt`：stock 与候选 `fts_resume_work` 反汇编及对照（均 0x160/88 ins，归一化比 0.8864，非等价）。
- `e026_build.sh` / `e026_disasm_cmp.py`：构建与反汇编对照脚本。
- `sha256sums.txt`：VM 端产物哈希摘要。

边界：大二进制（Image 17,302,112 B、Image.gz 6,997,888 B、vmlinux 192,727,096 B）仅留 VM `/home/drq-b/projects/qin2pro/out/E-026/` 与 `out/e026-resume/`；未加载模块、未运行/启动、未重封 boot、未写/刷写/重启设备；runtime/触摸/升级 NOT_TESTED（C-076/H-038）。
