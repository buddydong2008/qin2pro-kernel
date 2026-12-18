
import os
ev = r"C:/Users/drq-b/dsh/qin2pro-kernel/research/evidence/2026-12-19"
def load(name):
    d = {}
    for line in open(os.path.join(ev, name), encoding="utf-8", errors="replace"):
        line = line.strip()
        if not line or line.startswith("#"):
            continue
        if "=" in line:
            k, v = line.split("=", 1); d[k] = v
        elif line.startswith("CONFIG_"):
            d[line] = "y"
    return d
hx = load("hx_defconfig_sharkl3"); hxa = load("hx_defconfig_A1_EU"); kx = load("kx_defconfig")
print("hx_sharkl3", len(hx), "hx_A1_EU", len(hxa), "kx", len(kx))
print("hx_A1EU vs sharkl3 diff:", len(set(hx.items()) ^ set(hxa.items())))
only_kx = sorted(set(kx) - set(hx)); only_hx = sorted(set(hx) - set(kx))
print("in kx not hx:", len(only_kx), " in hx not kx:", len(only_hx))
import re
for pat in ["TOUCHSCREEN", "FOCAL", "ADAPTIVE", "DRM", "FB_", "PANEL", "POWERVR", "PXA", "POWERV", "SPRDWL", "SPRDWIFI", "SIPC", "ION", "MMC", "USB", "SND", "SPRD", "ARCH_SPRD", "GE8", "GPU", "ROGUE", "MALI", "FM", "BT", "RFKILL", "CONFIG_VT", "ANDROID", "DEBUG_INFO", "MODULE"]:
    hh = sorted(k for k in hx if pat in k); kk = sorted(k for k in kx if pat in k)
    print(f"--- {pat}: hx={len(hh)} kx={len(kk)}")
    print("  hx:", ", ".join(hh[:14]))
    print("  kx-only:", ", ".join(sorted(set(kk)-set(hh))[:14]))
