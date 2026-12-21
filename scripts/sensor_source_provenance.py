#!/usr/bin/env python3
"""E-037 static provenance check for missing MIR3DA/STK sensor symbols."""
import argparse
import hashlib
import re
from pathlib import Path

CANDIDATES = {
    'sprd_mir3da_core.c': ('kanadenadi/android_kernel_sprd_sc9832e', '0575b83dbee83f9bed0d0ab7b71c3876e47ab6d5', 'drivers/input/misc/mir3da/mir3da_core.c'),
    'sprd_mir3da_cust.c': ('kanadenadi/android_kernel_sprd_sc9832e', '0575b83dbee83f9bed0d0ab7b71c3876e47ab6d5', 'drivers/input/misc/mir3da/mir3da_cust.c'),
    'w250_mir3da_core.c': ('linhui200699/w250', '1b7992815c9fddc215e5d455bd95a665d7af21d5', 'kernel-4.4/drivers/misc/mediatek/sensors-1.0/accelerometer/mir3da/mir3da_core.c'),
    'w250_mir3da_cust.c': ('linhui200699/w250', '1b7992815c9fddc215e5d455bd95a665d7af21d5', 'kernel-4.4/drivers/misc/mediatek/sensors-1.0/accelerometer/mir3da/mir3da_cust.c'),
    'friendly_mir3da_core.c': ('friendlyarm/h3_lichee', 'ff3ae597eb9350d19a20f04f6b5a548e644a59e4', 'linux-3.4/drivers/hwmon/da380/mir3da_core.c'),
    'friendly_mir3da_cust.c': ('friendlyarm/h3_lichee', 'ff3ae597eb9350d19a20f04f6b5a548e644a59e4', 'linux-3.4/drivers/hwmon/da380/mir3da_cust.c'),
    'xapp_mir3da_core.c': ('xapp-le/kernel', '59dbf6a4998e967eb9c6bdcc9b506c0d96acb26b', 'drivers/input/misc/gsensor/mir3da/mir3da_core.c'),
    'xapp_mir3da_cust.c': ('xapp-le/kernel', '59dbf6a4998e967eb9c6bdcc9b506c0d96acb26b', 'drivers/input/misc/gsensor/mir3da/mir3da_cust.c'),
    'lenovo_mir3da_core.c': ('Lehkeda/kernel_lenovo_sp7731gea', '719192a3b5bf9ec5b83f5370ed268a4a3f2ca0bd', 'drivers/ontim/gsensor/mir3da_core.c'),
    'lenovo_mir3da_cust.c': ('Lehkeda/kernel_lenovo_sp7731gea', '719192a3b5bf9ec5b83f5370ed268a4a3f2ca0bd', 'drivers/ontim/gsensor/mir3da_cust.c'),
    'rk_da223_core.c': ('rockchip-linux/kernel', '77168c8d5ab82399f65a80e9f807b50ba37cf483', 'drivers/input/sensors/accel/da223_core.c'),
    'rk_da223_cust.c': ('rockchip-linux/kernel', '77168c8d5ab82399f65a80e9f807b50ba37cf483', 'drivers/input/sensors/accel/da223_cust.c'),
    'nubia_stk3x3x.c': ('ztemt/NX659J_Q_kernel', '6384c171bcca6dc0f01324a50ef8b77748f71cad', 'drivers/nubia/sensors/stk3337/stk3x3x.c'),
    'samsung_stk3x3x.c': ('topser9/kernel_samsung_universal7885', 'ae3bd5aef8fd81bff8c8807fa9a16ef47970b9c3', 'drivers/sensors/stk3x3x.c'),
    'volla_stk3x3x.c': ('HelloVolla/android_kernel_volla_mt6763', 'e14904901fe526651e09c85acee63401bc445024', 'drivers/misc/mediatek/sensors-1.0/alsps/stk3x3x/stk3x3x.c'),
}

