#!/usr/bin/env python3
"""Compare a FocalTech pramboot .i C array with the stock FT8006P pramboot bytes."""
import argparse, hashlib, re, sys

def parse_i(path):
    txt = open(path, 'r', errors='replace').read()
    txt = re.sub(r'/\*.*?\*/', '', txt, flags=re.S)
    txt = re.sub(r'//.*', '', txt)
    toks = re.findall(r'0[xX][0-9a-fA-F]+|\b\d+\b', txt)
    return bytes(int(x, 0) & 0xff for x in toks)

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--table', required=True, help='pramboot .i source file')
    ap.add_argument('--stock-bin', required=True, help='stock pramboot bytes extracted from stock vmlinux')
    ap.add_argument('--label', default='table')
    args = ap.parse_args()
    table = parse_i(args.table)
    stock = open(args.stock_bin, 'rb').read()
    print('label=%s' % args.label)
    print('table_file=%s' % args.table)
    print('table_file_size=%d' % len(open(args.table, 'rb').read()))
    print('table_file_sha256=%s' % hashlib.sha256(open(args.table, 'rb').read()).hexdigest())
    print('table_parsed_len=%d' % len(table))
    print('table_parsed_sha256=%s' % hashlib.sha256(table).hexdigest())
    print('stock_bin=%s' % args.stock_bin)
    print('stock_len=%d' % len(stock))
    print('stock_sha256=%s' % hashlib.sha256(stock).hexdigest())
    print('equal=%s' % (table == stock))
    if len(table) == len(stock):
        diff = sum(1 for a, b in zip(table, stock) if a != b)
        print('differing_bytes=%d' % diff)
        print('first16=%s' % table[:16].hex())
        print('last16=%s' % table[-16:].hex())
    else:
        n = min(len(table), len(stock))
        print('length_delta=%+d' % (len(table) - len(stock)))
        print('differing_bytes_in_min=%d' % sum(1 for i in range(n) if table[i] != stock[i]))
    return 0 if table == stock else 1

if __name__ == '__main__':
    sys.exit(main())