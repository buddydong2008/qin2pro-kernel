#!/usr/bin/env python3
"""Compare stock 12117 FTS FT8006P symbols with the E-022 V2_2 build (read-only).

Inputs are local ELF/Image artifacts; the script prints addresses, function
sizes (next STT_FUNC symbol), instruction counts, a normalized comparison of
the two get_hlic_ver functions, and call targets for the upgrade/resume paths.
"""
import argparse
import bisect
import re

from capstone import Cs, CS_ARCH_ARM64, CS_MODE_LITTLE_ENDIAN
from elftools.elf.elffile import ELFFile

MD = Cs(CS_ARCH_ARM64, CS_MODE_LITTLE_ENDIAN)


def stock_model(path):
    data = open(path, 'rb').read()
    elf = ELFFile(open(path, 'rb'))
    symtab = elf.get_section_by_name('.symtab')
    funcs = sorted((s['st_value'], s.name) for s in symtab.iter_symbols()
                   if s['st_info']['type'] == 'STT_FUNC' and s['st_value'])
    names = {n: a for a, n in funcs}
    addrs = [a for a, _ in funcs]

    def va2off(va):
        for seg in elf.iter_segments():
            if seg['p_type'] == 'PT_LOAD' and seg['p_vaddr'] <= va < seg['p_vaddr'] + seg['p_filesz']:
                return seg['p_offset'] + (va - seg['p_vaddr'])
        raise ValueError('unmapped VA 0x%x' % va)

    def end(addr):
        i = bisect.bisect_right(addrs, addr)
        return addrs[i] if i < len(addrs) else addr + 4

    def symat(addr):
        i = bisect.bisect_right(addrs, addr) - 1
        if i < 0:
            return '?'
        base, name = funcs[i]
        return name + ('+0x%x' % (addr - base) if addr != base else '')

    def insns(name):
        a = names[name]
        b = end(a)
        return list(MD.disasm(data[va2off(a):va2off(b)], a)), b - a

    return names, insns, symat


def image_model(image_path, nm_path):
    img = open(image_path, 'rb').read()
    funcs = []
    for line in open(nm_path, errors='ignore'):
        m = re.match(r'^([0-9a-f]+)\s+([tT])\s+(\S+)', line)
        if m:
            funcs.append((int(m.group(1), 16), m.group(3)))
    funcs.sort()
    names = {n: a for a, n in funcs}
    addrs = [a for a, _ in funcs]
    base = names['_text']

    def end(addr):
        i = bisect.bisect_right(addrs, addr)
        return addrs[i] if i < len(addrs) else addr + 4

    def symat(addr):
        i = bisect.bisect_right(addrs, addr) - 1
        if i < 0:
            return '?'
        base_a, name = funcs[i]
        return name + ('+0x%x' % (addr - base_a) if addr != base_a else '')

    def insns(name):
        a = names[name]
        b = end(a)
        return list(MD.disasm(img[a - base:b - base], a)), b - a

    return names, insns, symat


def norm_ins(ins):
    # Mask absolute addresses/symbols only; keep small decimal offsets such as
    # [x20, #2] vs [x20, #3], which are the real difference in get_hlic_ver.
    op = re.sub(r'0x[0-9a-f]+', 'IMM', ins.op_str)
    op = re.sub(r'<[^>]*>', '<>', op)
    return ins.mnemonic + ' ' + op


def call_targets(insns, symat):
    out = []
    for ins in insns:
        if ins.mnemonic.startswith('bl'):
            m = re.search(r'0x([0-9a-f]+)', ins.op_str)
            if m:
                out.append(symat(int(m.group(1), 16)))
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--stock-elf', required=True)
    ap.add_argument('--v22-image', required=True)
    ap.add_argument('--v22-nm', required=True)
    args = ap.parse_args()

    s_names, s_ins, s_symat = stock_model(args.stock_elf)
    v_names, v_ins, v_symat = image_model(args.v22_image, args.v22_nm)

    print('== stock 12117 FT8006P-area function sizes (bytes from next STT_FUNC)')
    for n in ['fts_crc16_calc_host', 'fts_resume_work', 'fts_lic_upgrade',
              'cal_lcdinitcode_checksum', 'find_bank', 'fts_ft8006p_get_hlic_ver',
              'print_data', 'cal_lcdinitcode_ecc', 'fts_ft8006p_upgrade_mode',
              'fts_ft8006p_param_upgrade', 'fts_ft8006p_upgrade', 'fts_ft8006p_lic_upgrade']:
        ins, size = s_ins(n)
        print('%-30s addr=%#x bytes=%d insns=%d' % (n, s_names[n], size, len(ins)))

    print('')
    print('== E-022 V2_2 build function sizes')
    for n in ['fts_ft8006_get_hlic_ver', 'cal_lcdinitcode_ecc', 'print_data',
              'cal_lcdinitcode_checksum.part.0', 'fts_ft8006_write_ecc',
              'fts_ft8006_init', 'fts_ft8006_force_upgrade',
              'fts_ft8006_param_upgrade', 'fts_ft8006_upgrade',
              'fts_ft8006_lic_upgrade', 'fts_tpd_resume_work_callback']:
        if n in v_names:
            ins, size = v_ins(n)
            print('%-30s addr=%#x bytes=%d insns=%d' % (n, v_names[n], size, len(ins)))
        else:
            print('%-30s ABSENT' % n)

    print('')
    print('== normalized diff: stock fts_ft8006p_get_hlic_ver vs E-022 V2_2 fts_ft8006_get_hlic_ver')
    a, _ = s_ins('fts_ft8006p_get_hlic_ver')
    b, _ = v_ins('fts_ft8006_get_hlic_ver')
    eq = 0
    for i in range(max(len(a), len(b))):
        x = norm_ins(a[i]) if i < len(a) else '<none>'
        y = norm_ins(b[i]) if i < len(b) else '<none>'
        same = x == y
        eq += int(same)
        print(('%03d EQ   ' if same else '%03d DIFF ') % i)
        if not same:
            print('      stock: %s' % x)
            print('      v2_2 : %s' % y)
    print('insns stock=%d v2_2=%d normalized_equal=%d' % (len(a), len(b), eq))

    print('')
    print('== calls')
    for n in ['fts_ft8006p_upgrade', 'fts_ft8006p_param_upgrade', 'fts_ft8006p_lic_upgrade',
              'fts_ft8006p_upgrade_mode', 'fts_lic_upgrade', 'fts_fwupg_auto_upgrade', 'fts_resume_work']:
        ins, _ = s_ins(n)
        print('stock %s: %s' % (n, ', '.join(call_targets(ins, s_symat))))
    for n in ['fts_tpd_resume_work_callback']:
        ins, _ = v_ins(n)
        print('v2_2 %s: %s' % (n, ', '.join(call_targets(ins, v_symat))))


if __name__ == '__main__':
    main()
