#!/usr/bin/env python3
"""E-016: compare device built-in kallsyms against candidate/stock vmlinux nm text symbols."""
from __future__ import annotations

import argparse
import collections
import hashlib
import re
from pathlib import Path

TEXT_TYPES = set("TtWw")
CLONE_RE = re.compile(r"^(.*?)(?:\.(?:part|isra|constprop|cold)\.\d+)+$")


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def parse_nm(path: Path):
    text = set()
    all_names = set()
    type_counts = collections.Counter()
    for line in path.read_text(encoding="utf-8", errors="replace").splitlines():
        parts = line.split()
        if len(parts) < 3:
            continue
        typ, name = parts[1], parts[2]
        type_counts[typ] += 1
        all_names.add(name)
        if typ in TEXT_TYPES:
            text.add(name)
    return text, all_names, type_counts


def parse_device_kallsyms(path: Path):
    builtin = set()
    all_text = set()
    module_text = set()
    module_line_counts = collections.Counter()
    type_counts = collections.Counter()
    for line in path.read_text(encoding="utf-8", errors="replace").splitlines():
        parts = line.split()
        if len(parts) < 3:
            continue
        typ, name = parts[1], parts[2]
        if typ not in TEXT_TYPES:
            continue
        type_counts[typ] += 1
        all_text.add(name)
        if len(parts) > 3:
            module = parts[3]
            module_text.add(name)
            module_line_counts[module] += 1
        else:
            builtin.add(name)
    return builtin, all_text, module_text, module_line_counts, type_counts


def base_name(name: str) -> str:
    prev = None
    while prev != name:
        prev = name
        m = CLONE_RE.match(name)
        if m:
            name = m.group(1)
    return name


