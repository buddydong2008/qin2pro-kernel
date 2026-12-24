# NOTES-090 — E-090: PM progress prints at KERN_ERR + console_loglevel=4 diagnostic recovery

实验 ID / 日期 / 当前 commit: E-090 / 2026-12-24 (UTC+0800) / qin2pro-kernel main 1af991c（本轮文档提交前）
主假设及可证伪条件: 在 E-089（saudio 静音）之上把 PM 进度打印改为 KERN_ERR，并把诊断脚本的 console_loglevel 从 7 降到 4，
  可让 platform/noirq 挂死后的 ramoops console 环长时间保留 'calling/returned' 行。
  可证伪: 设备恢复后按 e090 脚本执行并挂死/重启，pstore console-ramoops 中没有任何 'calling  ' 行，或环内仍是电池/深睡刷屏。
对照组及已知状态: E-056 signed recovery（bd31e489…，4.4.147 #1）；E-089（dcebd705…，quiet-saudio）；E-080（f5501f04…，仅 cmdline）。
  已知 E-074: pm_test devices PASS（suspend/resume 完整），pm_test platform 后 ADB offline（C-143/H-081/H-090）。
唯一因果变量 / 其余组件是否哈希相同: 相对 E-089，内核仅多 pm-print-err.patch（5 处 pr_info/KERN_INFO→pr_err/KERN_ERR）；
  ramdisk aa93ef94… 与 recovery_dtbo 67523e7b… 与 E-056/E-089 相同；resolved.config 与 E-056 完全一致（affb55c4…）。
原厂/实验镜像 SHA-256 与大小: 实验 signed 5980ee2c2840bb2476830738c4e42756da27461a06fdd72b1e5523a4071cd558 / 41,943,040 B；
  payload 20a85a46… / 31,225,856 B；kernel Image 792c2693… / 17,306,720 B。原厂对照仍为 boot 备份 e0a0a46c…。
构建环境、命令、退出码: VM los-b1 / cloud-idle project-build.sh --project qin2pro / aarch64-linux-android-4.9；
  BUILD_RC=0 WARNINGS=0 ERRORS=0；构建脚本 qin2pro-local/work/e090_build_remote.sh（sha256 e4f624dd…）。
操作与真实设备身份/分区（脱敏）: 本轮 0 次实机写操作；设备全程 adb 'qin2pro offline'，fastboot 为空；未刷写、未重启。
预期结果: qin2pro 恢复在线后，刷入 E-090 并以 LOGLEVEL=4 执行 e090 脚本：
  - 返回则标记 RETURNED，说明 platform 测试未挂死（与 E-074 不一致，需复核混杂因素）；
  - 挂死则长按电源重启后 pstore console-ramoops 保留 'calling  <dev>+' 序列，最后一行无对应 'call <dev>+ returned'，
    由 scripts/e083_parse_pm_pstore.py 判定 HANG_IN_CALLBACK 并给出候选设备。
实际观察与完整日志链接: 尚未上机（NOT_RUN）。离线数据见 research/evidence/2026-12-24/e090_pm_err_diag_prep.txt。
结论: NOT_RUN（构建与签名 PASS，静态证据充分）。
替代解释 / 局限: 若挂死发生在 pm_test 5 s 等待之后（dpm_resume_noirq 逆序恢复中的第一个设备），
  最后一条 'calling' 将对应 resume 方向，脚本/解析器需要按方向判读；ramoops 仍可能被 KERN_ERR 级其它打印（若要更严格可再降）。
回退结果: 未上机，无回退。设备恢复后写 recovery 前需先只读确认三分区哈希，并保留 E-056 signed 作为回退镜像。
下一步: 设备恢复后先 capture-after-reboot-pstore.sh + e083 解析 → clean E-056 platform A/B（e084）→ 仍挂死再刷 E-090（5980ee2c…）按 LOGLEVEL=4 执行 e090 脚本 → 必要时 E-089/E-080/E-059 对照。
