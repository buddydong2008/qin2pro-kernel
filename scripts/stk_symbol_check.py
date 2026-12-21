#!/usr/bin/env python3
"""E-039: static reconciliation of STK3x3x ALS/PS port against stock/device symbols."""
import hashlib
import re
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
WS = REPO.parent
STOCK_NM = WS / 'qin2pro-local/work/e010_cmp/stock_12117_vmlinux.nm'
DEV_KALLSYMS = WS / 'qin2pro-local/logs/device/kallsyms'
CAND_NM = REPO / 'logs/E-039/vmlinux.nm'
E038_NM = REPO / 'logs/E-038/vmlinux.nm'
RESOLVED = REPO / 'logs/E-039/resolved.config'
PATCH = REPO / 'kernel/patches/0014-input-misc-add-stk3x3x-als-ps-driver.patch'
DEV_DTS = REPO / 'research/evidence/2026-12-19/dev_runtime.dts'
MODULES = REPO / 'research/evidence/2026-12-19/device_modules.txt'
INPUT_DEV = REPO / 'research/evidence/2026-12-19/device_input_devices.txt'
CLONE_RE = re.compile(r'^(.*?)(?:\.(?:part|isra|constprop|cold)\.\d+)+$')

def sha(p):
    h = hashlib.sha256()
    with open(p, 'rb') as f:
        for b in iter(lambda: f.read(1 << 20), b''):
            h.update(b)
    return h.hexdigest()

def base(n):
    return CLONE_RE.sub(r'\1', n)

def nm_rows(path):
    out = []
    for line in path.read_text(encoding='utf-8', errors='replace').splitlines():
        parts = line.split()
        if len(parts) >= 3 and parts[1] in 'TtWw':
            out.append((parts[2], parts[1]))
    return out

def all_rows(path):
    out = []
    for line in path.read_text(encoding='utf-8', errors='replace').splitlines():
        parts = line.split()
        if len(parts) >= 3:
            out.append((parts[2], parts[1]))
    return out

def family(names, prefix):
    return set(n for n in names if n.startswith(prefix))

print('E-039 STK3x3x ALS/PS port static reconciliation')
for label, p in [('stock_nm', STOCK_NM), ('device_kallsyms', DEV_KALLSYMS),
                 ('E-038_nm', E038_NM), ('E-039_nm', CAND_NM),
                 ('resolved_config', RESOLVED), ('patch_0014', PATCH),
                 ('dev_runtime.dts', DEV_DTS), ('device_modules', MODULES),
                 ('device_input_devices', INPUT_DEV)]:
    print('input %-22s %s' % (label, p))
    print('  sha256=%s' % sha(p))

stock = nm_rows(STOCK_NM)
dev = nm_rows(DEV_KALLSYMS)
e038 = nm_rows(E038_NM)
cand = nm_rows(CAND_NM)
stock_names = set(n for n, t in stock)
dev_names = set(n for n, t in dev)
e038_names = set(n for n, t in e038)
cand_names = set(n for n, t in cand)

print('\n[1] STK family text symbol coverage (T/t/W/w)')
for label, names in [('stock12117', stock_names), ('device', dev_names),
                     ('E-038', e038_names), ('E-039', cand_names)]:
    s_stk = family(names, 'stk_')
    s_3x = family(names, 'stk3x3x_')
    print('%s: stk_=%d stk3x3x_=%d total=%d' %
          (label, len(s_stk), len(s_3x), len(s_stk | s_3x)))
print('stock==device exact:', stock_names & (family(stock_names, 'stk_') | family(stock_names, 'stk3x3x_')) ==
      dev_names & (family(dev_names, 'stk_') | family(dev_names, 'stk3x3x_')))

for prefix, label in [('stk_', 'STK'), ('stk3x3x_', 'STK3X3X')]:
    sn = family(stock_names, prefix)
    dn = family(dev_names, prefix)
    cn = family(cand_names, prefix)
    cbase = set(base(n) for n in cn)
    sbase = set(base(n) for n in sn)
    raw_missing = sorted(sn - cn)
    base_missing = sorted(sbase - cbase)
    print('%s: stock=%d device=%d candidate_raw=%d' % (label, len(sn), len(dn), len(cn)))
    print('  raw_missing=%d: %s' % (len(raw_missing), raw_missing))
    print('  base_missing=%d: %s' % (len(base_missing), base_missing))
    print('  base_covered=%d/%d' % (len(sbase & cbase), len(sbase)))
    print('  candidate_extra_base=%d: %s' % (len(cbase - sbase), sorted(cbase - sbase)))
    if raw_missing:
        for m in raw_missing:
            alts = sorted(n for n in cn if base(n) == base(m))
            print('    raw %s -> candidate variants: %s' % (m, alts))

