logs/E-021 — scheme B 签名候选与 DHTB trailer 静态验证工具输出（2026-12-20）

- `new_recovery_footer_info.txt`：E-021 signed recovery 的 avbtool info_image 输出（pubkey sha1 2597c218…，SHA256_RSA4096，rollback 0，flags 0，release 1.1.0，hash descriptor recovery）。
- `orig_twrp_footer_info.txt`：当前 TWRP recovery 的 footer 输出（pubkey sha1 29dc6574…，original image size 31,309,824）。
- `recovery_footer_compare.txt`：原 TWRP 与新 signed recovery footer 对照；payload_prefix_equal_unsigned True；unsigned_tail_zero True。
- `structural_check.txt`：新/旧 vbmeta 结构对比；除 recovery descriptor 公钥（29dc6574…→2597c218…）外其余 10 个 descriptor 逐字节相同；DHTB magic/version/size 相同，hash 更新为前 16,384 B 的 SHA-256；差异字节 1595 仅位于 auth/key/DHTB 区。
- `verify_summary.txt`：avbtool verify_image 输出（新 vbmeta 签名+11/11 chain descriptor；signed recovery footer/hash）；两段 RC=0。

边界：仅静态签名/验证，未写设备、未重启、未进 fastboot、未刷写；包含私有公钥哈希但无密钥或签名镜像本体。完整记录见 research/NOTES-021.md 与 research/evidence/2026-12-20/e021_scheme_b_signing.txt。