def heuristic_group(name: str) -> str:
    if name.startswith("fts_"):
        return "FTS"
    if name.startswith("mir3da_"):
        return "MIR3DA"
    if name.startswith("stk3x3x_") or name.startswith("stk_"):
        return "STK"
    if name.startswith("spidev_"):
        return "SPIDEV"
    if name.startswith("ir_") or name in {"get_ir_dts_info", "test_ir", "test_show", "test_store"}:
        return "IR-heuristic"
    if name.startswith("f2fs_") or name.startswith("__f2fs_") or name in {
        "get_data_block_dio_write",
        "__submit_merged_write_cond",
    }:
        return "F2FS-heuristic"
    if name.startswith("NSA_"):
        return "NSA"
    if name.startswith("headset_"):
        return "HEADSET"
    if name.startswith("i2c_"):
        return "I2C"
    if name.startswith("aw87339_"):
        return "AW87339"
    if name in {"__vma_adjust", "__vma_rb_erase"}:
        return "VMA"
    return "UNCLASSIFIED"


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--device-kallsyms", required=True, type=Path)
    ap.add_argument("--candidate-nm", required=True, type=Path)
    ap.add_argument("--stock-nm", required=True, type=Path)
    ap.add_argument("--show-extra", action="store_true", help="print every candidate-only text symbol")
    args = ap.parse_args()

    dev_builtin, dev_all, dev_mod_text, mod_lines, dev_types = parse_device_kallsyms(args.device_kallsyms)
    cand_text, cand_all, cand_types = parse_nm(args.candidate_nm)
    stock_text, stock_all, stock_types = parse_nm(args.stock_nm)

    print("E-016 symbol coverage report")
    print("method: unique symbol names; device built-in = kallsyms text type and no [module] token")
    print("text types: T/t/W/w; names are not demangled; static/local symbols are included")
    print("inputs:")
    for label, p in [("device_kallsyms", args.device_kallsyms), ("candidate_nm", args.candidate_nm), ("stock_12117_nm", args.stock_nm)]:
        print(f"  {label}: {p} size={p.stat().st_size} sha256={sha256_file(p)}")

    print("")
    print("counts:")
    print(f"  device all text unique: {len(dev_all)} (lines type counts {dict(sorted(dev_types.items()))})")
    print(f"  device built-in text unique: {len(dev_builtin)}")
    print(f"  device module text unique: {len(dev_mod_text)} (module lines {sum(mod_lines.values())})")
    print("  device module text counts (lines, module name): " + ", ".join(f"{k}={v}" for k, v in mod_lines.most_common()))
    print(f"  candidate text unique: {len(cand_text)} (all nm names {len(cand_all)})")
    print(f"  stock_12117 text unique: {len(stock_text)} (all nm names {len(stock_all)})")
    print(f"  stock_12117==device_builtin: {stock_text == dev_builtin}; stock-only={len(stock_text - dev_builtin)}; device-only={len(dev_builtin - stock_text)}")

    missing = sorted(dev_builtin - cand_text)
    extra = sorted(cand_text - dev_builtin)
    print(f"  candidate vs device built-in: missing={len(missing)} candidate_only={len(extra)}")

    cand_bases = collections.defaultdict(set)
    for n in cand_text:
        cand_bases[base_name(n)].add(n)
    clone_only = [n for n in missing if base_name(n) != n and base_name(n) in cand_bases]
    base_absent = [n for n in missing if n not in set(clone_only)]
    print(f"  missing clone-suffix-only (base present in candidate): {len(clone_only)}")
    for n in clone_only:
        print(f"    {n} -> {', '.join(sorted(cand_bases[base_name(n)]))}")
    print(f"  missing base-absent: {len(base_absent)}")

    groups = collections.defaultdict(list)
    for n in base_absent:
        groups[heuristic_group(n)].append(n)
    print("  base-absent heuristic groups (prefix/known-name heuristics, not source-level proof):")
    for k in ["FTS", "MIR3DA", "STK", "SPIDEV", "IR-heuristic", "F2FS-heuristic", "NSA", "HEADSET", "I2C", "AW87339", "VMA", "UNCLASSIFIED"]:
        if k in groups:
            print(f"    {k}: {len(groups[k])}")
    print("  heuristic rules: starts fts_/mir3da_/stk3x3x_ or stk_/spidev_/NSA_/headset_/i2c_/aw87339_; ir_ + get_ir_dts_info,test_ir,test_show,test_store; f2fs_/__f2fs_ + get_data_block_dio_write,__submit_merged_write_cond; __vma_adjust,__vma_rb_erase; remainder UNCLASSIFIED")

    print("")
    print("all base-absent missing symbols by heuristic group:")
    for k in sorted(groups, key=lambda x: (-len(groups[x]), x)):
        print(f"  [{k}] {len(groups[k])}")
        for n in groups[k]:
            print(f"    {n}")

    print("")
    print("FTS detail: ")
    dev_fts = {n for n in dev_builtin if n.startswith("fts_")}
    cand_fts = {n for n in cand_text if n.startswith("fts_")}
    print(f"  device={len(dev_fts)} candidate={len(cand_fts)} common={len(dev_fts & cand_fts)} missing={len(dev_fts - cand_fts)} candidate_extra={len(cand_fts - dev_fts)}")
    print("  missing:")
    for n in sorted(dev_fts - cand_fts):
        print(f"    {n}")
    print("  candidate_extra:")
    for n in sorted(cand_fts - dev_fts):
        print(f"    {n}")

    print("")
    print("selected driver-family counts in device built-in vs candidate text:")
    for prefix in ("fts_", "mir3da_", "stk3x3x_", "stk_", "spidev_", "ir_", "aws87339_", "aw87339_", "headset_", "i2c_"):
        d = {n for n in dev_builtin if n.startswith(prefix)}
        c = {n for n in cand_text if n.startswith(prefix)}
        print(f"  {prefix}: device={len(d)} candidate={len(c)} common={len(d & c)} missing={len(d - c)} candidate_extra={len(c - d)}")
    print("AW87339 firmware-loading callbacks missing from candidate: " + ", ".join(sorted(n for n in missing if n.startswith("aw87339_") and n.endswith("_cfg_loaded"))))
    print("SPIDEV missing: " + ", ".join(sorted(n for n in missing if n.startswith("spidev_"))))

    if args.show_extra:
        print("")
        print(f"candidate-only text symbols ({len(extra)}):")
        for n in extra:
            print(n)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
