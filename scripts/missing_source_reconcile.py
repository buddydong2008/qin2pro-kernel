#!/usr/bin/env python3
"""E-033: reconcile E-032 missing built-in symbols against baseline source and config."""
from __future__ import annotations

import argparse
import bisect
import collections
import hashlib
import re
import subprocess
import tempfile
from pathlib import Path

TEXT_TYPES = set("TtWw")
CLONE_RE = re.compile(r"^(.*?)(?:\.(?:part|isra|constprop|cold)\.\d+)+$")

GROUP_PATH_FILTERS = {
    "SPIDEV": ("drivers/spi/spidev.c",),
    "HEADSET": ("sprd-headset-sc2721.c", "sprd-headset-sc2731.c"),
    "F2FS-heuristic": ("fs/f2fs/",),
    "VMA": ("mm/",),
    "UNCLASSIFIED": ("ion_system_heap.c", "cam_drv_compat.c", "aw87339", "drivers/input/", "drivers/misc/sprd_camera/"),
    "I2C": ("aw87339", "drivers/i2c/"),
    "IR-heuristic": ("drivers/media/", "drivers/misc/"),
    "STK": ("drivers/iio/", "drivers/input/", "drivers/sensors/"),
    "MIR3DA": ("drivers/iio/", "drivers/input/", "drivers/sensors/"),
    "NSA": ("drivers/iio/", "drivers/input/", "drivers/sensors/"),
}


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def parse_nm(path: Path):
    text = set()
    for line in path.read_text(encoding="utf-8", errors="replace").splitlines():
        parts = line.split()
        if len(parts) < 3:
            continue
        if parts[1] in TEXT_TYPES:
            text.add(parts[2])
    return text


def parse_device_builtin(path: Path):
    builtin = set()
    for line in path.read_text(encoding="utf-8", errors="replace").splitlines():
        parts = line.split()
        if len(parts) < 3 or parts[1] not in TEXT_TYPES:
            continue
        if len(parts) == 3:
            builtin.add(parts[2])
    return builtin


def base_name(name: str) -> str:
    prev = None
    while prev != name:
        prev = name
        m = CLONE_RE.match(name)
        if m:
            name = m.group(1)
    return name


def heuristic_group(name: str) -> str:
    if name.startswith("mir3da_"):
        return "MIR3DA"
    if name.startswith("stk3x3x_") or name.startswith("stk_"):
        return "STK"
    if name.startswith("spidev_"):
        return "SPIDEV"
    if name.startswith("ir_") or name in {"get_ir_dts_info", "test_ir", "test_show", "test_store"}:
        return "IR-heuristic"
    if name.startswith("f2fs_") or name.startswith("__f2fs_") or name in {"get_data_block_dio_write", "__submit_merged_write_cond"}:
        return "F2FS-heuristic"
    if name.startswith("NSA_"):
        return "NSA"
    if name.startswith("headset_"):
        return "HEADSET"
    if name.startswith("i2c_"):
        return "I2C"
    if name in {"__vma_adjust", "__vma_rb_erase"}:
        return "VMA"
    return "UNCLASSIFIED"


def source_hits(tree: Path, patterns: list[str]):
    with tempfile.NamedTemporaryFile("w", encoding="utf-8", delete=False) as tf:
        tf.write("\n".join(patterns) + "\n")
        patfile = Path(tf.name)
    try:
        cmd = ["git", "-C", str(tree), "grep", "-n", "-I", "-F", "-w", "-f", str(patfile),
               "HEAD", "--", "*.c", "*.h", "*.S", "Kconfig*", "Makefile*", "*.dts", "*.dtsi"]
        res = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="replace")
        if res.returncode not in (0, 1):
            raise SystemExit("git grep failed: " + res.stderr[:500])
        hits = collections.defaultdict(set)
        for line in res.stdout.splitlines():
            parts = line.split(":", 3)
            if len(parts) < 4:
                continue
            _head, path, lineno, text = parts
            for p in patterns:
                if re.search(r"(?<![A-Za-z0-9_])" + re.escape(p) + r"(?![A-Za-z0-9_])", text):
                    hits[p].add(f"{path}:{lineno}")
        return hits
    finally:
        patfile.unlink(missing_ok=True)


def parse_stock_nm(path: Path):
    rows = []
    for line in path.read_text(encoding="utf-8", errors="replace").splitlines():
        p = line.split()
        if len(p) < 3:
            continue
        try:
            addr = int(p[0], 16)
        except ValueError:
            continue
        rows.append((addr, p[1], p[2]))
    rows.sort()
    return rows


