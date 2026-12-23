#!/usr/bin/env python3
"""Pack a raw arm64 Image (and optional replacement ramdisk) into a Qin 2 Pro boot v1 template.

Designed for P3 single-variable candidate images: the template's kernel payload is
replaced, and an optional --ramdisk replaces the ramdisk; otherwise the template
ramdisk is preserved. recovery_dtbo and all other header fields are preserved
except kernel_size, ramdisk_size when --ramdisk is given, payload offsets when
their positions shift, and the AOSP boot v1 header id (SHA1 over
kernel/ramdisk/second/recovery_dtbo each followed by little-endian uint32 length,
zero-padded to 32 bytes, as in Android 9 mkbootimg).
The output is partition-sized; bytes after end_off are zeroed, which removes any
embedded AVB vbmeta block and the AVB footer from the template (unsigned artifact).
No device flashing is performed.

Template requirements: ANDROID! boot header v1, page_size 2048, header_size 1648.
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
OFF_CMDLINE = 64
CMDLINE_LEN = 512
OFF_RECOVERY_DTBO_SIZE = 1632
OFF_RECOVERY_DTBO_OFFSET = 1636
OFF_HEADER_SIZE = 1644
OFF_ID = 576
ID_LEN = 32


def sha256(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def align_up(n: int, a: int = PAGE) -> int:
    return (n + a - 1) // a * a


def boot_id_v1(kernel: bytes, ramdisk: bytes, second: bytes, recovery_dtbo: bytes) -> bytes:
    h = hashlib.sha1()
    for part in (kernel, ramdisk, second, recovery_dtbo):
        h.update(part)
        h.update(struct.pack('<I', len(part)))
    return h.digest().ljust(ID_LEN, b'\0')


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--template', required=True, help='boot v1 image with ramdisk/recovery_dtbo')
    ap.add_argument('--kernel', required=True, help='raw arm64 Image')
    ap.add_argument('--ramdisk', help='optional replacement ramdisk payload')
    ap.add_argument('--append-cmdline', default='', help='space-separated tokens appended to boot header cmdline if absent')
    ap.add_argument('--out', required=True)
    args = ap.parse_args()
    tpl = Path(args.template).read_bytes()
    kernel = Path(args.kernel).read_bytes()
    if len(tpl) < PAGE or tpl[:8] != b'ANDROID!':
        raise SystemExit('template is not an ANDROID! boot image')
    page = struct.unpack_from('<I', tpl, OFF_PAGE_SIZE)[0]
    hdr_ver = struct.unpack_from('<I', tpl, OFF_HEADER_VERSION)[0]
    hdr_size = struct.unpack_from('<I', tpl, OFF_HEADER_SIZE)[0]
    if page != PAGE or hdr_ver != 1 or hdr_size != 1648:
        raise SystemExit('unexpected template: page=%d header_version=%d header_size=%d' % (page, hdr_ver, hdr_size))
    ksize = struct.unpack_from('<I', tpl, OFF_KERNEL_SIZE)[0]
    template_rsize = struct.unpack_from('<I', tpl, OFF_RAMDISK_SIZE)[0]
    ssize = struct.unpack_from('<I', tpl, OFF_SECOND_SIZE)[0]
    rdsize = struct.unpack_from('<I', tpl, OFF_RECOVERY_DTBO_SIZE)[0]
    rd_off_hdr = struct.unpack_from('<Q', tpl, OFF_RECOVERY_DTBO_OFFSET)[0]
    if template_rsize == 0 and rdsize == 0:
        raise SystemExit('template has no ramdisk/recovery_dtbo; use pack_bootimg_qin.py')
    if len(kernel) < 0x3c or kernel[0x38:0x3c] != b'ARMd':
        raise SystemExit('kernel is not a raw arm64 Image (ARMd magic missing at 0x38)')
    # Old payload offsets computed from the template header.
    old_ramdisk_off = PAGE + align_up(ksize)
    old_dtbo_off = old_ramdisk_off + align_up(template_rsize)
    old_end = old_dtbo_off + align_up(rdsize)
    if rd_off_hdr not in (0, old_dtbo_off):
        raise SystemExit('template recovery_dtbo_offset mismatch: header=%d computed=%d' % (rd_off_hdr, old_dtbo_off))
    if old_end > len(tpl):
        raise SystemExit('template payload end exceeds file size')
    ramdisk = tpl[old_ramdisk_off:old_ramdisk_off + template_rsize]
    second = tpl[old_ramdisk_off + align_up(template_rsize):old_ramdisk_off + align_up(template_rsize) + ssize] if ssize else b''
    dtbo = tpl[old_dtbo_off:old_dtbo_off + rdsize] if rdsize else b''
    if args.ramdisk:
        ramdisk = Path(args.ramdisk).read_bytes()
    rsize = len(ramdisk)
    # New layout.
    new_ramdisk_off = PAGE + align_up(len(kernel))
    new_second_off = new_ramdisk_off + align_up(rsize)
    new_dtbo_off = new_second_off + align_up(ssize)
    new_end = new_dtbo_off + align_up(rdsize)
    if new_end > len(tpl):
        raise SystemExit('new payload exceeds template file size')
    header = bytearray(tpl[:hdr_size])
    old_cmdline_bytes = bytes(header[OFF_CMDLINE:OFF_CMDLINE + CMDLINE_LEN]).split(b'\0', 1)[0]
    old_cmdline = old_cmdline_bytes.decode('utf-8', 'strict')
    new_cmdline = old_cmdline
    if args.append_cmdline:
        existing = old_cmdline.split()
        for tok in args.append_cmdline.split():
            if tok not in existing:
                new_cmdline = (new_cmdline + ' ' + tok).strip()
                existing.append(tok)
        enc = new_cmdline.encode('utf-8')
        if len(enc) >= CMDLINE_LEN:
            raise SystemExit('cmdline too long: %d bytes (max %d)' % (len(enc), CMDLINE_LEN - 1))
        header[OFF_CMDLINE:OFF_CMDLINE + CMDLINE_LEN] = enc + b'\0' * (CMDLINE_LEN - len(enc))
    struct.pack_into('<I', header, OFF_KERNEL_SIZE, len(kernel))
    struct.pack_into('<I', header, OFF_RAMDISK_SIZE, rsize)
    if rdsize:
        struct.pack_into('<Q', header, OFF_RECOVERY_DTBO_OFFSET, new_dtbo_off)
    out = bytearray(len(tpl))  # zero-filled; strips old vbmeta/footer after new_end
    out[:hdr_size] = header
    new_id = boot_id_v1(kernel, ramdisk, second, dtbo)
    out[OFF_ID:OFF_ID + ID_LEN] = new_id
    out[PAGE:PAGE + len(kernel)] = kernel
    if ramdisk:
        out[new_ramdisk_off:new_ramdisk_off + len(ramdisk)] = ramdisk
    if second:
        out[new_second_off:new_second_off + len(second)] = second
    if dtbo:
        out[new_dtbo_off:new_dtbo_off + len(dtbo)] = dtbo
    Path(args.out).write_bytes(out)
    # Checks.
    ok_ramdisk = out[new_ramdisk_off:new_ramdisk_off + rsize] == ramdisk
    ok_dtbo = out[new_dtbo_off:new_dtbo_off + rdsize] == dtbo
    post = out[new_end:]
    print('template:', len(tpl), sha256(tpl))
    print('template_kernel_size:', ksize, 'new_kernel_size:', len(kernel))
    print('template_ramdisk_size:', template_rsize, 'new_ramdisk_size:', rsize, 'template_second_size:', ssize, 'template_recovery_dtbo_size:', rdsize)
    print('old_ramdisk_off:', old_ramdisk_off, 'old_dtbo_off:', old_dtbo_off, 'old_end:', old_end)
    print('new_ramdisk_off:', new_ramdisk_off, 'new_second_off:', new_second_off, 'new_dtbo_off:', new_dtbo_off, 'new_end:', new_end)
    print('kernel_sha256:', sha256(kernel))
    print('ramdisk_sha256:', sha256(ramdisk), 'ramdisk_preserved:', ok_ramdisk)
    print('recovery_dtbo_sha256:', sha256(dtbo), 'recovery_dtbo_preserved:', ok_dtbo)
    print('out_size:', len(out), 'out_sha256:', sha256(out))
    print('cmdline_before:', old_cmdline)
    print('cmdline_after:', bytes(out[OFF_CMDLINE:OFF_CMDLINE + CMDLINE_LEN]).split(b'\0', 1)[0].decode('utf-8'))
    print('template_id:', tpl[OFF_ID:OFF_ID + ID_LEN].hex())
    print('new_header_id:', new_id.hex())
    print('avb_magic_after_end:', b'AVBf' in post or b'AVB0' in post)
    print('avb_footer_present:', out[-64:-60] == b'AVBf')
    diffs = [i for i in range(hdr_size) if out[i] != tpl[i]]
    expected = set(range(OFF_KERNEL_SIZE, OFF_KERNEL_SIZE + 4))
    expected |= set(range(OFF_RAMDISK_SIZE, OFF_RAMDISK_SIZE + 4))
    if rdsize:
        expected |= set(range(OFF_RECOVERY_DTBO_OFFSET, OFF_RECOVERY_DTBO_OFFSET + 8))
    expected |= set(range(OFF_ID, OFF_ID + ID_LEN))
    if new_cmdline != old_cmdline:
        expected |= set(range(OFF_CMDLINE, OFF_CMDLINE + CMDLINE_LEN))
    print('header_diff_offsets:', diffs)
    print('header_other_fields_identical:', set(diffs) <= expected)
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
