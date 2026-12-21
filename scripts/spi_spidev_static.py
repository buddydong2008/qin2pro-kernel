#!/usr/bin/env python3
"""Static reconciliation of SPI SPIDEV config, symbols, and DT bindings (E-035)."""
import hashlib, os, re, sys
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
WS = REPO.parent
TREE = WS / "qin2pro-kernel-tree"
STOCK_NM = WS / "qin2pro-local/work/e010_cmp/stock_12117_vmlinux.nm"
DEV_KALLSYMS = WS / "qin2pro-local/logs/device/kallsyms"
DTS = REPO / "research/evidence/2026-12-19/dev_runtime.dts"
CAND_NM = REPO / "logs/E-034/vmlinux.nm"
SPIDEV_C = TREE / "drivers/spi/spidev.c"
CONFIGS = [
    ("qin2pro-device-config", REPO / "kernel/configs/qin2pro-device-4.4.147.config"),
    ("qin2pro_stock_defconfig", REPO / "kernel/configs/qin2pro_stock_defconfig"),
    ("E-034-resolved", REPO / "logs/E-034/resolved.config"),
]

def sha(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()

def find_line(path, pattern):
    rx = re.compile(pattern)
    with open(path, "r", encoding="utf-8", errors="replace") as f:
        for i, line in enumerate(f, 1):
            if rx.search(line):
                return i, line.rstrip("\n")
    return None, None

def parse_spidev_ids(path):
    txt = path.read_text(encoding="utf-8", errors="replace")
    m = re.search(r"spidev_dt_ids\[\]\s*=\s*\{(.*?)\};", txt, re.S)
    if not m:
        return []
    return re.findall(r'\.compatible\s*=\s*"([^"]+)"', m.group(1))

def parse_dts_nodes(path):
    root = {"name": "<root>", "props": {}, "children": []}
    stack = [root]
    for raw in path.read_text(encoding="utf-8", errors="replace").splitlines():
        line = raw.strip()
        if not line or line.startswith("/*"):
            continue
        if line.endswith("{"):
            name = line[:-1].strip()
            node = {"name": name, "props": {}, "children": []}
            stack[-1]["children"].append(node)
            stack.append(node)
        elif line.startswith("}"):
            if len(stack) > 1:
                stack.pop()
        elif "=" in line and ";" in line:
            k, v = line.split("=", 1)
            stack[-1]["props"][k.strip()] = v.rsplit(";", 1)[0].strip()
    return root

def walk_nodes(n, path=""):
    name = n["name"]
    cur = (path.rstrip("/") + "/" + name) if path else name
    yield cur, n
    for c in n["children"]:
        yield from walk_nodes(c, cur)

def nm_spidev(path, kallsyms=False):
    out = []
    with open(path, "r", encoding="utf-8", errors="replace") as f:
        for line in f:
            parts = line.split()
            if len(parts) < 3:
                continue
            addr, typ, name = parts[0], parts[1], parts[2]
            if name.startswith("spidev") and typ in "TtWw":
                out.append((addr, typ, name))
    return out

def base_name(n):
    return re.sub(r"\.part\.\d+$", "", n)

print("E-035 SPI SPIDEV static reconciliation")
print("repo_head=%s" % os.popen("git -C \"%s\" rev-parse HEAD" % REPO).read().strip())
for label, p in [("dev_runtime.dts", DTS), ("spidev.c", SPIDEV_C), ("stock_nm", STOCK_NM), ("device_kallsyms", DEV_KALLSYMS), ("E-034_vmlinux_nm", CAND_NM)]:
    print("input %-18s %s sha256=%s" % (label, p, sha(p)))

ids = parse_spidev_ids(SPIDEV_C)
ln_ids, _ = find_line(SPIDEV_C, r"spidev_dt_ids\[\]")
ln_probe, _ = find_line(SPIDEV_C, r"spidev_probe\(struct spi_device")
ln_match, _ = find_line(SPIDEV_C, r"of_match_device\(spidev_dt_ids")
ln_reg, _ = find_line(SPIDEV_C, r"spi_register_driver\(&spidev_spi_driver\)")
ln_init, _ = find_line(SPIDEV_C, r"module_init\(spidev_init\)")
print("\n[1] Baseline spidev DT match table")
print("spidev.c:%s spidev_dt_ids[] ids=%s" % (ln_ids, ids))
print("spidev.c:%s probe; :%s of_match_device check; :%s register driver; :%s module_init" % (ln_probe, ln_match, ln_reg, ln_init))
print("Makefile line: %s" % (find_line(TREE / "drivers/spi/Makefile", r"spidev\.o")[1] or "<not found>"))

print("\n[2] Device runtime DT SPI nodes and compatibles")
root = parse_dts_nodes(DTS)
nodes = dict(walk_nodes(root))
spi_nodes = [(p, n) for p, n in nodes.items() if re.search(r"^spi@[0-9a-f]+$", n["name"])]
matched = []
for p, n in spi_nodes:
    comp = n["props"].get("compatible", "")
    status = n["props"].get("status", "<absent>")
    kids = [c for c in n["children"]]
    print("NODE %s status=%s compatible=%s" % (p, status, comp))
    if not kids:
        print("  children: none")
    for c in kids:
        cc = c["props"].get("compatible", "")
        print("  CHILD %s reg=%s compatible=%s" % (c["name"], c["props"].get("reg", "<none>"), cc))
        if any(x in cc for x in ids):
            matched.append((p, c["name"], cc))
for p, n in nodes.items():
    comp = n["props"].get("compatible", "")
    if "spidev" in comp.lower():
        matched.append((p, n["name"], comp))
print("DT nodes compatible with spidev driver of_match: %s" % (matched or "NONE"))
print("All DT compatibles containing spidev (case-insensitive): %d" % sum(1 for _, n in nodes.items() if "spidev" in n["props"].get("compatible", "").lower()))
silead_nodes = [(p, n["props"].get("compatible", "")) for p, n in nodes.items() if "silead_fp" in n["props"].get("compatible", "")]
print("Silead spi_fp DT nodes: %s" % silead_nodes)

print("\n[3] Baseline DTS scan for spidev bound nodes")
dts_root = TREE / "arch/arm64/boot/dts"
hit_files = []
hit_count = 0
for dp, _, fns in os.walk(dts_root):
    for fn in fns:
        if not fn.endswith((".dts", ".dtsi")):
            continue
        fp = Path(dp) / fn
        t = fp.read_text(encoding="utf-8", errors="replace")
        hits = [x for x in ["spidev", "rohm,dh2228fv", "lineartechnology,ltc2488"] if x in t]
        if hits:
            hit_files.append((str(fp.relative_to(TREE)), hits))
            hit_count += 1
print("baseline DTS files containing spidev/rohm/ltc compatible: %d %s" % (hit_count, hit_files[:10]))

print("\n[4] Config values")
for label, fp in CONFIGS:
    if fp.exists():
        print("CFG %s" % label)
        with open(fp, "r", encoding="utf-8", errors="replace") as f:
            for i, line in enumerate(f, 1):
                if re.match(r"^(# )?CONFIG_SPI_(SPIDEV|MASTER|SPRD|SPRD_ADI)\b", line):
                    print("  %s:%d %s" % (fp.name, i, line.rstrip()))

print("\n[5] spidev symbols: stock vs device vs E-034 candidate")
stock = nm_spidev(STOCK_NM)
dev = nm_spidev(DEV_KALLSYMS, True)
cand = nm_spidev(CAND_NM)
for label, arr in [("stock12117", stock), ("device", dev), ("E-034", cand)]:
    print("%s lines=%d unique_names=%d" % (label, len(arr), len(set(n for _, _, n in arr))))
    for a, t, n in arr:
        print("  %s %s %s" % (a, t, n))
def norm_set(arr):
    return set(base_name(n) for _, _, n in arr)
print("stock-vs-device normalized set equal: %s" % (norm_set(stock) == norm_set(dev)))
print("E-034 unique names not in stock normalized: %s" % sorted(set(n for _, _, n in cand) - set(n for _, _, n in stock)))
print("E-034 normalized names not in stock normalized: %s" % sorted(norm_set(cand) - norm_set(stock)))
print("stock normalized names not in E-034 normalized: %s" % sorted(norm_set(stock) - norm_set(cand)))

print("\n[6] Baseline driver source matches for Silead spi_fp compatible")
silead_hits = []
silead_lower = []
for sub in ["drivers", "arch/arm64"]:
    for dp, _, fns in os.walk(TREE / sub):
        for fn in fns:
            if not fn.endswith((".c", ".h")):
                continue
            fp = Path(dp) / fn
            try:
                t = fp.read_text(encoding="utf-8", errors="replace")
            except Exception:
                continue
            if "Silead,silead_fp" in t or "sil,silead_fp" in t:
                silead_hits.append(str(fp.relative_to(TREE)))
            if "silead_fp" in t.lower():
                for i, line in enumerate(t.splitlines(), 1):
                    if "silead_fp" in line.lower():
                        silead_lower.append("%s:%d %s" % (fp.relative_to(TREE), i, line.strip()[:140]))
print("C/H files matching exact compatible Silead,silead_fp or sil,silead_fp: %d %s" % (len(silead_hits), silead_hits[:20]))
print("C/H lines mentioning silead_fp (lowercase match): %d" % len(silead_lower))
for x in silead_lower[:20]:
    print("  " + x)

