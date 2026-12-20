#!/usr/bin/env python3
"""Compare two aarch64 disassembly text listings (one instruction per line).

Masks branch/data hex addresses and <symbol> annotations while preserving
registers and stack/data offsets. Prints strict (offsets preserved) and
loose (all 0x immediates masked) positional equality plus mnemonic equality.
"""
import re
import sys


def load(path):
    rows = []
    for line in open(path, encoding='utf-8', errors='replace'):
        s = line.strip()
        if not s or s.startswith('Disassembly') or s.startswith('...'):
            continue
        rows.append(s)
    return rows


def norm(s, loose=False):
    s = re.sub(r'<[^>]*>', '', s)
    if loose:
        s = re.sub(r'\b0x[0-9a-fA-F]+\b', 'ADDR', s)
    else:
        s = re.sub(r'\b0x[0-9a-fA-F]{8,}\b', 'ADDR', s)
    s = re.sub(r'\b[0-9a-fA-F]{8,}\b', 'ADDR', s)
    return re.sub(r'\s+', ' ', s).strip()


def stats(a, b, loose=False):
    na = [norm(x, loose) for x in a]
    nb = [norm(x, loose) for x in b]
    eq = sum(1 for i in range(min(len(na), len(nb))) if na[i] == nb[i])
    return na, nb, eq


def main(a_path, b_path, label):
    a, b = load(a_path), load(b_path)
    na, nb, eq_strict = stats(a, b, False)
    _, _, eq_loose = stats(a, b, True)
    ma = [x.split()[0] if x.split() else '' for x in a]
    mb = [x.split()[0] if x.split() else '' for x in b]
    mnemonic_equal = sum(1 for i in range(min(len(ma), len(mb))) if ma[i] == mb[i])
    print('=== ' + label)
    print(f'instructions_a={len(a)} instructions_b={len(b)}')
    print(f'normalized_equal_offsets_preserved={eq_strict}')
    print(f'normalized_equal_all_0x_masked={eq_loose}')
    print(f'mnemonic_equal={mnemonic_equal}')
    shown = 0
    for i in range(max(len(a), len(b))):
        if i >= len(a) or i >= len(b) or na[i] != nb[i]:
            print(f'#{i+1} A={a[i] if i < len(a) else None} || B={b[i] if i < len(b) else None}')
            shown += 1
            if shown >= 20:
                break


if __name__ == '__main__':
    if len(sys.argv) != 4:
        raise SystemExit('usage: disasm_text_diff.py A.dis B.dis LABEL')
    main(sys.argv[1], sys.argv[2], sys.argv[3])
