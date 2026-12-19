#!/usr/bin/env python3
"""Semantic diff of two flattened device trees (FDT/DTB).

Ignores phandle numeric reassignment when both sides point to the same node path,
and reports real node/property differences plus phandle-only differences.
Usage: python dts_diff.py BASE_A.dtb BASE_B.dtb [--show-phandle-only] [--max-items N]
"""
import argparse
import struct
import sys

FDT_MAGIC = 0xd00dfeed
FDT_BEGIN_NODE = 1
FDT_END_NODE = 2
FDT_PROP = 3
FDT_NOP = 4
FDT_END = 9
SKIP_TOP = {'__symbols__', '__fixups__', '__local_fixups__'}


def align4(n):
    return (n + 3) & ~3


def parse_fdt(path):
    data = open(path, 'rb').read()
    if len(data) < 40:
        raise SystemExit(f'{path}: too short for FDT header')
    (magic, totalsize, off_struct, off_strings, off_rsv, ver, last,
     bootcpu, size_str, size_struct) = struct.unpack('>10I', data[:40])
    if magic != FDT_MAGIC:
        raise SystemExit(f'{path}: bad FDT magic 0x{magic:08x}')
    if totalsize > len(data):
        raise SystemExit(f'{path}: totalsize {totalsize} > file size {len(data)}')
    strings = data[off_strings:off_strings + size_str]

    def getstr(off):
        if off >= len(strings):
            return f'<bad-string-offset-{off}>'
        end = strings.find(b'\0', off)
        if end < 0:
            end = len(strings)
        return strings[off:end].decode('utf-8', 'replace')

    pos = off_struct
    end = off_struct + size_struct
    root = None
    stack = []
    while pos < end:
        if pos + 4 > end:
            raise SystemExit(f'{path}: truncated token at 0x{pos:x}')
        tok = struct.unpack('>I', data[pos:pos + 4])[0]
        pos += 4
        if tok == FDT_BEGIN_NODE:
            z = data.find(b'\0', pos, end)
            if z < 0:
                raise SystemExit(f'{path}: unterminated node name at 0x{pos:x}')
            name = data[pos:z].decode('utf-8', 'replace')
            node = {'name': name, 'props': {}, 'children': {}}
            if stack:
                stack[-1]['children'][name] = node
            else:
                root = node
            stack.append(node)
            pos = align4(z + 1)
        elif tok == FDT_PROP:
            if not stack or pos + 8 > end:
                raise SystemExit(f'{path}: malformed prop at 0x{pos:x}')
            length, nameoff = struct.unpack('>II', data[pos:pos + 8])
            pos += 8
            raw = data[pos:pos + length]
            pos = align4(pos + length)
            stack[-1]['props'][getstr(nameoff)] = raw
        elif tok == FDT_END_NODE:
            if not stack:
                raise SystemExit(f'{path}: extra END_NODE')
            stack.pop()
        elif tok == FDT_NOP:
            pass
        elif tok == FDT_END:
            break
        else:
            raise SystemExit(f'{path}: unknown token 0x{tok:x} at 0x{pos:x}')
    if root is None or stack:
        raise SystemExit(f'{path}: incomplete FDT tree')

    nodes = {}
    phandles = {}

    def walk(node, path):
        # keep root path as /
        nodes[path] = node
        ph = node['props'].get('phandle') or node['props'].get('linux,phandle')
        if ph is not None and len(ph) == 4:
            val = struct.unpack('>I', ph)[0]
            node['phandle'] = val
            phandles[val] = path
        for cname, child in node['children'].items():
            cpath = ('/' if path == '/' else path + '/') + cname
            walk(child, cpath)
    walk(root, '/')
    return nodes, phandles


