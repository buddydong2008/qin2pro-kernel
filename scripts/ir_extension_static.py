#!/usr/bin/env python3
"""E-036: reconcile reconstructed Silead SPI IR extension against stock/device symbols."""
import hashlib
import re
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
WS = REPO.parent
STOCK_NM = WS / 'qin2pro-local/work/e010_cmp/stock_12117_vmlinux.nm'
DEV_KALLSYMS = WS / 'qin2pro-local/logs/device/kallsyms'
E034_NM = REPO / 'logs/E-034/vmlinux.nm'
CAND_NM = REPO / 'logs/E-036/vmlinux.nm'
PATCH = REPO / 'kernel/patches/0012-spi-spidev-add-silead-ir-extension.patch'
SPIDEV_C = WS / 'qin2pro-kernel-tree/drivers/spi/spidev.c'
IR_NAMES = ['get_ir_dts_info', 'ir_resume', 'ir_show', 'ir_store', 'ir_suspend',
            'ir_thread_func', 'test_ir', 'test_show', 'test_store']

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
        if len(parts) >= 3:
            out.append((parts[0], parts[1], parts[2]))
    return out

def base_name(n):
    return re.sub(r'\.part\.\d+$', '', n)

print('E-036 Silead SPI IR extension static reconciliation')
for label, p in [('stock_nm', STOCK_NM), ('device_kallsyms', DEV_KALLSYMS),
                 ('E-034_nm', E034_NM), ('E-036_nm', CAND_NM),
                 ('patch_0012', PATCH), ('baseline_spidev.c', SPIDEV_C)]:
    print('input %-18s %s sha256=%s' % (label, p, sha(p)))

stock = nm_rows(STOCK_NM)
dev = nm_rows(DEV_KALLSYMS)
e034 = nm_rows(E034_NM)
cand = nm_rows(CAND_NM)

print('\n[1] IR extension symbols (exact name, text types T/t)')
for label, rows in [('stock12117', stock), ('device', dev), ('E-034', e034), ('E-036', cand)]:
    hits = [(a, t, n) for a, t, n in rows if n in IR_NAMES and t in 'Tt']
    print('%s: %d lines' % (label, len(hits)))
    for a, t, n in sorted(hits, key=lambda x: (x[2], x[0])):
        print('  %s %s %s' % (a, t, n))
    miss = sorted(set(IR_NAMES) - set(n for _, _, n in hits))
    print('  missing names: %s' % (miss or 'NONE'))

print('\n[2] spidev symbol sets (T/t/W/w)')
def spidev_syms(rows):
    return [(a, t, n) for a, t, n in rows if n.startswith('spidev') and t in 'TtWw']
def norm(rows):
    return set(base_name(n) for _, _, n in rows)
sets = {}
for label, rows in [('stock12117', stock), ('device', dev), ('E-034', e034), ('E-036', cand)]:
    arr = spidev_syms(rows)
    sets[label] = norm(arr)
    print('%s lines=%d unique_names=%d normalized_unique=%d' % (label, len(arr), len(set(n for _, _, n in arr)), len(sets[label])))
    for a, t, n in sorted(arr, key=lambda x: (x[2], x[0])):
        print('  %s %s %s' % (a, t, n))
print('E-036 normalized missing vs stock: %s' % sorted(sets['stock12117'] - sets['E-036']))
print('E-036 normalized extra vs stock: %s' % sorted(sets['E-036'] - sets['stock12117']))
print('E-036 normalized set equals stock: %s' % (sets['E-036'] == sets['stock12117']))
print('E-036 exact unique names not in stock: %s' % sorted(set(n for _, _, n in spidev_syms(cand)) - set(n for _, _, n in spidev_syms(stock))))
print('E-036 removed vs E-034: %s' % sorted(i for i in sets['E-034'] - sets['E-036']))

print('\n[3] Patch 0012 content markers')
pt = PATCH.read_text(encoding='utf-8', errors='replace')
print('patch lines=%d bytes=%d CR=%d' % (len(pt.splitlines()), len(pt.encode()), pt.count(chr(13))))
for pat in ['Silead,silead_fp', 'sileadfp', 'silead_fp_dev', 'ir_wakelock', 'ir_red_test',
            'en_gpio', 'ir_power', 'get_ir_dts_info', 'DEVICE_ATTR(test', 'DEVICE_ATTR(ir',
            'spidev_pm_ops', 'spidev_exit', 'kmalloc err!', 'max_speed_hz = 30400', 'msleep(500)']:
    hit = [i for i, l in enumerate(pt.splitlines(), 1) if pat in l]
    print('  %-24s lines=%s' % (pat, hit[:6] if hit else 'NONE'))
print('baseline spidev.c has Silead extension: %s' % ('Silead,silead_fp' in SPIDEV_C.read_text(errors='replace')))

print('\n[4] Candidate vmlinux IR strings')
STR = REPO / 'logs/E-036/ir-strings.txt'
st = STR.read_text(encoding='utf-8', errors='replace') if STR.exists() else ''
for want in ['Unable to get ir en gpio', 'failed to create thread,err %ld', 'kmalloc err!',
             'ir_en_gpio', 'ir_led_test_count', 'ir_led_test_count=%lld', 'ir_power',
             'ir_red_test', 'ir_wakelock', 'silead_fp_dev', 'sileadfp']:
    print('  %-34s %s' % (want, 'PRESENT' if want in st else 'MISSING'))
print('\n[5] Symbol delta vs E-034 from logs')
for fn in ['symbols_added_vs_e034.txt', 'symbols_removed_vs_e034.txt']:
    p = REPO / 'logs/E-036' / fn
    t = p.read_text(encoding='utf-8', errors='replace')
    print('%s (%d lines):' % (fn, len(t.splitlines())))
    print(t.rstrip())
