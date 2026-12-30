#!/usr/bin/env python3
"""Learner run 2026-12-18 ~17:06 — watch diff vs the 15:06 feeds.
B&M, CL, Stirling (4 pages); also prints the standing watch lines
(Goron Spice batch, Ubrique, Spice splash, TBD titles)."""
import json, sys, importlib.util
_spec = importlib.util.spec_from_file_location(
    "wd", "/home/hatch/workspace/sotd/knowledge/work/c910_watchdiff_2026-12-18.py")
wd = importlib.util.module_from_spec(_spec); _spec.loader.exec_module(wd)
diff, avail = wd.diff, wd.avail

W = "/home/hatch/workspace/sotd/knowledge/work/"
diff(W + "bm_products_2026-12-18_15.json",
     W + "c915_watches/bm_products_2026-12-18_17.json", "B&M")
diff(W + "cl_products_2026-12-18_15.json",
     W + "c915_watches/cl_products_2026-12-18_17.json", "CL")

# Stirling: concat 4 pages
def concat(pages):
    out = {"products": []}
    for p in pages:
        out["products"] += json.load(open(p))["products"]
    return out

old = concat([W + f"st{i}_products_2026-12-18_15.json" for i in (1, 2, 3, 4)])
new = concat([W + f"c915_watches/st{i}_products_2026-12-18_17.json" for i in (1, 2, 3, 4)])
json.dump(old, open(W + "c915_watches/st_all_2026-12-18_15.json", "w"))
json.dump(new, open(W + "c915_watches/st_all_2026-12-18_17.json", "w"))
diff(W + "c915_watches/st_all_2026-12-18_15.json",
     W + "c915_watches/st_all_2026-12-18_17.json", "Stirling")

# Standing watch lines
def show(path, handles):
    d = avail(path)
    for h in handles:
        print("  ", h, "->", d.get(h, "ABSENT"))

print("== B&M standing lines (17:06 feed)")
show(W + "c915_watches/bm_products_2026-12-18_17.json",
     ["barristers-reserve-spice-aftershave-splash",
      "ubrique-aftershave-splash", "lavanille-shaving-soap-sample"])
print("== Stirling Goron Spice / BF2026 batch (17:06 feed)")
show(W + "c915_watches/st_all_2026-12-18_17.json",
     ["goron-spice-shave-soap-3oz", "goron-spice-aftershave-splash-2oz",
      "goron-spice-eau-de-toilette-cologne", "goron-spice-bath-soap",
      "goron-spice-post-shave-balm",
      "liguria-shave-soap-3oz", "liguria-aftershave-splash-2oz",
      "liguria-eau-de-toilette-cologne", "liguria-bath-soap",
      "liguria-post-shave-balm",
      "peffercorn-shave-soap-3oz", "peffercorn-aftershave-splash-2oz",
      "peffercorn-eau-de-toilette-cologne", "peffercorn-bath-soap",
      "peffercorn-post-shave-balm",
      "rejuvenation-shave-soap-3oz", "rejuvenation-bath-soap"])
print("== CL TBD titles (17:06 feed)")
show(W + "c915_watches/cl_products_2026-12-18_17.json",
     ["admiral", "envoi", "can-t-stand-the-rain", "sunrise-on-lasalle"])
