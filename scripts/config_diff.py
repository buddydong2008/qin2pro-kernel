#!/usr/bin/env python3
"""Diff enabled (y/m) and disabled options between two Kconfig-style files.

Each file may be a /proc/config.gz dump, a .config, or a savedefconfig fragment.
Missing keys are reported separately (a fragment only lists changed/non-default options).
Usage: python config_diff.py A B [--grep REGEX]
"""
import argparse, re, sys


def load(path):
    d = {}
    for line in open(path, encoding="utf-8", errors="replace"):
        line = line.rstrip("\n").strip()
        if not line or line.startswith("#"):
            m = re.match(r"# (CONFIG_\w+) is not set", line)
            if m:
                d[m.group(1)] = "n"
            continue
        if line.startswith("CONFIG_") and "=" in line:
            k, v = line.split("=", 1)
            d[k] = v
    return d


def on_val(v):
    return v in ("y", "m")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("a")
    ap.add_argument("b")
    ap.add_argument("--grep", default="")
    a = ap.parse_args()
    A, B = load(a.a), load(a.b)
    pat = re.compile(a.grep) if a.grep else None
    only_a = sorted(k for k in A if k not in B and (not pat or pat.search(k)))
    only_b = sorted(k for k in B if k not in A and (not pat or pat.search(k)))
    both_diff = sorted(k for k in A if k in B and A[k] != B[k] and (not pat or pat.search(k)))
    a_on = {k for k, v in A.items() if on_val(v)}
    b_on = {k for k, v in B.items() if on_val(v)}
    print(f"A={a.a}: entries={len(A)} enabled={len(a_on)}")
    print(f"B={a.b}: entries={len(B)} enabled={len(b_on)}")
    print(f"both value-mismatch: {len(both_diff)}")
    for k in both_diff[:40]:
        print(f"  {k}: A={A[k]} B={B[k]}")
    print(f"only in A (enabled in A: {sum(1 for k in only_a if A[k] in ('y','m'))}): {len(only_a)}")
    for k in only_a[:60]:
        print(f"  {k}={A[k]}")
    print(f"only in B (enabled in B: {sum(1 for k in only_b if B[k] in ('y','m'))}): {len(only_b)}")
    for k in only_b[:60]:
        print(f"  {k}={B[k]}")
    if a.grep:
        a_only_on = sorted(k for k in a_on - b_on if pat.search(k))
        b_only_on = sorted(k for k in b_on - a_on if pat.search(k))
        print(f"grep={a.grep}: enabled-only-A={len(a_only_on)} enabled-only-B={len(b_only_on)}")
        print("  A-only:", ", ".join(a_only_on[:30]))
        print("  B-only:", ", ".join(b_only_on[:30]))


if __name__ == "__main__":
    sys.exit(main())
