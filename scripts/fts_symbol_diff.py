#!/usr/bin/env python3
"""Compare FTS text symbol sets between device kallsyms, candidate vmlinux.nm and stock nm."""
import argparse

def load_names(path, prefix='fts_', need_text=False):
    names = {}
    with open(path, encoding='utf-8', errors='ignore') as f:
        for line in f:
            p = line.split()
            if len(p) < 3:
                continue
            if need_text and p[1] not in ('t', 'T'):
                continue
            if p[2].startswith(prefix):
                names[p[2]] = p[0]
    return names

def show(label, s):
    print(f'{label}: {len(s)}')

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--device-kallsyms', required=True)
    ap.add_argument('--candidate-nm', required=True)
    ap.add_argument('--stock-nm')
    ap.add_argument('--prefix', default='fts_')
    a = ap.parse_args()
    dev = load_names(a.device_kallsyms, a.prefix)
    cand = load_names(a.candidate_nm, a.prefix, need_text=True)
    show('device ' + a.prefix + '*', dev)
    show('candidate text ' + a.prefix + '*', cand)
    missing = sorted(set(dev) - set(cand))
    extra = sorted(set(cand) - set(dev))
    print(f'missing_in_candidate: {len(missing)}')
    for n in missing:
        print('  MISSING ' + n)
    print(f'candidate_only: {len(extra)}')
    for n in extra:
        print('  EXTRA ' + n)
    if a.stock_nm:
        stock = load_names(a.stock_nm, a.prefix, need_text=True)
        show('stock text ' + a.prefix + '*', stock)
        print('device_minus_stock: ' + str(len(set(dev) - set(stock))))
        print('stock_minus_device: ' + str(len(set(stock) - set(dev))))

if __name__ == '__main__':
    main()