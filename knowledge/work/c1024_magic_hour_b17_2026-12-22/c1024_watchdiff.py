#!/usr/bin/env python3
"""(1024) run watches: fetch B&M / CL / SBS / Stirling products.json + gatsby.sg,
diff vs the 12:06 feeds. Handles read off the feed, never guessed.
FIXED vs c1022: sb-129 handle is 'sb-129-eau-de-toilette' (NOT '-cologne')."""
import json, subprocess, hashlib, re, os, importlib.util

W = "/home/hatch/workspace/sotd/knowledge/work/c1022_b17_passaround_2026-12-22/watches/"
N = "/home/hatch/workspace/sotd/knowledge/work/c1024_magic_hour_b17_2026-12-22/watches/"
os.makedirs(N, exist_ok=True)
TS = "2026-12-22_14"

def fetch(url, out):
    r = subprocess.run(["curl", "-s", "-L", "--max-time", "60", url, "-o", out],
                       capture_output=True, text=True)
    if r.returncode != 0 or not os.path.exists(out) or os.path.getsize(out) == 0:
        print("FETCH FAIL", url, r.returncode, r.stderr[:200])
        return False
    return True

fetch("https://barristerandmann.com/products.json?limit=250", N + f"bm_products_{TS}.json")
fetch("https://chatillonlux.com/products.json?limit=250", N + f"cl_products_{TS}.json")
fetch("https://summerbreaksoaps.com/products.json?limit=250", N + f"sbs_products_{TS}.json")
for i in (1, 2, 3, 4):
    fetch(f"https://stirlingsoap.com/products.json?limit=250&page={i}", N + f"st_p{i}_products_{TS}.json")
fetch("https://gatsby.sg/product/facecare/shaving/", N + f"gatsby_shaving_{TS}.html")

_spec = importlib.util.spec_from_file_location("wd", "/home/hatch/workspace/sotd/knowledge/work/c910_watchdiff_2026-12-18.py")
wd = importlib.util.module_from_spec(_spec); _spec.loader.exec_module(wd)
diff, avail = wd.diff, wd.avail

diff(W + "bm_products_2026-12-22_12.json", N + f"bm_products_{TS}.json", "B&M")
diff(W + "cl_products_2026-12-22_12.json", N + f"cl_products_{TS}.json", "CL")
diff(W + "sbs_products_2026-12-22_12.json", N + f"sbs_products_{TS}.json", "SBS")

def concat(pages):
    out = {"products": []}
    for p in pages:
        out["products"] += json.load(open(p))["products"]
    return out
new = concat([N + f"st_p{i}_products_{TS}.json" for i in (1, 2, 3, 4)])
json.dump(new, open(N + f"st_all_{TS}.json", "w"))
diff(W + "st_all_2026-12-22_12.json", N + f"st_all_{TS}.json", "Stirling")

def show(path, handles):
    d = avail(path)
    for h in handles:
        print("  ", h, "->", d.get(h, "ABSENT"))

print("== B&M standing lines (14:06 feed)")
show(N + f"bm_products_{TS}.json",
     ["barristers-reserve-spice-aftershave-splash",
      "seville-aftershave",
      "ubrique-aftershave-splash", "shaving-soap-sample-lavanille"])
print("== Stirling Goron Spice / BF2026 batch (14:06 feed)")
show(N + f"st_all_{TS}.json",
     ["goron-spice-shave-soap-3oz", "goron-spice-aftershave-splash-2oz",
      "goron-spice-eau-de-toilette-cologne", "goron-spice-bath-soap",
      "goron-spice-post-shave-balm",
      "liguria-shave-soap-3oz", "liguria-aftershave-splash-2oz",
      "liguria-eau-de-toilette-cologne", "liguria-bath-soap",
      "liguria-post-shave-balm",
      "peffercorn-shave-soap-3oz", "peffercorn-aftershave-splash-2oz",
      "peffercorn-eau-de-toilette-cologne", "peffercorn-bath-soap",
      "peffercorn-post-shave-balm",
      "rejuvenation-shave-soap-3oz", "rejuvenation-bath-soap",
      "sb-129-eau-de-toilette"])
print("== CL TBD titles (14:06 feed)")
show(N + f"cl_products_{TS}.json",
     ["admiral-eau-de-toilette", "envoi-eau-de-toilette", "cant-stand-the-rain-eau-de-toilette", "sunrise-on-lasalle-eau-de-toilette"])
print("== SBS (14:06 feed)")
d = avail(N + f"sbs_products_{TS}.json")
print("   total products:", len(d), "avail:", sum(1 for v in d.values() if v[1]))
print("== Gatsby (14:06 feed)")
h = open(N + f"gatsby_shaving_{TS}.html", "rb").read()
print("   bytes:", len(h), "sha:", hashlib.sha256(h).hexdigest()[:12])
m = re.search(rb"185g|205g", h)
print("   gel weight string found:", m.group(0).decode() if m else "NONE")
old = open(W + "gatsby_shaving_2026-12-22_12.html", "rb").read()
print("   vs 12:06 bytes:", len(old), "identical:", h == old)
