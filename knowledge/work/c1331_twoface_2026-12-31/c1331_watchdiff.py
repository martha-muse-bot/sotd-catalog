#!/usr/bin/env python3
"""Watch diff: this run's feeds vs 09:06 (c1324) baselines."""
import json, glob

def load(pat):
    ps = []
    for f in sorted(glob.glob(pat)):
        ps += json.load(open(f))["products"]
    return ps

def by_handle(ps): return {p["handle"]: p for p in ps}
def price(p):
    vs = p.get("variants", [])
    return vs[0].get("price") if vs else None
def qty(p):
    return sum(v.get("inventory_quantity") or 0 for v in p.get("variants", []))

NEW = "/home/hatch/workspace/sotd/knowledge/work/c1331_twoface_2026-12-31/watches/"
OLD = "/home/hatch/workspace/sotd/knowledge/work/c1324_oumo_knots_2026-12-31/watches/"
for label, fn in [("B&M", "bm_products.json"), ("CL", "cl_products.json"),
                  ("WWBW", "wwbw_products.json"), ("Urkunet", "urkunet_products.json"),
                  ("Arno", "arno_products.json")]:
    n = load(NEW + fn); o = load(OLD + fn)
    nh, oh = by_handle(n), by_handle(o)
    added = [h for h in nh if h not in oh]; removed = [h for h in oh if h not in nh]
    changed = [h for h in nh if h in oh and (price(nh[h]) != price(oh[h]) or nh[h].get("updated_at") != oh[h].get("updated_at"))]
    print(f"{label}: {len(o)} -> {len(n)} | added {len(added)} {added[:5]} | removed {len(removed)} {removed[:5]} | changed {len(changed)}")
    for h in changed[:10]:
        print(f"   ~ {nh[h]['title']!r} price {price(oh[h])} -> {price(nh[h])} updated {oh[h].get('updated_at')} -> {nh[h].get('updated_at')}")

st_n = load(NEW + "st_p*.json"); st_o = load(OLD + "st_p*.json")
print(f"Stirling: {len(st_o)} -> {len(st_n)}")
nh, oh = by_handle(st_n), by_handle(st_o)
print("  added:", [nh[h]["title"] for h in nh if h not in oh][:5])
print("  removed:", [oh[h]["title"] for h in oh if h not in nh][:5])
ch = [h for h in nh if h in oh and price(nh[h]) != price(oh[h])]
print("  price changes:", [(nh[h]["title"], price(oh[h]), price(nh[h])) for h in ch][:10])

bm_n = by_handle(load(NEW + "bm_products.json"))
for key in ["seville", "fougere-gothique", "bay-rum", "leviathan", "spice", "cheshire", "waves"]:
    hits = [p for h, p in bm_n.items() if key in h]
    for p in hits[:2]:
        print(f"B&M {p['title']!r}: qty {qty(p)} avail {[v.get('available') for v in p['variants']]} price {price(p)}")
lev = [p for h, p in bm_n.items() if "leviathan" in h and ("edt" in h or "eau" in p["title"].lower())]
for p in lev: print("Leviathan EdT:", p["title"], price(p))

oumo_n = load(NEW + "oumo_alt_p*.json"); oumo_o = load(OLD + "oumo_alt_p*.json")
print("Oumo alt:", len(oumo_o), "->", len(oumo_n))
nh, oh = by_handle(oumo_n), by_handle(oumo_o)
print("  added:", [nh[h]["title"] for h in nh if h not in oh][:10])
print("  removed:", [oh[h]["title"] for h in oh if h not in nh][:10])
print("  Cerberus listings:", sum(1 for p in oumo_n if "Cerberus" in p["title"]))
print("  Suzhou Garden listings:", [(p["title"], p.get("created_at")) for p in oumo_n if "Suzhou Garden" in p["title"]][:25])
suz = [p["title"] for p in oumo_n if "Suzhou Garden" in p["title"]]
import re
nums = sorted(int(m.group(1)) for t in suz for m in [re.search(r"#(\d+)", t)] if m)
print("  Suzhou numbers present:", nums, "| missing 1-24:", [i for i in range(1, 25) if i not in nums])
print("  ChiTu listings:", [p["title"] for p in oumo_n if "ChiTu" in p["title"]])
print("  Dynasty Shang&Zhou 灵宝大法师 present:", any("灵宝大法师" in p["title"] for p in oumo_n))
print("  Exceed-7 present:", any("Exceed-7" in p["title"] or "Exceed 7" in p["title"] for p in oumo_n))
print("  TWOFACE products:", sum(1 for p in oumo_n if "twoface" in p["title"].lower() or "twoface" in p.get("handle","").lower()))
arno_n = load(NEW + "arno_products.json")
print("Arno Scarab listings:", [p["title"] for p in arno_n if "scarab" in p["title"].lower()])
st_eggnog = [p for p in st_n if "eggnog" in p["title"].lower()]
print("Stirling Eggnog listings:", [(p["title"], price(p)) for p in st_eggnog])
bf = [p for p in st_n if p.get("created_at", "") >= "2026-11-16" and "balm" in p["title"].lower()]
print("Stirling balms created >= Nov 16:", len(bf), [(p["title"], price(p)) for p in bf[:12]])
