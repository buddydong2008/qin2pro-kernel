# NOTES-110 / E-106：GPU·指纹·ALS vendor 模块 ABI 核对与实例化来源

实验 ID：E-106｜日期：2026-12-25｜当前 commit：35855e1（本轮改动未提交前）
主假设：H-087 —— stock pvrsrvkm.ko / microarray_fp.ko / tcs3430.ko 在 E-056/E-097 内核上会与 WCN 模块同样出现 __versions CRC 不匹配；H-088 —— 二者不靠 DT status 探测，而由 vendor init 脚本 insmod。
可证伪条件：若某模块 missing=0 且 mismatch=0，则可在本内核直接加载，H-087 被否。

对照组及已知状态：E-070/E-072/E-078 已证 sprdwl_ng/sprdbt_tty/sprd_fm 在 E-056 上 CRC 失配（config 相同、非 config 根因）。
唯一因果变量：被测模块由 stock vendor 二进制换成本次拉取的三份文件；内核 symvers 固定（module_layout 0xe76c9f7d）。
实测：microarray_fp.ko 59/0/29、tcs3430.ko 44/0/29、pvrsrvkm.ko 258/0/134（total/missing/mismatch），三模块自身 module_layout=0xbcfc8bf4。
操作：只读挂载 /vendor（mmcblk0p32, ro）→ adb pull 三模块 → 本地 check_ko_crc.py 比对；未 insmod、未刷写、未重启（除本轮末尾 cold boot 验证属 E-117）。
预期结果：全部 mismatch>0。
实际观察：见 research/evidence/2026-12-25/e106_gpu_fp_als_abi.txt。
结论：PASS（H-087 CONFIRMED 静态；H-088 CONFIRMED，init.microarray.rc/init.tcs3430.rc 明写 insmod）。
替代解释/局限：CRC 失配不代表运行时不兼容的“唯一可能”，但 modversions 内核会直接拒绝加载；未在设备上尝试 insmod 以避免无谓 taint/崩溃风险。
回退：无写入，无需回退；/vendor 只读挂载在重启后消失。
下一步：三条路线（a）用 E-072 同法以 E-056 config 自建 tcs3430/microarray_fp（有源码）；（b）pvrsrvkm 需 4.14 rogue 源适配 4.4（realme C21Y 树）或维持 stock Android 用户态；（c）先做功能侧验证（Android vendor HAL 是否依赖这些模块）。