UNIONS = {
    'SPRD_MIR3DA': ['sprd_mir3da_core.c', 'sprd_mir3da_cust.c'],
    'W250_MIR3DA': ['w250_mir3da_core.c', 'w250_mir3da_cust.c'],
    'MIR3DA_ALL': ['sprd_mir3da_core.c', 'sprd_mir3da_cust.c', 'w250_mir3da_core.c', 'w250_mir3da_cust.c', 'friendly_mir3da_core.c', 'friendly_mir3da_cust.c', 'xapp_mir3da_core.c', 'xapp_mir3da_cust.c', 'lenovo_mir3da_core.c', 'lenovo_mir3da_cust.c', 'rk_da223_core.c', 'rk_da223_cust.c'],
    'NUBIA_STK': ['nubia_stk3x3x.c'],
    'STK_ALL': ['nubia_stk3x3x.c', 'samsung_stk3x3x.c', 'volla_stk3x3x.c'],
}

MIR_HELPERS = {'cycle_read_xyz', 'get_address', 'msdelay', 'register_step_count_input', 'squareRoot', 'i2c_smbus_read', 'i2c_smbus_read_block', 'i2c_smbus_write'}

def sha256_bytes(b):
    return hashlib.sha256(b).hexdigest()

def sha256_file(p):
    return sha256_bytes(Path(p).read_bytes())

def parse_missing(path):
    out = []
    for line in Path(path).read_text(encoding='utf-8', errors='replace').splitlines():
        s = line.strip()
        if s.startswith('ABSENT: '):
            out.extend(x.strip(',') for x in s[8:].split())
        elif ' ABSENT: ' in s:
            out.extend(x.strip(',') for x in s.split('ABSENT:', 1)[1].split())
    return sorted(set(x for x in out if x))

def base_name(n):
    return n.split('.')[0]

def group_of(n):
    if n.startswith('mir3da_'):
        return 'MIR3DA'
    if n.startswith('NSA_'):
        return 'NSA'
    if n.startswith('stk3x3x_'):
        return 'STK3X3X'
    if n.startswith('stk_'):
        return 'STK'
    if n in MIR_HELPERS:
        return 'MIR3DA_HELPER'
    if n == 'i2c_write_reg':
        return 'AW87339_HELPER'
    if n.startswith('f2fs_') or n in ('__f2fs_submit_read_bio', 'get_data_block_dio_write'):
        return 'F2FS'
    if n.startswith('__vma_') or n.startswith('headset_') or n.startswith('sprdchg_'):
        return 'OTHER_SOURCE_PRESENT_OR_UNKNOWN'
    return 'UNCLASSIFIED'

