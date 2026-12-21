#!/usr/bin/env python3
"""E-041: compare reconstructed MIR3DA step/enable functions against stock disassembly."""
import re
import sys
from pathlib import Path

NAMES = [
    'mir3da_irq_init', 'mir3da_get_step_enable', 'mir3da_set_step_enable',
    'mir3da_get_sm_enable', 'mir3da_set_sm_enable', 'mir3da_get_tilt_enable',
    'mir3da_set_tilt_enable', 'mir3da_get_step_data', 'mir3da_clear_step_data',
    'mir3da_step_show', 'mir3da_step_clean_show', 'mir3da_step_clean_store',
]

def parse(path):
    funcs = {}
    cur = None
    for line in Path(path).read_text(encoding='utf-8', errors='replace').splitlines():
        m = re.match(r'^([0-9a-f]+) <([^>]+)>:$', line.strip())
        if m:
            name = m.group(2)
            cur = name if name in NAMES else None
            if cur:
                funcs[cur] = {'addr': m.group(1), 'ins': []}
            continue
        if cur is None:
            continue
        m = re.match(r'^\s*[0-9a-f]+:\s+[0-9a-f]{8}\s+([a-z0-9_.]+)\s*(.*)$', line)
        if m:
            funcs[cur]['ins'].append((m.group(1), m.group(2).strip()))
    return funcs

def calls(ins):
    out = []
    for mn, ops in ins:
        if mn == 'bl':
            m = re.search(r'<([^>]+)>', ops)
            if m:
                out.append(m.group(1))
    return out

def main(cand_path, stock_path):
    cand, stock = parse(cand_path), parse(stock_path)
    print('E-041 MIR3DA step/enable static disassembly comparison')
    print('candidate:', cand_path)
    print('stock    :', stock_path)
    print()
    for name in NAMES:
        a, b = cand.get(name), stock.get(name)
        if not a or not b:
            print(f'{name}: MISSING cand={bool(a)} stock={bool(b)}')
            continue
        ia, ib = a['ins'], b['ins']
        ma = [x[0] for x in ia]
        mb = [x[0] for x in ib]
        meq = sum(1 for x, y in zip(ma, mb) if x == y)
        ca, cb = calls(ia), calls(ib)
        print(f'{name}: cand={len(ia)} ins @{a["addr"]} stock={len(ib)} ins @{b["addr"]} mnemonic_eq={meq}')
        print('  cand_bl :', ' '.join(ca) if ca else '(none)')
        print('  stock_bl:', ' '.join(cb) if cb else '(none)')
    return 0

if __name__ == '__main__':
    if len(sys.argv) != 3:
        raise SystemExit('usage: mir3da_step_compare.py CAND.dis STOCK.dis')
    raise SystemExit(main(sys.argv[1], sys.argv[2]))