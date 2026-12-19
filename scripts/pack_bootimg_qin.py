#!/usr/bin/env python3
"""Pack a raw arm64 Image into a Qin 2 Pro boot image template (header v1, page 2048).

Inputs are the stock boot.img (ANDROID! header + AVB footer) and a raw arm64 Image
(same format as arch/arm64/boot/Image, NOT Image.gz). The output preserves every
header field except kernel_size, pads the kernel to a 2048-byte page, and zero-fills
the remainder of the partition-sized image so the stock AVB footer is NOT retained.
This is an unsigned static-packaging artifact; it has no AVB footer and cannot pass
stock vbmeta verification. No device flashing is performed.
"""
import argparse, hashlib, struct
from pathlib import Path

PAGE = 2048
OFF_MAGIC = 0
OFF_KERNEL_SIZE = 8
OFF_RAMDISK_SIZE = 16
OFF_SECOND_SIZE = 24
OFF_PAGE_SIZE = 36
OFF_HEADER_VERSION = 40
OFF_RECOVERY_DTBO_SIZE = 1632
OFF_HEADER_SIZE = 1644


def sha256(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--template', required=True)
    ap.add_argument('--kernel', required=True, help='raw arm64 Image')
    ap.add_argument('--out', required=True)
    args = ap.parse_args()
    tpl = Path(args.template).read_bytes()
    kernel = Path(args.kernel).read_bytes()
    if len(tpl) < PAGE or tpl[:8] != b'ANDROID!':
        raise SystemExit('template is not an ANDROID! boot image')
    page = struct.unpack_from('<I', tpl, OFF_PAGE_SIZE)[0]
    hdr_ver = struct.unpack_from('<I', tpl, OFF_HEADER_VERSION)[0]
    hdr_size = struct.unpack_from('<I', tpl, OFF_HEADER_SIZE)[0]
    ramdisk_size = struct.unpack_from('<I', tpl, OFF_RAMDISK_SIZE)[0]
    second_size = struct.unpack_from('<I', tpl, OFF_SECOND_SIZE)[0]
    rec_dtbo_size = struct.unpack_from('<I', tpl, OFF_RECOVERY_DTBO_SIZE)[0]
    if page != PAGE or hdr_ver != 1 or hdr_size != 1648:
        raise SystemExit('unexpected template: page=%d header_version=%d header_size=%d' % (page, hdr_ver, hdr_size))
    if ramdisk_size or second_size or rec_dtbo_size:
        raise SystemExit('template is not a ramdisk=second=recovery_dtbo=0 boot image')
    if len(kernel) < 0x3c or kernel[0x38:0x3c] != b'ARMd':
        raise SystemExit('kernel is not a raw arm64 Image (ARMd magic missing at 0x38)')
    header = bytearray(tpl[:hdr_size])
    struct.pack_into('<I', header, OFF_KERNEL_SIZE, len(kernel))
    out = bytearray(len(tpl))  # partition-sized output, existing bytes zeroed
    out[:hdr_size] = header
    out[PAGE:PAGE + len(kernel)] = kernel
    # Subsequent bytes to len(tpl) remain zero (no ramdisk, no AVB footer).
    Path(args.out).write_bytes(out)
    k = out[PAGE:PAGE + len(kernel)]
    print('template_size:', len(tpl))
    print('template_sha256:', sha256(tpl))
    print('kernel_size:', len(kernel))
    print('kernel_sha256:', sha256(kernel))
    print('out_size:', len(out))
    print('out_sha256:', sha256(out))
    print('header_size:', hdr_size, 'page_size:', page, 'header_version:', hdr_ver)
    print('ramdisk_size:', struct.unpack_from('<I', out, OFF_RAMDISK_SIZE)[0],
          'second_size:', struct.unpack_from('<I', out, OFF_SECOND_SIZE)[0],
          'recovery_dtbo_size:', struct.unpack_from('<I', out, OFF_RECOVERY_DTBO_SIZE)[0])
    print('payload_sha256_matches:', sha256(k) == sha256(kernel))
    print('avb_footer_present:', out[len(out) - 64:len(out) - 60] == b'AVBf')
    # Verify only kernel_size changed inside the header relative to stock.
    diffs = [i for i in range(hdr_size) if out[i] != tpl[i]]
    print('header_diff_offsets:', diffs)
    print('header_other_fields_identical:', all(8 <= i < 12 for i in diffs))
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
