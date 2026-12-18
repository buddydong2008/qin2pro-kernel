#!/usr/bin/env python3
"""Inspect an Android boot/recovery image header (v0-v2) and optionally extract payloads.

Usage: bootimg_inspect.py IMAGE [--out DIR]
Prints parsed header fields, payload sizes/offsets, compression signatures,
arm64 Image magic check, and IKCONFIG markers. Optional extraction saves
kernel/ramdisk/second/dtbo and tries gzip/lz4 decompression of kernel.
"""
import sys, os, struct, hashlib, gzip, io

def sha256(b):
    return hashlib.sha256(b).hexdigest()

def align(x, p):
    return (x + p - 1) & ~(p - 1)

def parse(path):
    d = open(path, 'rb').read()
    magic = d[:8]
    if magic != b'ANDROID!':
        return {'path': path, 'size': len(d), 'magic': magic.hex(), 'error': 'not ANDROID! magic'}
    f = struct.unpack_from('<4sIIIIIII', d, 0)  # unused
    (kernel_size, kernel_addr, ramdisk_size, ramdisk_addr, second_size, second_addr, tags_addr) = struct.unpack_from('<7I', d, 8)
    page_size = struct.unpack_from('<I', d, 36)[0]
    header_version = struct.unpack_from('<I', d, 40)[0]
    os_version = struct.unpack_from('<I', d, 44)[0]
    name = d[48:64].split(b'\0')[0].decode('latin1')
    cmdline = d[64:576].split(b'\0')[0].decode('latin1')
    id_hex = d[576:608].hex()
    extra_cmdline = d[608:1632].split(b'\0')[0].decode('latin1')
    info = {
        'path': path, 'size': len(d), 'page_size': page_size, 'header_version': header_version,
        'os_version_raw': hex(os_version), 'os_version': '%d.%d.%d' % ((os_version >> 14) & 0x7f, (os_version >> 7) & 0x7f, os_version & 0x7f),
        'kernel_size': kernel_size, 'kernel_addr': hex(kernel_addr),
        'ramdisk_size': ramdisk_size, 'ramdisk_addr': hex(ramdisk_addr),
        'second_size': second_size, 'second_addr': hex(second_addr),
        'tags_addr': hex(tags_addr), 'name': name,
        'cmdline': cmdline, 'extra_cmdline': extra_cmdline, 'id': id_hex,
    }
    hdr_size = 1632
    if header_version >= 1:
        rec_dtbo_size, rec_dtbo_offset, header_size = struct.unpack_from('<IQI', d, 1632)
        info.update(recovery_dtbo_size=rec_dtbo_size, recovery_dtbo_offset=rec_dtbo_offset, header_size=header_size)
        hdr_size = max(hdr_size, header_size)
    if header_version >= 2:
        dtb_size, dtb_addr = struct.unpack_from('<IQ', d, 1648)
        info.update(dtb_size=dtb_size, dtb_addr=hex(dtb_addr))
        hdr_size = max(hdr_size, 1660)
    info['header_end'] = hdr_size
    # payload offsets
    off = align(page_size, page_size)
    k_off = off
    off += align(kernel_size, page_size)
    r_off = off
    off += align(ramdisk_size, page_size)
    s_off = off
    off += align(second_size, page_size)
    if header_version >= 1:
        rec_off = off
        off += align(info.get('recovery_dtbo_size', 0), page_size)
    if header_version >= 2:
        dtb_off = off
        off += align(info.get('dtb_size', 0), page_size)
    info['kernel_off'] = k_off
    info['ramdisk_off'] = r_off
    info['second_off'] = s_off
    if header_version >= 1:
        info['recovery_dtbo_off'] = rec_off
    if header_version >= 2:
        info['dtb_off'] = dtb_off
    info['end_off'] = off
    return info, d

def sig(d):
    if d[:2] == b'\x1f\x8b': return 'gzip'
    if d[:4] == b'\x04\x22\x4d\x18': return 'lz4-frame'
    if d[:4] == b'\x02\x21\x4c\x18': return 'lz4-legacy'
    if d[:4] == b'\x28\xb5\x2f\xfd': return 'zstd'
    if d[:6] == b'\xfd7zXZ\x00': return 'xz'
    if d[:5] == b'BZh9\x1f': return 'bzip2'
    if d[:4] == b'\x89LZO': return 'lzo'
    return 'raw/unknown'

def main():
    path = sys.argv[1]
    out = None
    if '--out' in sys.argv:
        out = sys.argv[sys.argv.index('--out') + 1]
    parsed = parse(path)
    if isinstance(parsed, dict):
        print(parsed); return
    info, d = parsed
    for k, v in info.items():
        print('%s: %s' % (k, v))
    k = d[info['kernel_off']:info['kernel_off'] + info['kernel_size']]
    r = d[info['ramdisk_off']:info['ramdisk_off'] + info['ramdisk_size']]
    print('kernel_sha256:', sha256(k))
    print('kernel_sig:', sig(k), 'first16:', k[:16].hex())
    print('ramdisk_sha256:', sha256(r))
    print('ramdisk_sig:', sig(r), 'first16:', r[:16].hex())
    if info['second_size']:
        s = d[info['second_off']:info['second_off'] + info['second_size']]
        print('second_sha256:', sha256(s), 'sig:', sig(s))
    if info.get('recovery_dtbo_size'):
        o = info['recovery_dtbo_off']
        x = d[o:o + info['recovery_dtbo_size']]
        print('recovery_dtbo_sha256:', sha256(x), 'sig:', sig(x))
    if info.get('dtb_size'):
        o = info['dtb_off']
        x = d[o:o + info['dtb_size']]
        print('dtb_sha256:', sha256(x), 'sig:', sig(x))
    out_d = d
    if sig(k) == 'gzip':
        try:
            ku = gzip.decompress(k)
            print('kernel_decompressed_size:', len(ku))
            print('kernel_decompressed_sha256:', sha256(ku))
            print('arm64_image_magic:', ku[0x38:0x3c] == b'ARM\x64', 'code0:', ku[:4].hex())
            for m in (b'IKCFG_ST', b'IKCFG_ED'):
                idx = ku.find(m)
                print(m.decode(), 'at:', idx)
                if idx >= 0:
                    print('  ctx:', ku[max(0, idx-8):idx+16])
            out_d = ku
            if out:
                os.makedirs(out, exist_ok=True)
                open(os.path.join(out, 'kernel.decompressed'), 'wb').write(ku)
        except Exception as e:
            print('kernel gzip decompress failed:', e)
    if out:
        os.makedirs(out, exist_ok=True)
        open(os.path.join(out, 'kernel'), 'wb').write(k)
        open(os.path.join(out, 'ramdisk'), 'wb').write(r)
        if info['second_size']:
            open(os.path.join(out, 'second'), 'wb').write(d[info['second_off']:info['second_off'] + info['second_size']])
        if info.get('recovery_dtbo_size'):
            o = info['recovery_dtbo_off']
            open(os.path.join(out, 'recovery_dtbo'), 'wb').write(d[o:o + info['recovery_dtbo_size']])
        if info.get('dtb_size'):
            o = info['dtb_off']
            open(os.path.join(out, 'dtb'), 'wb').write(d[o:o + info['dtb_size']])
    # trailing region after header_end
    print('bytes_after_page0_header:', info['size'] - info['header_end'])

if __name__ == '__main__':
    main()
