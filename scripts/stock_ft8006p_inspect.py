#!/usr/bin/env python3
"""Inspect the stock FT8006P upgrade_func/pramboot from the stock 12117 vmlinux ELF.

The stock ELF is not redistributed in this repository. Pass its path explicitly.
Stock-specific vaddrs were located from fts_ft8006p_upgrade_mode disassembly:
  upgrade_func_ft8006p = 0xffffff80090a7850 (referenced as adrp+0x850)
"""
import argparse, hashlib, os, re, struct, sys

DEFAULT_STRUCT = 0xffffff80090a7850
SRC_TABLES = [
    ('V2_2 FT8006 v1.4', 'focaltech_touch_V2_2/include/pramboot/FT8006_Pramboot_v1.4_20180319.i'),
    ('V2_2 FT8006U v0.6', 'focaltech_touch_V2_2/include/pramboot/FT8006U_Pramboot_V0.6_20171220.i'),
    ('V3 FT8006P v1.5', 'focaltech_touch_v3/include/pramboot/FT8006P_Pramboot_V1.5_20181119.i'),
]

def load_elf(path):
    d = open(path, 'rb').read()
    if d[:4] != b'\x7fELF' or d[4] != 2 or d[5] != 1:
        raise SystemExit('not a little-endian ELF64 file')
    e_phoff = struct.unpack_from('<Q', d, 0x20)[0]
    e_phentsize = struct.unpack_from('<H', d, 0x36)[0]
    e_phnum = struct.unpack_from('<H', d, 0x38)[0]
    segs = []
    for i in range(e_phnum):
        off = e_phoff + i * e_phentsize
        p_type, p_flags, p_offset, p_vaddr, p_paddr, p_filesz, p_memsz, p_align = struct.unpack_from('<IIQQQQQQ', d, off)
        if p_type == 1:
            segs.append((p_vaddr, p_vaddr + p_filesz, p_offset, p_filesz))
    return d, segs

def read_va(d, segs, vaddr, n):
    for start, end, off, size in segs:
        if start <= vaddr and vaddr + n <= end:
            fo = off + (vaddr - start)
            return d[fo:fo + n]
    raise SystemExit('vaddr %#x+%d not mapped' % (vaddr, n))

def parse_i(path):
    txt = open(path, 'r', errors='replace').read()
    txt = re.sub(r'/\*.*?\*/', '', txt, flags=re.S)
    txt = re.sub(r'//.*', '', txt)
    toks = re.findall(r'0[xX][0-9a-fA-F]+|\b\d+\b', txt)
    return bytes(int(x, 0) & 0xff for x in toks)

def sha(b):
    return hashlib.sha256(b).hexdigest()

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--stock-elf', required=True)
    ap.add_argument('--kernel-tree', required=True)
    ap.add_argument('--struct-vaddr', type=lambda x: int(x, 0), default=DEFAULT_STRUCT)
    ap.add_argument('--out-dir', default=None)
    args = ap.parse_args()
    d, segs = load_elf(args.stock_elf)
    print('stock_elf=%s' % args.stock_elf)
    print('stock_elf_size=%d' % len(d))
    print('stock_elf_sha256=%s' % sha(d))
    print('struct_vaddr=%#x' % args.struct_vaddr)
    b = read_va(d, segs, args.struct_vaddr, 136)
    print('struct_sha256=%s' % sha(b))
    ct = struct.unpack_from('<4Q', b, 0)
    print('ctype=' + ','.join(hex(x) for x in ct))
    fields = [(0x20, 'newmode'), (0x24, 'fwveroff'), (0x28, 'fwcfgoff'), (0x2c, 'appoff'),
              (0x30, 'licoff'), (0x34, 'paramcfgoff'), (0x38, 'paramcfgveroff'), (0x3c, 'paramcfg2off')]
    for off, name in fields:
        print('%s=%#x' % (name, struct.unpack_from('<I', b, off)[0]))
    print('bool_window=%s' % b[0x40:0x48].hex())
    ptr = struct.unpack_from('<Q', b, 0x48)[0]
    plen = struct.unpack_from('<I', b, 0x50)[0]
    print('pramboot_ptr=%#x' % ptr)
    print('pb_length=%d' % plen)
    print('function_ptrs=' + ','.join(hex(x) for x in struct.unpack_from('<6Q', b, 0x58)))
    pb = read_va(d, segs, ptr, plen)
    print('pramboot_sha256=%s' % sha(pb))
    print('pramboot_first32=%s' % pb[:32].hex())
    print('pramboot_last32=%s' % pb[-32:].hex())
    if args.out_dir:
        os.makedirs(args.out_dir, exist_ok=True)
        out = os.path.join(args.out_dir, 'stock_pramboot_ft8006p.bin')
        open(out, 'wb').write(pb)
        print('wrote=%s' % out)
    root = os.path.join(args.kernel_tree, 'drivers/input/touchscreen/zte_touchscreen')
    for label, rel in SRC_TABLES:
        arr = parse_i(os.path.join(root, rel))
        print('source=%s' % label)
        print('  path=%s' % rel)
        print('  length=%d sha256=%s' % (len(arr), sha(arr)))
        print('  first16=%s last16=%s' % (arr[:16].hex(), arr[-16:].hex()))
        n = min(len(arr), len(pb))
        diff = sum(1 for i in range(n) if arr[i] != pb[i])
        prefix = 0
        while prefix < n and arr[prefix] == pb[prefix]:
            prefix += 1
        print('  vs_stock_len_delta=%+d min_len=%d differing_bytes_in_min=%d common_prefix=%d' % (len(arr) - len(pb), n, diff, prefix))
    return 0

if __name__ == '__main__':
    sys.exit(main())
