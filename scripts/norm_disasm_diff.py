#!/usr/bin/env python3
"""Compare two aarch64 objdump -d listings instruction by instruction.
Normalizes branch/call targets and data-pointer immediates (adrp/add) so
relocated rodata/data addresses do not count as semantic differences."""
import re, sys

LINE = re.compile(r"^([0-9a-f]+):\s+[0-9a-f]{8}\s+(.*)$")

def parse(path):
    out = []
    for line in open(path, encoding="utf-8", errors="replace"):
        m = LINE.match(line.rstrip("\n"))
        if not m:
            continue
        addr, ins = m.group(1), m.group(2)
        norm = re.sub(r"ffffff80[0-9a-f]{8}", "<ADDR>", ins)
        norm = re.sub(r"\b(adrp\s+\w+,\s*)[0-9a-f]+", r"\1<PAGE>", norm)
        norm = re.sub(r"^(add|sub)\s+(x\d+,\s*x\d+,\s*)#0x[0-9a-f]+", r"\1 \2#<IMM>", norm)
        norm = re.sub(r"<([^>]+)>", "", norm)
        out.append((addr, ins, norm))
    return out

def main(a_path, b_path, label):
    a, b = parse(a_path), parse(b_path)
    mism = []
    for i in range(max(len(a), len(b))):
        x = a[i] if i < len(a) else None
        y = b[i] if i < len(b) else None
        if x is None or y is None or x[2] != y[2]:
            mism.append((i, x, y))
    print(f"=== {label}")
    print(f"instructions_a={len(a)} instructions_b={len(b)} normalized_mismatches={len(mism)}")
    for i, x, y in mism[:20]:
        print(f"#{i} A={x[0]}: {x[1] if x else None} || B={y[0]}: {y[1] if y else None}")
    return 1 if mism else 0

if __name__ == "__main__":
    if len(sys.argv) != 5:
        raise SystemExit("usage: norm_disasm_diff.py A.dis B.dis LABEL EXIT_FILE")
    rc = main(sys.argv[1], sys.argv[2], sys.argv[3])
    open(sys.argv[4], "w").write(f"{rc}\n")
    raise SystemExit(0)