def relevant_hits(name: str, group: str, hits) -> list[str]:
    files = sorted(hits.get(name, ()))
    filt = GROUP_PATH_FILTERS.get(group, ())
    if not filt:
        return []
    return [f for f in files if any(s in f for s in filt)]


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--candidate-nm", required=True, type=Path)
    ap.add_argument("--device-kallsyms", required=True, type=Path)
    ap.add_argument("--stock-nm", required=True, type=Path)
    ap.add_argument("--baseline-tree", required=True, type=Path)
    ap.add_argument("--resolved-config", required=True, type=Path)
    args = ap.parse_args()

    rev = subprocess.run(["git", "-C", str(args.baseline_tree), "rev-parse", "HEAD"],
                         capture_output=True, text=True, check=True).stdout.strip()
    dev = parse_device_builtin(args.device_kallsyms)
    cand = parse_nm(args.candidate_nm)
    stock = parse_nm(args.stock_nm)
    missing = sorted(dev - cand)
    clones = []
    base_absent = []
    for n in missing:
        b = base_name(n)
        if b != n and b in cand:
            clones.append(n)
            continue
        if b != n and any(x.startswith(b + ".") for x in cand):
            clones.append(n)
            continue
        base_absent.append(n)
    groups = collections.defaultdict(list)
    for n in base_absent:
        groups[heuristic_group(n)].append(n)
    base_to_group = {}
    for g, names in groups.items():
        for n in names:
            base_to_group.setdefault(base_name(n), g)
    patterns = sorted(base_to_group)
    hits = source_hits(args.baseline_tree, patterns)
    stock_rows = parse_stock_nm(args.stock_nm)
    stock_addrs = [r[0] for r in stock_rows]
    cfg = args.resolved_config.read_text(encoding="utf-8", errors="replace").splitlines()

    print("E-033 missing built-in symbol source/config reconciliation")
    print("method: device built-in text symbols minus E-032 candidate text symbols;")
    print("        base-absent names are those not explained by a clone suffix already present in candidate.")
    print("inputs:")
    for label, p in [("device_kallsyms", args.device_kallsyms), ("candidate_nm", args.candidate_nm),
                     ("stock_nm", args.stock_nm), ("resolved_config", args.resolved_config)]:
        print(f"  {label}: {p} size={p.stat().st_size} sha256={sha256_file(p)}")
    print(f"  baseline_tree: {args.baseline_tree} HEAD={rev}")
    print("")
    print("counts:")
    print(f"  device built-in text unique: {len(dev)}")
    print(f"  candidate text unique: {len(cand)}")
    print(f"  missing total: {len(missing)}")
    print(f"  missing clone-suffix-only: {len(clones)}")
    print(f"  missing base-absent: {len(base_absent)}")
    print("  base-absent groups: " + ", ".join(f"{g}={len(n)}" for g, n in sorted(groups.items())))
    print("")
    print("candidate clone-suffix matches among base-absent names:")
    any_suffix = False
    for b in patterns:
        cands = sorted(x for x in cand if x.startswith(b + "."))
        if cands:
            print(f"  {b} -> " + ", ".join(cands[:5]))
            any_suffix = True
    if not any_suffix:
        print("  none")
    print("")
    print(f"source presence in baseline HEAD ({rev}), relevant path filter per group:")
    for g in sorted(groups):
        names = groups[g]
        bases = sorted({base_name(n) for n in names})
        present = [b for b in bases if relevant_hits(b, g, hits)]
        absent = [b for b in bases if not relevant_hits(b, g, hits)]
        print(f"[{g}] symbols={len(names)} base={len(bases)} source_present={len(present)} source_absent={len(absent)}")
        for b in present:
            files = relevant_hits(b, g, hits)
            shown = ", ".join(files[:3]) + (" ..." if len(files) > 3 else "")
            print(f"  PRESENT {b}: {shown}")
        if absent:
            print("  ABSENT: " + ", ".join(absent))
    print("")
    print("selected resolved-config entries:")
    for line in cfg:
        if "SPI_SPIDEV" in line or "F2FS_FS=" in line or "ION_SPRD" in line or "SPRD_CAMERA_DCAM_IF_R5P0_ISP_R6P12" in line or "SND_SOC_SPRD_CODEC_SC2721" in line:
            print("  " + line)
    print("")
    print("stock nm neighborhood for missing base-absent symbols (address, prev, next):")
    for g in sorted(groups):
        names = groups[g]
        if g in ("STK", "MIR3DA"):
            addrs = []
            for n in names:
                for a, t, nm in stock_rows:
                    if nm == n:
                        addrs.append(a)
                        break
            if not addrs:
                continue
            lo, hi = min(addrs), max(addrs)
            i = bisect.bisect_left(stock_addrs, lo)
            j = bisect.bisect_right(stock_addrs, hi)
            prev = stock_rows[max(0, i - 1)][2]
            nxt = stock_rows[min(len(stock_rows) - 1, j)][2]
            print(f"  [{g}] address range {lo:#x}..{hi:#x} prev={prev} next={nxt}")
            continue
        for n in names:
            match = next((r for r in stock_rows if r[2] == n), None)
            if not match:
                print(f"  [{g}] {n}: NOT_FOUND")
                continue
            a, t, nm = match
            i = bisect.bisect_left(stock_addrs, a)
            prev = stock_rows[max(0, i - 1)][2]
            nxt = stock_rows[min(len(stock_rows) - 1, i + 1)][2]
            print(f"  [{g}] {a:#x} {nm} prev={prev} next={nxt}")
    print("")
    print("limits: source presence is text-token matching in baseline HEAD, not build proof;")
    print("        stock neighborhood is contextual inference from symbol ordering/addresses; runtime NOT_TESTED.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
