#!/usr/bin/env python3
"""Run 2026-12-31 ~07:06 — diff watch feeds vs 05:06 (c1321) baselines + Oumo alt-domain status."""
import json, re

def load(p):
    try:
        return json.load(open(p))["products"]
    except Exception as e:
        print("ERR", p, e); return []

NEW = "/home/hatch/workspace/sotd/knowledge/work/c1322_ming_exceed_2026-12-31/watches/"
BASE = "/home/hatch/workspace/sotd/knowledge/work/c1321_ming_prelaunch_2026-12-31/watches/"

def summ(ps):
    return {p["handle"]: (p["title"],
                         sum(1 for v in p["variants"] if v["available"]),
                         len(p["variants"]),
                         sorted(set(v["price"] for v in p["variants"])),
                         p.get("updated_at")) for p in ps}

for name, newfiles, basefiles in [
    ("B&M", ["bm_products.json"], [BASE + "bm_products.json"]),
    ("CL", ["cl_products.json"], [BASE + "cl_products.json"]),
    ("WWBW", ["wwbw_products.json"], [BASE + "wwbw_products.json"]),
    ("Stirling", [f"st_p{i}.json" for i in (1, 2, 3, 4)], [BASE + f"st_p{i}.json" for i in (1, 2, 3, 4)]),
    ("Urkunet", ["urkunet_products.json"], [BASE + "urkunet_products.json"]),
    ("Arno", ["arno_products.json"], [BASE + "arno_products.json"]),
]:
    cur = []
    for f in newfiles: cur += load(NEW + f)
    old = []
    for f in basefiles: old += load(f)
    cs, os_ = summ(cur), summ(old)
    print(f"== {name}: {len(old)} -> {len(cur)} products")
    added = sorted(set(cs) - set(os_)); removed = sorted(set(os_) - set(cs))
    changed = [h for h in set(cs) & set(os_) if cs[h][:4] != os_[h][:4]]
    print("  added:", added[:10])
    print("  removed:", removed[:10])
    for h in sorted(changed)[:30]:
        print("  CHANGED:", h, "| old:", os_[h][:4], "| new:", cs[h][:4])
    uts = set(v[4] for v in cs.values())
    print("  distinct updated_at:", len(uts), sorted(uts)[:2])

# Oumo alt-domain: vs 05:06 alt baseline, plus Ming Exceed / ChiTu / Suzhou status
alt_new = []
for i in (1, 2, 3): alt_new += load(NEW + f"oumo_alt_p{i}.json")
alt_old = []
for i in (1, 2, 3): alt_old += load("/home/hatch/workspace/sotd/knowledge/work/c1321_ming_prelaunch_2026-12-31/oumo_alt_p%d.json" % i)
ns, os_ = summ(alt_new), summ(alt_old)
print(f"== Oumo alt: {len(alt_old)} -> {len(alt_new)} products")
added = sorted(set(ns) - set(os_)); removed = sorted(set(os_) - set(ns))
changed = [h for h in set(ns) & set(os_) if ns[h][:4] != os_[h][:4]]
print("  added:", added[:10]); print("  removed:", removed[:10])
for h in sorted(changed)[:20]:
    print("  CHANGED:", h, "| old:", os_[h][:4], "| new:", ns[h][:4])
for pat in ['Ming Exceed', 'ChiTu', 'Suzhou', 'Cerberus']:
    hits = [p for p in alt_new if re.search(pat, p.get('title',''), re.I)]
    print(f"  alt '{pat}': {len(hits)} -> {[(p['title'], sum(1 for v in p['variants'] if v['available']), len(p['variants'])) for p in hits]}")
# Stirling specifics: Eggnog + BF2026 balms
st = []
for i in (1, 2, 3, 4): st += load(NEW + f"st_p{i}.json")
egg = [p for p in st if 'eggnog' in p['title'].lower()]
print("  Stirling Eggnog:", [(p['title'], sum(1 for v in p['variants'] if v['available']), len(p['variants']), sorted(set(v['price'] for v in p['variants']))) for p in egg])
bf = [p for p in st if 'balm' in p['title'].lower() and p.get('created_at','') >= '2026-11-01']
print("  Stirling balms created>=2026-11-01:", [(p['title'], p['created_at'], sum(1 for v in p['variants'] if v['available'])) for p in bf])
# Leviathan EdT price
bm = load(NEW + "bm_products.json")
lev = [p for p in bm if 'leviathan' in p['title'].lower() and 'eau' in p['title'].lower()]
print("  B&M Leviathan EdT:", [(p['title'], sorted(set(v['price'] for v in p['variants']))) for p in lev])