print('\n[2] E-038 vs E-039 symbol delta')
e038_all = set(all_rows(E038_NM))
cand_all = set(all_rows(CAND_NM))
added = sorted(cand_all - e038_all)
removed = sorted(e038_all - cand_all)
from collections import Counter
e038_counter = Counter(all_rows(E038_NM))
cand_counter = Counter(all_rows(CAND_NM))
added_multi = sorted((cand_counter - e038_counter).elements())
removed_multi = sorted((e038_counter - cand_counter).elements())
print('added raw lines=%d types=%s' % (len(added_multi), sorted(Counter(t for n, t in added_multi).items(), key=lambda x: -x[1])))
print('added unique name,type=%d; removed raw lines=%d' % (len(added), len(removed_multi)))
print('added text=%d' % sum(1 for n, t in added if t in 'TtWw'))
print('raw delta duplicates beyond first count: %d (module metadata symbols)' % (len(added_multi) - len(added)))
print('candidate STK family text count=%d (stk_=%d stk3x3x_=%d)' %
      (len(family(cand_names, 'stk_') | family(cand_names, 'stk3x3x_')),
       len(family(cand_names, 'stk_')), len(family(cand_names, 'stk3x3x_'))))
for n, t in sorted(added):
    if any(k in n for k in ('stk3x3x_open', 'stk3x3x_release', 'stk3x3x_unlocked_ioctl',
                            'stk_als_delay_show', 'stk_als_delay_store',
                            'stk3x3x_miscdev', 'stk3x3x_fops', 'stk3x3x_probe',
                            'stk3x3x_remove', 'stk3x3x_suspend', 'stk3x3x_resume',
                            'stk3x3x_init', 'stk3x3x_exit', 'stk_ps_driver',
                            'stk_match_table', 'stk_prox_attrs', 'stk_als_attrs')):
        print('  added %s %s' % (t, n))

print('\n[3] Patch 0014 markers')
pt = PATCH.read_text(encoding='utf-8', errors='replace')
plines = pt.splitlines()
print('patch lines=%d bytes=%d CR=%d' % (len(plines), len(PATCH.read_bytes()), pt.count(chr(13))))
for pat in ['CONFIG_INPUT_STK3X3X=y', 'config INPUT_STK3X3X', 'obj-$(CONFIG_INPUT_STK3X3X)',
            'stk3x3x-y := stk3x3x_main.o sensor_common.o', 'stk,stk3x3x',
            'miscdevice stk3x3x_miscdev', '.name = "als_ps"', 'MISC_DYNAMIC_MINOR',
            'misc_register(&stk3x3x_miscdev)', 'stk_als_delay_show', 'stk_als_delay_store',
            'stk3x3x_unlocked_ioctl', 'MIN_ALS_POLL_DELAY_NS', 'stk_alscode2lux',
            '(unsigned long long)lux', 'ktime_add(stk_data->ps_tune0_delay',
            'ret = stk3x3x_i2c_smbus_read_byte_data(stk_data->client, STK_ALSCTRL_REG)',
            'SENSOR_LOG_ERROR("write i2c error\\n")', 'sensor_create_sysfs_interfaces']:
    hits = [i for i, l in enumerate(plines, 1) if pat in l]
    print('%-82s lines=%s' % (pat[:78], hits[:6]))

print('\n[4] Resolved config and runtime binding')
rt = RESOLVED.read_text(encoding='utf-8', errors='replace').splitlines()
for key in ('CONFIG_INPUT_STK3X3X', 'CONFIG_STK3310', 'CONFIG_INPUT_MIR3DA_I2C'):
    print('%s lines: %s' % (key, [i for i, l in enumerate(rt, 1) if key in l]))
dt = DEV_DTS.read_text(encoding='utf-8', errors='replace')
print('runtime DT stk,stk3x3x=%d stk3337=%d stk3x3x=%d als_ps=%d' %
      (dt.count('stk,stk3x3x'), dt.count('stk3337'), dt.count('stk3x3x'), dt.count('als_ps')))
print('runtime DT tcs3430 occurrences=%d disabled_count=%d' % (dt.count('tcs3430'), dt.count('status = "disabled"')))
for label, p, keys in [('device_modules', MODULES, ('tcs3430', 'stk', 'als_ps')),
                       ('device_input_devices', INPUT_DEV, ('stk', 'als_ps', 'fts_ts'))]:
    lines = p.read_text(encoding='utf-8', errors='replace').splitlines()
    for k in keys:
        hits = [(i, l) for i, l in enumerate(lines, 1) if k.lower() in l.lower()]
        print('%s key=%s hits=%d %s' % (label, k, len(hits), hits[:3]))
print('binding conclusion: runtime DT has no STK node; STK driver builds but probe/binding runtime NOT_TESTED')
