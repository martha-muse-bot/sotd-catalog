import json, glob
D = '/home/hatch/workspace/goals/sotd-canonical-product-catalog/hidden_files/watch-snapshots'
def load(pat):
    out = []
    for f in sorted(glob.glob(f"{D}/{pat}")):
        out += json.load(open(f))["products"]
    return out
def avail(p):
    return any(v.get("available") for v in p.get("variants", []))
def by_handle(ps, h):
    for p in ps:
        if p.get("handle") == h:
            return p
    return None
bm = load("barristerandmann_products_2026-11-21cv.json")
print("B&M total:", len(bm))
# (220) FG + LGC hand & body
for h in ["fougere-gothique-hand-body-soap", "lavender-..."]:
    pass
for p in bm:
    if "hand-body-soap" in p.get("handle","") and ("fougere" in p["handle"] or "lavender" in p["handle"] or "le-grand-chypre" in p["handle"]):
        print("HB:", p["handle"], "| avail:", avail(p))
# (235) LAV set
for h in ["lavanille-aftershave-balm", "lavanille-eau-de-toilette-50-ml", "lavanille-hand-body-soap", "lavanille-shaving-soap", "lavanille-aftershave-splash"]:
    p = by_handle(bm, h)
    print("LAV", h, "->", "ABSENT" if p is None else ("avail" if avail(p) else "SOLD OUT"))
# (239) FG splash + FMM HB
for h in ["fougere-gothique-aftershave-splash", "figarose-hand-body-soap", "fougere-mousse-hand-body-soap"]:
    p = by_handle(bm, h)
    print(h, "->", "ABSENT" if p is None else ("avail" if avail(p) else "SOLD OUT"))
# (259) LAV HB True count across all B&M snapshots
true_count = 0; total = 0
for f in sorted(glob.glob(f"{D}/barristerandmann_products_*.json")):
    d = json.load(open(f))
    total += 1
    for p in d["products"]:
        if p.get("handle") == "lavanille-hand-body-soap" and avail(p):
            true_count += 1
print("LAV HB True in", true_count, "of", total, "B&M snapshots")
# (152) deodorant / lip balm handles in B&M
hits = [p["handle"] for p in bm if "deodorant" in p["handle"] or "lip-balm" in p["handle"] or "lip balm" in p.get("title","").lower()]
print("B&M deo/lip-balm handles:", hits if hits else "zero")
# (274) Merkur 46C in Maggard cv
mg = load("maggardrazors_products_2026-11-21cv_p*.json")
print("Maggard total:", len(mg))
hits46 = [p["handle"] for p in mg if "46c" in p["handle"].lower() or "46-c" in p["handle"].lower()]
print("Merkur 46c handles:", hits46 if hits46 else "zero")
# HoM K2 live check in cv snapshot (handle-trap note)
hom = load("houseofmammoth_products_2026-11-21cv.json")
for p in hom:
    if "kryptonite" in p.get("title","").lower():
        print("HoM cv:", repr(p["title"]), "| handle:", p["handle"], "| avail:", avail(p), "| published:", p.get("published_at"))