def fmt_bytes(raw):
    if len(raw) == 0:
        return '<empty>'
    printable = sum(1 for b in raw if 32 <= b < 127)
    if printable >= 2 and printable + raw.count(0) == len(raw) and raw.endswith(b'\0'):
        parts = raw.rstrip(b'\0').split(b'\0')
        return 'strings=' + ' | '.join(repr(p.decode('ascii', 'replace')) for p in parts)
    if len(raw) % 4 == 0:
        vals = struct.unpack('>%dI' % (len(raw) // 4), raw)
        shown = ['0x%x' % v for v in vals[:24]]
        if len(vals) > 24:
            shown.append('...+%d cells' % (len(vals) - 24))
        dec = ' dec=[' + ' '.join(str(v) for v in vals[:16]) + (']' if len(vals) <= 16 else ' ...]')
        return 'cells=[' + ' '.join(shown) + ']' + dec
    return 'hex=' + raw.hex()


def phandle_equiv(pa, pb, pha, phb):
    if len(pa) != len(pb) or len(pa) == 0 or len(pa) % 4 != 0:
        return False, []
    va = struct.unpack('>%dI' % (len(pa) // 4), pa)
    vb = struct.unpack('>%dI' % (len(pb) // 4), pb)
    idxs = []
    for i, (x, y) in enumerate(zip(va, vb)):
        if x == y:
            continue
        if x in pha and y in phb and pha[x] == phb[y]:
            idxs.append(i)
            continue
        return False, []
    return True, idxs


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('a')
    ap.add_argument('b')
    ap.add_argument('--show-phandle-only', action='store_true')
    ap.add_argument('--max-items', type=int, default=80)
    args = ap.parse_args()
    nodes_a, ph_a = parse_fdt(args.a)
    nodes_b, ph_b = parse_fdt(args.b)
    paths_a = set(nodes_a)
    paths_b = set(nodes_b)
    skip_a = {p for p in paths_a if p.split('/')[1] in SKIP_TOP if p != '/'}
    skip_b = {p for p in paths_b if p.split('/')[1] in SKIP_TOP if p != '/'}
    paths_a -= skip_a
    paths_b -= skip_b
    only_a = sorted(paths_a - paths_b)
    only_b = sorted(paths_b - paths_a)
    common = sorted(paths_a & paths_b)
    print(f'A={args.a}: nodes={len(paths_a)} phandles={len(ph_a)}')
    print(f'B={args.b}: nodes={len(paths_b)} phandles={len(ph_b)}')
    print(f'common_nodes={len(common)} only_A={len(only_a)} only_B={len(only_b)} skipped_A={len(skip_a)} skipped_B={len(skip_b)}')
    for tag, items in (('ONLY_A', only_a), ('ONLY_B', only_b)):
        if items:
            print('\n== %s ==' % tag)
            for p in items[:args.max_items]:
                node = (nodes_a if tag == 'ONLY_A' else nodes_b)[p]
                st = node['props'].get('status', b'').rstrip(b'\0')
                print(f'  {p}  status={st.decode("ascii", "replace") if st else "<none>"}')
            if len(items) > args.max_items:
                print(f'  ... +{len(items) - args.max_items} more')
    real_diffs = []
    ph_diffs = []
    prop_count = 0
    for path in common:
        pa = nodes_a[path]['props']
        pb = nodes_b[path]['props']
        names = set(pa) | set(pb)
        for name in sorted(names):
            if name in ('phandle', 'linux,phandle'):
                continue
            prop_count += 1
            if name not in pa:
                real_diffs.append((path, name, '<missing>', fmt_bytes(pb[name]), 'only_B'))
                continue
            if name not in pb:
                real_diffs.append((path, name, fmt_bytes(pa[name]), '<missing>', 'only_A'))
                continue
            ra, rb = pa[name], pb[name]
            if ra == rb:
                continue
            eq, idxs = phandle_equiv(ra, rb, ph_a, ph_b)
            if eq:
                ph_diffs.append((path, name, len(idxs), idxs))
                continue
            real_diffs.append((path, name, fmt_bytes(ra), fmt_bytes(rb), 'value'))
    print(f'props_compared={prop_count} real_diffs={len(real_diffs)} phandle_only_diffs={len(ph_diffs)}')
    if real_diffs:
        print('\n== REAL DIFFS ==')
        for path, name, va, vb, kind in real_diffs[:args.max_items]:
            print(f'[{kind}] {path} : {name}')
            print(f'  A: {va}')
            print(f'  B: {vb}')
        if len(real_diffs) > args.max_items:
            print(f'  ... +{len(real_diffs) - args.max_items} more real diffs')
    if args.show_phandle_only and ph_diffs:
        print('\n== PHANDLE-ONLY DIFFS ==')
        for path, name, n, idxs in ph_diffs[:args.max_items]:
            print(f'{path} : {name}  cells={idxs}')
        if len(ph_diffs) > args.max_items:
            print(f'  ... +{len(ph_diffs) - args.max_items} more')
    return 0


if __name__ == '__main__':
    sys.exit(main())
