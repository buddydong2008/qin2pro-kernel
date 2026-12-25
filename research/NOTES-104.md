# NOTES-104 — E-108 候选 recovery 打包+签名可复现（固定 salt 逐字节一致）

实验 ID / 日期 / 当前 commit: E-108 / 2026-12-25 / e1e79d1
主假设及可证伪条件: H-099 —— 用同一内核 Image、同一模板、同一私钥与同一固定 salt，重复执行 pack+avbtool 签名应产出逐字节相同的 recovery 镜像。反证：两次 unsigned 或 signed 的 sha256 任一不同。
对照组及已知状态: E-097 产物（unsigned 17e25b83…、signed 56a63bd4…，已由 E-105 刷入并正常运行 5 轮 suspend + 2 次冷启动）；E-095 已证内核 Image 在 LDFLAGS_BUILD_ID= 下逐字节可复现。
唯一因果变量 / 其余组件是否哈希相同: 仅重复执行的次数/时间不同；输入 Image 0cdfa3fb…、模板 bd31e489…（ramdisk aa93ef94…、dtbo 67523e7b…）、salt c3e93496…、密钥 keys/sign.pem 全部相同。
原厂/实验镜像 SHA-256 与大小: unsigned 17e25b830f32ab09288c97a3853d5b66029de27c7318d08e7d34058ffc3bfc8c；signed/payload 56a63bd43627db360bf9c3f8b46eb97972b329178ea2fb74d28e26c94c78cfb3（41,943,040 B）；payload 31,225,856 B；new_end 31,225,856。
构建环境、命令、退出码: Windows + python3；pack_bootimg_qin_full.py PACK_RC=0（两次）；avbtool add_hash_footer SIGN_RC=0（两次）；avbtool verify_image VERIFY_RC=0。
操作与真实设备身份/分区（脱敏）: 纯离线，无设备操作、无刷写。
预期结果: 两次 unsigned 与两次 signed 完全相同，且等于 E-097 已刷入镜像。
实际观察与完整日志链接: 见 research/evidence/2026-12-25/e108_pack_sign_repro.txt；r1/r2 unsigned 均 17e25b83…，r1/r2 signed 均 56a63bd4…（= E-105 刷入的镜像），CMP_R1R2=0。
结论: PASS
替代解释 / 局限: 使用固定 salt 才能复现；E-097 首次签名时 salt 为随机生成（已记录在 E-097/logs/sign.log）。未验证跨主机/跨工具版本一致性与不同 salt 的可启动性（footer 无关启动）。
回退结果: 不涉及真实分区；本地文件可随时重生成。
下一步: 设备恢复后继续 E-107（守护）与 E-106（vendor 模块 ABI）；P5 交付文档引用本条作为“可复现打包/签名”证据。
