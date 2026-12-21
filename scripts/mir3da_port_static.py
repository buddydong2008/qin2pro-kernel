#!/usr/bin/env python3
"""E-038: static reconciliation of SPRD MIR3DA port against stock/device symbols."""
import hashlib
import re
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
WS = REPO.parent
STOCK_NM = WS / 'qin2pro-local/work/e010_cmp/stock_12117_vmlinux.nm'
DEV_KALLSYMS = WS / 'qin2pro-local/logs/device/kallsyms'
CAND_NM = REPO / 'logs/E-038/vmlinux.nm'
RESOLVED = REPO / 'logs/E-038/resolved.config'
PATCH = REPO / 'kernel/patches/0013-input-misc-add-sprd-mir3da-accelerometer.patch'
DEV_DTS = REPO / 'research/evidence/2026-12-19/dev_runtime.dts'
ORIG_CORE = WS / 'qin2pro-local/work/e037/cand/sprd_mir3da_core.c'
ORIG_CUST = WS / 'qin2pro-local/work/e037/cand/sprd_mir3da_cust.c'
HELPERS = ['cycle_read_xyz', 'get_address', 'i2c_smbus_read', 'i2c_smbus_read_block',
           'i2c_smbus_write', 'msdelay', 'register_step_count_input', 'squareRoot']

def sha(p):
    h = hashlib.sha256()
    with open(p, 'rb') as f:
        for b in iter(lambda: f.read(1 << 20), b''):
            h.update(b)
    return h.hexdigest()

def nm_rows(path):
    out = []
    for line in path.read_text(encoding='utf-8', errors='replace').splitlines():
        parts = line.split()
        if len(parts) >= 3 and parts[1] in 'TtWw':
            out.append((parts[2], parts[1]))
    return out

print('E-038 SPRD MIR3DA port static reconciliation')
for label, p in [('stock_nm', STOCK_NM), ('device_kallsyms', DEV_KALLSYMS),
                 ('E-038_nm', CAND_NM), ('resolved_config', RESOLVED),
                 ('patch_0013', PATCH), ('orig_sprd_core.c', ORIG_CORE),
                 ('orig_sprd_cust.c', ORIG_CUST), ('dev_runtime.dts', DEV_DTS)]:
    print('input %-20s %s sha256=%s' % (label, p, sha(p)))

stock = nm_rows(STOCK_NM)
dev = nm_rows(DEV_KALLSYMS)
cand = nm_rows(CAND_NM)

print('\n[1] mir3da_* text symbol set (T/t/W/w)')
for label, rows in [('stock12117', stock), ('device', dev), ('E-038', cand)]:
    names = sorted(set(n for n, t in rows if n.startswith('mir3da_')))
    print('%s count=%d' % (label, len(names)))
stock_m = set(n for n, t in stock if n.startswith('mir3da_'))
dev_m = set(n for n, t in dev if n.startswith('mir3da_'))
cand_m = set(n for n, t in cand if n.startswith('mir3da_'))
print('stock==device:', stock_m == dev_m)
print('covered_in_candidate=%d/56' % len(stock_m & cand_m))
print('missing_in_candidate=%d: %s' % (len(stock_m - cand_m), sorted(stock_m - cand_m)))
print('candidate_extra=%d: %s' % (len(cand_m - stock_m), sorted(cand_m - stock_m)))

print('\n[2] MIR3DA helper symbols')
for h in HELPERS:
    sp = [(t) for n, t in stock if n == h]
    cp = [(t) for n, t in cand if n == h]
    print('%-26s stock=%s cand=%s' % (h, sp or '-', cp or '-'))
print('helper covered=%d/8' % sum(1 for h in HELPERS if any(n == h for n, t in cand)))

print('\n[3] NSA symbols from same SPRD core')
for label, rows in [('stock12117', stock), ('device', dev), ('E-038', cand)]:
    names = sorted(set(n for n, t in rows if n.startswith('NSA_')))
    print('%s count=%d %s' % (label, len(names), names))

print('\n[4] Patch 0013 markers')
pt = PATCH.read_text(encoding='utf-8', errors='replace')
plines = pt.splitlines()
print('patch lines=%d bytes=%d CR=%d' % (len(plines), len(PATCH.read_bytes()), pt.count(chr(13))))
for pat in ['CONFIG_INPUT_MIR3DA_I2C=y', 'config INPUT_MIR3DA_I2C', 'obj-$(CONFIG_INPUT_MIR3DA_I2C)',
            'mir3da_cust.o mir3da_core.o', 'mir,mir3da', 'normal_i2c[] = { 0x27, 0x26',
            '#ifdef CONFIG_ZYT_GSENSOR_COMPATIBLE', 'pr_info("[GSensor] : MIR3DA',
            'CONFIG_ZYT_SUPPORT', '#define CONFIG_ZYT_GSENSOR_COMPATIBLE']:
    hits = [i for i, l in enumerate(plines, 1) if pat in l]
    print('%-42s lines=%s' % (pat, hits[:8]))
print('patch removed files/headers present: board.h=%s earlysuspend=%s' %
      ('soc/sprd/board.h' in pt, 'linux/earlysuspend.h' in pt))

print('\n[5] Resolved config and DT')
rt = RESOLVED.read_text(encoding='utf-8', errors='replace').splitlines()
print('CONFIG_INPUT_MIR3DA_I2C lines:', [i for i, l in enumerate(rt, 1) if 'CONFIG_INPUT_MIR3DA_I2C' in l])
dt = DEV_DTS.read_text(encoding='utf-8', errors='replace')
print('runtime DT mir3da occurrences=%d mir,mir3da=%d' % (dt.count('mir3da'), dt.count('mir,mir3da')))
print('runtime DT i2c nodes with key names @26/@27 occurrences=%d' % len(re.findall(r'@(?:26|27)\b', dt)))
print('registration: DEVICE_CREATE_BYPLATFORM + of_match mir,mir3da + detect/address_list 0x27,0x26')
print('binding in runtime DT: no MIR3DA node; runtime probe path NOT_TESTED')
