#!/usr/bin/env python3
"""Compare text-symbol identifiers in kernel source files against /proc/kallsyms (text symbols only).

Usage:
  python symcmp.py KALLSYMS TREE_ROOT LABEL GLOB PREFIX[,PREFIX...] [--limit N]

Note: /proc/kallsyms with CONFIG_KALLSYMS_ALL=n only lists text symbols (t/T/w/W),
so data/variable identifiers will legitimately appear as misses.
"""
import argparse, glob, os, re, sys


def load_kallsyms(path):
    syms = set()
    with open(path, encoding="utf-8", errors="replace") as f:
        for line in f:
            p = line.split()
            if len(p) >= 3 and p[1] in ("t", "T", "w", "W"):
                syms.add(p[2])
    return syms


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("kallsyms")
    ap.add_argument("tree")
    ap.add_argument("label")
    ap.add_argument("glob", help="path pattern relative to tree; may use **")
    ap.add_argument("prefixes", help="comma separated identifier prefixes")
    ap.add_argument("--limit", type=int, default=15)
    a = ap.parse_args()
    syms = load_kallsyms(a.kallsyms)
    prefixes = tuple(p for p in a.prefixes.split(",") if p)
    files = [p for p in glob.glob(os.path.join(a.tree, a.glob), recursive=True) if os.path.isfile(p)]
    ids = set()
    for fp in files:
        txt = open(fp, encoding="utf-8", errors="replace").read()
        for m in re.finditer(r"\b([A-Za-z_][A-Za-z0-9_]*)\b", txt):
            w = m.group(1)
            if w.startswith(prefixes):
                ids.add(w)
    hit = sorted(w for w in ids if w in syms)
    miss = sorted(w for w in ids if w not in syms)
    print(f"## {a.label}: files={len(files)} src_ids={len(ids)} in_kallsyms={len(hit)} missing={len(miss)}")
    print("   hit:", ", ".join(hit[: a.limit]))
    print("   miss:", ", ".join(miss[: a.limit]))


if __name__ == "__main__":
    sys.exit(main())
