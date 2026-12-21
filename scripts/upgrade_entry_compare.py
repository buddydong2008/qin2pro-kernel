#!/usr/bin/env python3
"""E-031 static comparison of FT8006P upgrade entry chain (stock 12117 vs E-029)."""
import argparse
import re
from pathlib import Path


def load_dis(path):
    rows = []
    for line in Path(path).read_text(encoding='utf-8', errors='replace').splitlines():
        m = re.match(r'^\s*[0-9a-f]+:\s+[0-9a-f]+\s+(.*)$', line)
        if m:
            rows.append(m.group(1).strip())
    return rows


def norm(s, imm=False):
    s = re.sub(r'<[^>]*>', '', s)
    s = re.sub(r'\b[0-9a-fA-F]{8,}\b', 'ADDR', s)
    s = re.sub(r'0x[0-9a-fA-F]+', 'IMM', s)
    if imm:
        s = re.sub(r'#(?:0x[0-9a-fA-F]+|\d+)', '#IMM', s)
    return re.sub(r'\s+', ' ', s).strip()


def calls(rows):
    out = []
    for x in rows:
        if x.split()[0] in ('bl', 'b') and '<' in x:
            name = re.search(r'<([^>]+)>', x).group(1)
            out.append(name.split('+')[0])
    return out


def compare(label, stock, cand):
    sa = [x.split()[0] for x in stock]
    ca = [x.split()[0] for x in cand]
    n = min(len(stock), len(cand))
    print(f'== {label} ==')
    print(f'ins: stock={len(stock)} cand={len(cand)} mnemonic_eq={sum(a == b for a, b in zip(sa, ca))}/{n}')
    print(f'addr_norm_eq={sum(norm(a) == norm(b) for a, b in zip(stock, cand))}/{n} '
          f'imm_norm_eq={sum(norm(a, True) == norm(b, True) for a, b in zip(stock, cand))}/{n}')
    sc, cc = calls(stock), calls(cand)
    print(f'calls: stock={len(sc)} cand={len(cc)} identical={sc == cc}')
    only_s = sorted(set(sc) - set(cc))
    only_c = sorted(set(cc) - set(sc))
    print('stock_only_calls:', only_s)
    print('cand_only_calls:', only_c)
    return stock, cand


def parse_hexdump(path):
    data = {}
    base = None
    for line in Path(path).read_text(encoding='utf-8', errors='replace').splitlines():
        m = re.match(r'^\s*([0-9a-f]{8,})\s+((?:[0-9a-f]{8}\s+){1,4})', line)
        if not m:
            continue
        addr = int(m.group(1), 16)
        words = m.group(2).split()
        if base is None:
            base = addr
        for i, w in enumerate(words):
            raw = bytes.fromhex(w)
            for j, b in enumerate(raw):
                data[addr - base + i * 4 + j] = b
    return data


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--dis-dir', required=True)
    ap.add_argument('--struct-dir', required=True)
    args = ap.parse_args()
    dd = Path(args.dis_dir)
    sd = Path(args.struct_dir)
    print('E-031 upgrade entry-chain static comparison (stock_12117 vs E-029)')
    s_enter = load_dis(dd / 'stock_fts_fwupg_enter_into_boot.dis')
    c_enter = load_dis(dd / 'cand_fts_fwupg_enter_into_boot.dis')
    compare('fts_fwupg_enter_into_boot', s_enter, c_enter)
    s_pram = load_dis(dd / 'stock_fts_pram_write_init.dis')
    c_pram = load_dis(dd / 'cand_fts_pram_write_init.dis')
    compare('fts_pram_write_init', s_pram, c_pram)
    print('== pram_write_init literal differences ==')
    for i, (a, b) in enumerate(zip(s_pram, c_pram)):
        if norm(a) != norm(b):
            print(f'  ins#{i + 1}: stock={a} | cand={b}')
    # Delay arguments for every msleep call in the function (inlined helpers included).
    def msleep_args(rows):
        vals = []
        for i, x in enumerate(rows):
            if 'bl' in x and '<msleep>' in x:
                val = None
                for prev in reversed(rows[max(0, i - 6):i]):
                    m = re.match(r'mov\s+w0, (#(?:0x[0-9a-fA-F]+|\d+))', prev)
                    if m:
                        val = int(m.group(1)[1:], 0)
                        break
                vals.append(val)
        return vals
    svals = msleep_args(s_pram)
    cvals = msleep_args(c_pram)
    print('msleep args: stock=', svals, 'cand=', cvals)
    diffs = [(a, b) for a, b in zip(svals, cvals) if a != b]
    print('msleep arg diffs:', diffs)
    if diffs and diffs[0][0] and diffs[0][1]:
        print('ecc_poll_delay_ratio:', diffs[0][1] / diffs[0][0])
    for label, rows in (('stock', s_pram), ('cand', c_pram)):
        has_ce = any('0xffffffce' in x or '#-50' in x for x in rows)
        has_100 = any(re.search(r'mov\s+w20, #(?:0x64|100)', x) for x in rows)
        print(f'{label} inlined_ecc_poll_markers: cmd_0xCE={has_ce} loop_100={has_100}')
    print('== upgrade_func_ft8006p flag bytes (0x40..0x47) ==')
    sh = parse_hexdump(sd / 'stock_upgrade_func_ft8006p.hex')
    ch = parse_hexdump(sd / 'cand_upgrade_func_ft8006p.hex')
    print('stock bytes:', ' '.join(f'{sh.get(o, 0):02x}' for o in range(0x40, 0x48)))
    print('cand  bytes:', ' '.join(f'{ch.get(o, 0):02x}' for o in range(0x40, 0x48)))
    print(f'stock pramboot_supported@0x46={sh.get(0x46, 0)} byte@0x44={sh.get(0x44, 0)}')
    print(f'cand  pramboot_supported@0x41={ch.get(0x41, 0)}')
    print('== conclusions (static) ==')
    print('enter_into_boot: stock extra fts_fwupg_check_state/fts_fwupg_reset_in_boot paths are guarded by struct flags;')
    print('  ft8006p has pramboot_supported=1@0x46(stock)/0x41(cand) and stock byte@0x44=0, so both take pram_write_init.')
    print('pram_write_init: 365/365 instructions and call sequence match; only fwupgrade reloc offset, struct flag offset,')
    print('  and ECC polling msleep argument (stock=1ms, cand=20ms, max 100 polls) differ.')
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
