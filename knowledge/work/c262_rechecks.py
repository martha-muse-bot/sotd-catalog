import json, glob
D = "/home/hatch/workspace/goals/sotd-canonical-product-catalog/hidden_files/watch-snapshots"
def load(pat):
    out = []
    for f in sorted(glob.glob(f"{D}/{pat}")):
        out += json.load(open(f))["products"]
    return out
def avail(p): return any(v.get("available") for v in p.get("variants", []))
def by_handle(ps, h):
    for p in ps:
        if p["handle"] == h: return p
    return None
bm = load("barristerandmann_products_2026-11-21cx.json")
mg = load("maggardrazors_products_2026-11-21cx_p*.json")
hom = load("houseofmammoth_products_2026-11-21cx.json")
# (220) FG + LGC Hand & Body
for h in ["hand-body-soap-fougere-gothique", "hand-body-soap-le-grand-chypre"]:
    p = by_handle(bm, h)
    print("(220)", h, "->", ("avail" if p and avail(p) else "SOLD OUT" if p else "ABSENT"))
# (235) Lavanille set
for h in ["lavanille-tallow-shaving-soap-essential-oil-fragrance-oil", "lavanille-aftershave",
          "lavanille-after-shave-balm", "lavanille-eau-de-toilette-50-ml", "hand-body-soap-lavanille",
          "lavanille-shaving-soap-sample"]:
    p = by_handle(bm, h)
    print("(235)", h, "->", ("avail" if p and avail(p) else "SOLD OUT" if p else "ABSENT"))
# (239) FG splash + FMM HB
for h in ["fougere-gothique-aftershave", "hand-body-soap-the-full-measure-of-man"]:
    p = by_handle(bm, h)
    print("(239)", h, "->", ("avail" if p and avail(p) else "SOLD OUT" if p else "ABSENT"))
# (259) LAV HB across all snapshots
n = 0; true = 0
for f in sorted(glob.glob(f"{D}/barristerandmann_products_*.json")):
    ps = json.load(open(f))["products"]
    p = by_handle(ps, "hand-body-soap-lavanille")
    if p is not None:
        n += 1
        if avail(p): true += 1
print("(259) LAV HB present in", n, "snapshots, avail True in", true)
# (274) Merkur 46C in Maggard
print("(274) 46c handles in Maggard cx:", [p["handle"] for p in mg if "46c" in p["handle"].lower()])
# (152) deodorant / lip balm handles in B&M
print("(152) deo/lip handles in B&M cx:", [p["handle"] for p in bm if "deodor" in p["handle"] or "lip-balm" in p["handle"] or "lipbalm" in p["handle"]])
# (181) Seaforth in HoM cx
print("(181) seaforth in HoM cx:", [p["handle"] for p in hom if "seaforth" in p["handle"].lower()])
