#!/usr/bin/env python3
"""Static check of E-040 STK stk_als_delay_store/store parity from objdump text."""
import re, sys
from pathlib import Path

LINE = re.compile(r'^[0-9a-f]+:\s+[0-9a-f]+\s+(.*)$')
def parse(path):
    ins = []
    for raw in Path(path).read_text(encoding='utf-8', errors='replace').splitlines():
        m = LINE.match(raw)
        if m:
            ins.append(m.group(1).strip())
    return ins

def immediates(ins):
    out = set()
    low = None
    for x in ins:
        m = re.search(r'\bmov\s+x0,\s+#0x([0-9a-f]+)', x)
        if m:
            low = int(m.group(1), 16)
        m = re.search(r'\bmovk\s+x0,\s+#0x([0-9a-f]+),\s+lsl #16', x)
        if m and low is not None:
            out.add((int(m.group(1), 16) << 16) | low)
            low = None
    return sorted(out)

def fir_stores(ins):
    offs = []
    for x in ins:
        m = re.search(r'\bstr\s+wzr,\s+\[x19,#(\d+)\]', x)
        if m:
            offs.append(int(m.group(1)))
    return sorted(offs)

def calls(ins):
    out = []
    for x in ins:
        m = re.search(r'\b(?:bl|b)\s+[0-9a-f]+\s+<([^>]+)>', x)
        if m:
            out.append(m.group(1))
    return out

def check(tag, path):
    ins = parse(path)
    imms = immediates(ins)
    fir = fir_stores(ins)
    c = calls(ins)
    print(f'[{tag}] path={Path(path).name} ins={len(ins)}')
    print(f'[{tag}] threshold_immediates={[hex(v) for v in imms if v in (0x68e777f, 0x68e7780, 0x39386ff, 0x3938700)]}')
    print(f'[{tag}] fir_zero_offsets={fir}')
    print(f'[{tag}] calls={c}')
    return imms, fir, c

def main():
    stock = sys.argv[1]; cand = sys.argv[2]
    si, sf, sc = check('stock', stock)
    ci, cf, cc = check('e040', cand)
    ok = True
    for val in (0x68e777f, 0x68e7780):
        if val not in si or val not in ci:
            print(f'FAIL threshold {hex(val)} stock={val in si} cand={val in ci}'); ok = False
    for old in (0x39386ff, 0x3938700):
        if old in ci:
            print(f'FAIL old_60ms_threshold_present {hex(old)}'); ok = False
    if len(sf) != 3 or len(cf) != 3:
        print(f'FAIL fir_store_count stock={len(sf)} cand={len(cf)}'); ok = False
    if not (cf == [792, 796, 800]):
        print(f'FAIL unexpected_candidate_fir_offsets {cf}'); ok = False
    print(f'fir_mapping stock(+632,+636,+640)=sum/number/idx cand(+792,+796,+800) delta=+160')
    print(f'residual_calls stock_printk={sc.count("printk")} cand_dev_err={cc.count("dev_err")} cand_printk={cc.count("printk")} (clamp-path logging differs)')
    print('STATIC_CHECK_' + ('PASS' if ok else 'FAIL'))
    return 0 if ok else 1
if __name__ == '__main__':
    sys.exit(main())
