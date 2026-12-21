#!/usr/bin/env python3
"""Compare stock 12117 and E-029 FT8006P disassembly / struct dumps (static E-030)."""
import argparse
import re
import sys

FUNCS = [
    'fts_ft8006p_upgrade_mode',
    'fts_ft8006p_upgrade',
    'fts_ft8006p_param_upgrade',
    'fts_ft8006p_lic_upgrade',
    'fts_ft8006p_get_hlic_ver',
]


def load_dis(path):
    rows = []
    with open(path, encoding='utf-8', errors='replace') as fp:
        for line in fp:
            m = re.match(r'^\s*[0-9a-f]+:\s+[0-9a-f]+\s+(.*)$', line)
            if m:
                rows.append(m.group(1).strip())
    return rows


def norm(s, mode):
    s = re.sub(r'<[^>]*>', '', s)
    s = re.sub(r'\b[0-9a-fA-F]{8,}\b', 'ADDR', s)
    s = re.sub(r'0x[0-9a-fA-F]+', 'IMM', s)
    if mode == 'imm':
        s = re.sub(r'#\d+', '#IMM', s)
    return re.sub(r'\s+', ' ', s).strip()


def parse_hexdump(path):
    data = {}
    base = None
    with open(path, encoding='utf-8', errors='replace') as fp:
        for line in fp:
            m = re.match(r'^\s*([0-9a-f]{8,})\s+((?:[0-9a-f]{8}\s+){1,4})', line)
            if not m:
                continue
            addr = int(m.group(1), 16)
            words = m.group(2).split()
            if base is None:
                base = addr
            for i, w in enumerate(words):
                raw = bytes.fromhex(w)
                for j, b in enumerate(raw):
                    data[addr - base + i * 4 + j] = b
    return base, data


def byte(data, off):
    return data.get(off, 0)


def u32(data, off):
    return int.from_bytes(bytes(byte(data, off + i) for i in range(4)), 'little')


def u64(data, off):
    return int.from_bytes(bytes(byte(data, off + i) for i in range(8)), 'little')


def dump_struct(label, base, data, base_addr):
    print(f'[{label}] struct_base=0x{base_addr:x} dumped_bytes={len(data)}')
    fields = [
        ('ctype0_u64', 0, 8), ('newmode', 0x20, 4), ('fwveroff', 0x24, 4),
        ('fwcfgoff', 0x28, 4), ('appoff', 0x2c, 4), ('licoff', 0x30, 4),
        ('paramcfgoff', 0x34, 4), ('paramcfgveroff', 0x38, 4),
        ('paramcfg2off', 0x3c, 4), ('hid_supported', 0x40, 1),
        ('byte_41', 0x41, 1), ('byte_42', 0x42, 1), ('byte_43', 0x43, 1),
        ('byte_44', 0x44, 1), ('byte_45', 0x45, 1), ('byte_46', 0x46, 1),
        ('byte_47', 0x47, 1), ('pramboot_ptr', 0x48, 8), ('pb_length', 0x50, 8),
        ('init', 0x58, 8), ('upgrade', 0x60, 8), ('get_hlic_ver', 0x68, 8),
        ('lic_upgrade', 0x70, 8), ('param_upgrade', 0x78, 8), ('force_upgrade', 0x80, 8),
    ]
    for name, off, width in fields:
        if width == 1:
            val = byte(data, off)
        elif width == 4:
            val = u32(data, off)
        else:
            val = u64(data, off)
        print(f'  {name:18s} off=0x{off:02x} value=0x{val:x}')


def main():
    if hasattr(sys.stdout, 'reconfigure'):
        sys.stdout.reconfigure(newline='\n')
    ap = argparse.ArgumentParser()
    ap.add_argument('--stock-dir', required=True)
    ap.add_argument('--cand-dir', required=True)
    args = ap.parse_args()
    sd = args.stock_dir.rstrip('/\\')
    cd = args.cand_dir.rstrip('/\\')
    print('E-030 FT8006P static comparison (stock_12117 vs E-029 candidate)')
    print('== function instruction comparison ==')
    for fn in FUNCS:
        a = load_dis(f'{sd}/stock_{fn}.dis')
        b = load_dis(f'{cd}/cand_{fn}.dis')
        if not a or not b:
            print(f'{fn}: MISSING disassembly')
            continue
        ma = [x.split()[0] for x in a]
        mb = [x.split()[0] for x in b]
        a_addr = [norm(x, 'addr') for x in a]
        b_addr = [norm(x, 'addr') for x in b]
        a_imm = [norm(x, 'imm') for x in a]
        b_imm = [norm(x, 'imm') for x in b]
        n = min(len(a), len(b))
        print(f'{fn}: stock_ins={len(a)} cand_ins={len(b)} mnemonic_eq={sum(x == y for x, y in zip(ma, mb))}/{n} '
              f'addr_norm_eq={sum(x == y for x, y in zip(a_addr, b_addr))}/{n} '
              f'imm_norm_eq={sum(x == y for x, y in zip(a_imm, b_imm))}/{n}')
        for i in range(n):
            if a_addr[i] != b_addr[i]:
                print(f'  addr_norm_diff #{i + 1}: stock={a[i]} | cand={b[i]}')
    print('== struct dump comparison ==')
    sbase, sdata = parse_hexdump(f'{sd}/stock_upgrade_func_ft8006p.hex')
    cbase, cdata = parse_hexdump(f'{cd}/cand_upgrade_func_ft8006p.hex')
    dump_struct('stock', sbase, sdata, sbase)
    dump_struct('candidate', cbase, cdata, cbase)
    print('struct_offset_diffs(0x00..0x87):',
          [hex(o) for o in range(0x88) if sdata.get(o, 0) != cdata.get(o, 0)])
    print('== FT8006P boot-id / valid-id accepted pairs ==')
    valid = [(0x86, 0x22)]
    invalid = [(h, l) for h in range(256) for l in range(256)
               if (h, l) in ((0x86, 0x22), (0x86, 0xa2))]
    stock_invalid = [(h, l) for h in range(256) for l in range(256)
                     if h == 0x86 and (l & 0x7f) == 0x22]
    print('candidate VALID match:', [f'{h:02x}{l:02x}' for h, l in valid])
    print('stock VALID match: [8622]')
    print('candidate INVALID match:', [f'{h:02x}{l:02x}' for h, l in invalid])
    print('stock INVALID match:', [f'{h:02x}{l:02x}' for h, l in stock_invalid])
    print('INVALID pair sets equal:', invalid == stock_invalid)
    return 0


if __name__ == '__main__':
    sys.exit(main())
