#!/usr/bin/env python3
"""Watch diff: this run's feeds vs 05:06 (c1369) / 07:06 (c1372) baselines."""
import json, glob, re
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
NEW = "/home/hatch/workspace/sotd/knowledge/work/c1377_titanium_replay_2027-01-01/watches/"
OLD = "/home/hatch/workspace/sotd/knowledge/work/c1375_titanium_2027-01-01/watches/"
for label, fn in [("B&M", "bm_products.json"), ("CL", "cl_products.json"),
                  ("WWBW", "wwbw_products.json"), ("Urkunet", "urkunet_products.json"),
                  ("Arno", "arno_products.json"), ("TRC TwoFace", "trc_twoface.json")]:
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
flips = [h for h in nh if h in oh and (any(v.get("available") for v in nh[h].get("variants", [])) != any(v.get("available") for v in oh[h].get("variants", [])))]
print("  availability flips:", [(oh[h]["title"], any(v.get("available") for v in oh[h].get("variants", [])), any(v.get("available") for v in nh[h].get("variants", []))) for h in flips][:10])
bm_n = by_handle(load(NEW + "bm_products.json"))
for key in ["seville", "fougere-gothique", "bay-rum", "leviathan", "spice", "cheshire", "waves"]:
    hits = [p for h, p in bm_n.items() if key in h]
    for p in hits[:2]:
        print(f"B&M {p['title']!r}: qty {qty(p)} avail {[v.get('available') for v in p.get('variants', [])]} price {price(p)}")
bm_lev = [p for h, p in bm_n.items() if "leviathan" in h and "toilette" in h]
print("Leviathan EdT:", [(p["title"], price(p)) for p in bm_lev])
alt_n = load(NEW + "oumo_alt_p*.json"); alt_o = load(OLD + "oumo_alt_p*.json")
print(f"Oumo alt: {len(alt_o)} -> {len(alt_n)}")
nh, oh = by_handle(alt_n), by_handle(alt_o)
print("  added:", [nh[h]["title"] for h in nh if h not in oh][:8])
print("  removed:", [oh[h]["title"] for h in oh if h not in nh][:8])
cerb = [h for h in nh if "cerberus" in h.lower()]
print("  Cerberus listings:", len(cerb))
suz = [(nh[h]["title"], nh[h].get("published_at")) for h in nh if "suzhou" in h.lower()]
print("  Suzhou Garden listings:", suz)
nums = sorted(int(re.search(r"#(\d+)", t).group(1)) for t, _ in suz if re.search(r"#(\d+)", t))
print("  Suzhou numbers present:", nums, "| missing 1-24:", [i for i in range(1, 25) if i not in nums])
print("  ChiTu listings:", [nh[h]["title"] for h in nh if "chitu" in h.lower()])
print("  Dynasty Shang&Zhou present:", [nh[h]["title"] for h in nh if "shang" in h.lower() and "zhou" in h.lower()])
print("  Exceed-7 present:", any("exceed-7" in h.lower() for h in nh))
print("  TWOFACE products:", len([h for h in nh if "twoface" in h.lower() or "two-face" in h.lower()]))
print("  Elixir-2 present (word boundary):", [nh[h]["title"] for h in nh if re.search(r"elixir-2(\b|$)", h.lower())])
print("  Smoking Monster products:", [nh[h]["title"] for h in nh if "smoking" in h.lower() or "montami" in h.lower()])
arno_n = by_handle(load(NEW + "arno_products.json"))
print("Arno Scarab listings:", [arno_n[h]["title"] for h in arno_n if "scarab" in h.lower()])
print("Arno Titan.VIP listings:", [(arno_n[h]["title"], arno_n[h].get("created_at")) for h in arno_n if "titan" in arno_n[h].get("vendor","").lower()])
st_n_h = by_handle(st_n)
print("Stirling Eggnog listings:", [(st_n_h[h]["title"], price(st_n_h[h])) for h in st_n_h if "eggnog" in h.lower()])
print("Stirling Yue EdT avail:", [(st_n_h[h]["title"], [v.get("available") for v in st_n_h[h].get("variants", [])]) for h in st_n_h if "yue" in h.lower() and "toilette" in h.lower()])
print("Stirling Executive Man Body Butter avail:", [(st_n_h[h]["title"], [v.get("available") for v in st_n_h[h].get("variants", [])]) for h in st_n_h if "executive-man" in h.lower() and "body-butter" in h.lower()])
print("TRC TwoFace count new:", len(load(NEW + "trc_twoface.json")), "| old:", len(load(OLD + "trc_twoface.json")))
print("TRC SM products.json:", len(load(NEW + "trc_sm.json")))