def main():
    ap = argparse.ArgumentParser()
    root = Path(__file__).resolve().parent.parent
    ap.add_argument('--cand-dir', default=str(root.parent / 'qin2pro-local' / 'work' / 'e037' / 'cand'))
    ap.add_argument('--stock-nm', default=str(root.parent / 'qin2pro-local' / 'work' / 'e010_cmp' / 'stock_12117_vmlinux.nm'))
    ap.add_argument('--candidate-nm', default=str(root / 'logs' / 'E-036' / 'vmlinux.nm'))
    ap.add_argument('--missing-report', default=str(root / 'research' / 'evidence' / '2026-12-21' / 'e036_missing_reconcile.txt'))
    ap.add_argument('--stock-elf', default=str(root.parent / 'qin2pro-local' / 'work' / 'e027' / 'stock_12117_vmlinux.elf'))
    ap.add_argument('--baseline-tree', default=str(root.parent / 'qin2pro-kernel-tree'))
    ap.add_argument('--resolved-config', default=str(root / 'logs' / 'E-036' / 'resolved.config'))
    args = ap.parse_args()
    cand_dir = Path(args.cand_dir)
    missing = parse_missing(args.missing_report)
    groups = {}
    for n in missing:
        groups.setdefault(group_of(base_name(n)), []).append(base_name(n))
    print('E-037 sensor source provenance (static)')
    print('inputs:')
    for label, p in [('stock_nm', args.stock_nm), ('candidate_nm', args.candidate_nm), ('missing_report', args.missing_report), ('stock_elf', args.stock_elf)]:
        print(f'  {label}: {p} size={Path(p).stat().st_size} sha256={sha256_file(p)}')
    print(f'missing names total: {len(missing)}')
    for g in sorted(groups):
        print(f'  group {g}: {len(groups[g])}')
    names = {k: set(v) for k, v in groups.items()}
    texts = {}
    print('candidate source files:')
    stock_elf = Path(args.stock_elf).read_bytes() if Path(args.stock_elf).exists() else b''
    for fn, (repo, commit, path) in CANDIDATES.items():
        p = cand_dir / fn
        if not p.exists():
            print(f'  {fn}: MISSING_LOCAL')
            continue
        b = p.read_bytes()
        t = b.decode('utf-8', 'replace')
        texts[fn] = t
        license_ok = 'GNU General Public License' in t[:3000]
        found = set(n for g in ('MIR3DA', 'NSA', 'STK3X3X', 'STK', 'MIR3DA_HELPER') for n in names.get(g, []) if re.search(r'\b' + re.escape(n) + r'\s*\(', t))
        lits = set(m.group(1) for m in re.finditer(r'"((?:[^"\\]|\\.)*)"', t))
        lit_hits = sorted(x for x in lits if len(x) >= 12 and '\\' not in x and x.encode('utf-8', 'ignore') in stock_elf)
        print(f'  {fn}: repo={repo} commit={commit} path={path} size={len(b)} sha256={sha256_bytes(b)} gpl_header={license_ok}')
        print(f'    symbol_defs={len(found)} / {sum(len(names.get(g, [])) for g in ("MIR3DA","NSA","STK3X3X","STK","MIR3DA_HELPER"))} literal_substrings_in_stock_elf={len(lit_hits)}')
        for x in lit_hits[:5]:
            print(f'      lit: {x}')
    print('union coverage:')
    for label, files in UNIONS.items():
        t = '\n'.join(texts.get(f, '') for f in files)
        found = set(n for g in ('MIR3DA', 'NSA', 'STK3X3X', 'STK', 'MIR3DA_HELPER') for n in names.get(g, []) if re.search(r'\b' + re.escape(n) + r'\s*\(', t))
        print(f'  {label}: found={len(found)} missing_names={len(set(n for g in ("MIR3DA","NSA","STK3X3X","STK","MIR3DA_HELPER") for n in names.get(g, [])) - found)}')
        for g in ('MIR3DA', 'NSA', 'STK3X3X', 'STK', 'MIR3DA_HELPER'):
            gs = set(names.get(g, []))
            if gs:
                print(f'    {g}: {len(gs & found)}/{len(gs)} not_found={sorted(gs - found)}')
    if stock_elf:
        print('stock ELF path/string evidence:')
        for needle in (b'/build/proj/qin2/kernel4.4/drivers/input/misc/mir3da/mir3da_cust.c', b'[MIR3DA] Found Gsensor MIR3DA !', b'stk,transmittance', b'stk,irq-gpio', b'stk,stk3x3x', b'stk3x3x_proc_plat_data'):
            print(f'  {needle.decode("latin1")}: present={stock_elf.find(needle) >= 0}')
    print('baseline tree presence:')
    for rel in ('drivers/input/misc/mir3da', 'drivers/input/misc/stk3x3x.c', 'drivers/input/misc/stk3x1x.c'):
        print(f'  {rel}: exists={(Path(args.baseline_tree) / rel).exists()}')
    cfg_p = Path(args.resolved_config)
    if cfg_p.exists():
        cfg = cfg_p.read_text(encoding='utf-8', errors='replace')
        for k in ('CONFIG_ZTE_SENSOR_COMMON', 'CONFIG_STK3310', 'CONFIG_SPRD_SENSOR_HUB', 'CONFIG_INPUT_MISC', 'CONFIG_IIO'):
            vals = [l for l in cfg.splitlines() if l.startswith(k + '=') or l.startswith('# ' + k + ' ')]
            print(f'  {k}: {vals if vals else ["<absent>"]}')

if __name__ == '__main__':
    main()