#!/usr/bin/env python3
"""E-126 soak log analyzer. Usage: python e126_soak_analyze.py <soak.log>"""
import re, sys


def analyze(path):
    txt = open(path, encoding='utf-8', errors='replace').read()
    lines = txt.splitlines()
    cycles = [l for l in lines if 'CYCLE' in l and ' END ' in l]
    bad = [l for l in cycles if re.search(r'rc_devices=[1-9]|rc_platform=[1-9]', l)]
    tz = [int(m) for m in re.findall(r'tz0=(\d+)', txt)]
    m = re.search(r'SOAK_DONE .* cycles=(\d+)', txt)
    print('lines=%d cycles_end=%d rc_nonzero=%d' % (len(lines), len(cycles), len(bad)))
    if tz:
        print('tz0_min=%d tz0_max=%d' % (min(tz), max(tz)))
    print('soak_done=%s' % ('yes cycles=%s' % m.group(1) if m else 'no'))
    return 0 if not bad else 1


if __name__ == '__main__':
    sys.exit(analyze(sys.argv[1]))