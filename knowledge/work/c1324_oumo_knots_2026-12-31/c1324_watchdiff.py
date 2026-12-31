#!/usr/bin/env python3
"""Watch diff: today's feeds vs 07:06 (c1322) baselines."""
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

NEW = "watches/"
OLD = "/home/hatch/workspace/sotd/knowledge/work/c1322_ming_exceed_2026-12-31/watches/"
for label, pat_new, pat_old in [
    ("B&M", "bm_products.json", "bm_products.json"),
    ("CL", "cl_products.json", "cl_products.json"),
    ("WWBW", "wwbw_products.json", "wwbw_products.json"),
    ("Urkunet", "urkunet_products.json", "urkunet_products.json"),
    ("Arno", "arno_products.json", "arno_products.json"),
]:
    n = load(NEW + pat_new); o = load(OLD + pat_old)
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
lev = [p for h, p in bm_n.items() if "leviathan" in h and "eau" in p["title"].lower() or ("leviathan" in h and "edt" in h)]
for p in lev: print("Leviathan EdT:", p["title"], price(p))

oumo_n = load(NEW + "oumo_alt_p*.json")
print("Oumo alt:", len(oumo_n))
print("  Cerberus listings:", sum(1 for p in oumo_n if "Cerberus" in p["title"]))
print("  Suzhou Garden listings:", sum(1 for p in oumo_n if "Suzhou Garden" in p["title"]))
print("  ChiTu listings:", [p["title"] for p in oumo_n if "ChiTu" in p["title"]])
print("  Dynasty Shang&Zhou 灵宝大法师 present:", any("灵宝大法师" in p["title"] for p in oumo_n))
arno_n = load(NEW + "arno_products.json")
print("Arno Scarab listings:", [p["title"] for p in arno_n if "scarab" in p["title"].lower()])
st_eggnog = [p for p in st_n if "eggnog" in p["title"].lower()]
print("Stirling Eggnog listings:", [(p["title"], price(p)) for p in st_eggnog])
bf = [p for p in st_n if p.get("created_at", "") >= "2026-11-16" and "balm" in p["title"].lower()]
print("Stirling balms created >= Nov 16:", len(bf), [(p["title"], price(p)) for p in bf[:12]])
