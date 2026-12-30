#!/usr/bin/env python3
"""Watch diff for learner run 2026-12-22 ~00:06 EST (c1008).
Compares fresh products.json feeds against the c1005 22:06 feeds.
Prints per-feed: total, any-avail, all-avail, flips (id, title, old->new)."""
import json, sys, os
OLD_DIR = "/home/hatch/workspace/sotd/knowledge/work/c1005_figaro_nonfoam_2026-12-21/watches"
NEW_DIR = "/home/hatch/workspace/sotd/knowledge/work/c1008_figaro_nonfoam_inci_2026-12-22/watches"
FEEDS = {
    "B&M": ("bm_products_2026-12-21_22.json", "bm_products_2026-12-22_00.json"),
    "CL": ("cl_products_2026-12-21_22.json", "cl_products_2026-12-22_00.json"),
    "Stirling p1": ("st_p1_products_2026-12-21_22.json", "st_p1_products_2026-12-22_00.json"),
    "Stirling p2": ("st_p2_products_2026-12-21_22.json", "st_p2_products_2026-12-22_00.json"),
    "Stirling p3": ("st_p3_products_2026-12-21_22.json", "st_p3_products_2026-12-22_00.json"),
    "Stirling p4": ("st_p4_products_2026-12-21_22.json", "st_p4_products_2026-12-22_00.json"),
}
def load(path):
    with open(path) as f:
        d = json.load(f)
    return d["products"] if isinstance(d, dict) and "products" in d else d
def avail(p):
    vs = p.get("variants", [])
    if not vs:
        return None, None
    av = [bool(v.get("available")) for v in vs]
    return any(av), all(av)
for name, (old_f, new_f) in FEEDS.items():
    old = {p["id"]: p for p in load(os.path.join(OLD_DIR, old_f))}
    new = {p["id"]: p for p in load(os.path.join(NEW_DIR, new_f))}
    o_any = sum(1 for p in old.values() if avail(p)[0])
    n_any = sum(1 for p in new.values() if avail(p)[0])
    o_all = sum(1 for p in old.values() if avail(p)[1])
    n_all = sum(1 for p in new.values() if avail(p)[1])
    print(f"{name}: total {len(old)}->{len(new)} any-avail {o_any}->{n_any} all-avail {o_all}->{n_all}")
    for pid in sorted(set(old) | set(new)):
        if pid not in old:
            print(f"  NEW id={pid} title={new[pid].get('title')!r}")
        elif pid not in new:
            print(f"  GONE id={pid} title={old[pid].get('title')!r}")
        else:
            oa, ob = avail(old[pid]); na, nb = avail(new[pid])
            if (oa, ob) != (na, nb):
                print(f"  FLIP id={pid} {old[pid].get('title')!r}: any {oa}->{na} all {ob}->{nb}")
