#!/usr/bin/env python3
"""(c4-narrow-299) run rechecks + notes mining. Run 2026-11-21 ~17:06 CST.
Reads the cy watch snapshots (B&M, HoM, Maggard) + dataset census.
Usage: c297_rechecks.py <suffix>   (suffix cz; snapshots must exist)
"""
import json, glob, sys, os

D = "/home/hatch/workspace/goals/sotd-canonical-product-catalog/hidden_files/watch-snapshots"
SOTD = "/home/hatch/workspace/sotd/"
suf = sys.argv[1] if len(sys.argv) > 1 else "cz"
date = "2026-11-21"

def load(store, pages=None):
    out = []
    if pages is None:
        with open(os.path.join(D, f"{store}_products_{date}{suf}.json")) as f:
            out = json.load(f)["products"]
    else:
        for p in pages:
            with open(os.path.join(D, f"{store}_products_{date}{suf}_p{p}.json")) as f:
                out.extend(json.load(f)["products"])
    return out

def avail(p):
    return any(v.get("available") for v in p.get("variants", []))

def by_handle(prods, h):
    for p in prods:
        if p["handle"] == h:
            return p
    return None

bm = load("barristerandmann")
hom = load("houseofmammoth")
mg = load("maggardrazors", range(1, 15))
print("B&M products:", len(bm), "| HoM:", len(hom), "| Maggard:", len(mg))

print("\n== (220) FG + LGC Hand & Body ==")
for h in ("hand-body-soap-fougere-gothique", "hand-body-soap-lavender-...-cologne"):
    pass
for p in bm:
    if "hand-body" in p["handle"] and ("fougere" in p["handle"] or "le-grand-chypre" in p["handle"]):
        print(" ", p["handle"], "avail" if avail(p) else "SOLD OUT")
print("== (239) FG splash / FMM HB ==")
for h in ("fougere-gothique-aftershave-splash", "hand-body-soap-the-full-measure-of-man"):
    p = by_handle(bm, h)
    print(" ", h, "->", ("avail" if avail(p) else "SOLD OUT") if p else "HANDLE MISSING")
print("== (235)/(259) Lavanille ==")
for h in ("lavanille-tallow-shaving-soap-essential-oil-fragrance-oil", "lavanille-aftershave",
          "lavanille-aftershave-balm", "hand-body-soap-lavanille"):
    p = by_handle(bm, h)
    print(" ", h, "->", ("avail" if avail(p) else "SOLD OUT") if p else "HANDLE MISSING")
print("LAV EdT handle search:", [p["handle"] for p in bm if "lavanille" in p["handle"] and ("edt" in p["handle"] or "parfum" in p["handle"] or "eau" in p["handle"])])

print("\n== (181) Seaforth in HoM ==")
print(" 'seaforth' hits:", sum(1 for p in hom if "seaforth" in (p["title"] + p["handle"]).lower()))
print("== (152) deo/lip handles in B&M ==")
print(" deodorant/lip-balm handles:", [p["handle"] for p in bm if "deodorant" in p["handle"] or "lip-balm" in p["handle"] or "lip balm" in p["title"].lower()])
print("== (274) Merkur 46C in Maggard ==")
print(" 46c handles:", [p["handle"] for p in mg if "46c" in p["handle"]])

print("\n== dataset census (full corpus) ==")
rows = 0
maxd = ""
relic_field = 0
norse = 0
for fn in sorted(glob.glob(SOTD + "sotd_20*_full.json")):
    data = json.load(open(fn))
    rows += len(data)
    for r in data:
        if r.get("thread_date", "") > maxd:
            maxd = r.get("thread_date", "")
        for f in ("soap", "aftershave", "razor", "blade", "brush", "fragrance", "other"):
            v = str(r.get(f) or "").lower()
            if "relic" in v:
                relic_field += 1
            if "norse viking" in v:
                norse += 1
print("rows:", rows, "| max thread_date:", maxd)
print("(228) 'relic' field hits:", relic_field, "| 'norse viking' field hits:", norse)

print("\n== notes mining slice >= 2026-11-20 ==")
pats = ["formerly", "used to be", "rebrand", "now called", "aka", "same as",
        "bought out", "closed", "discontinued", "renamed", "new name", "shut down",
        "out of business", "no longer"]
hits = 0
nrows = 0
for fn in sorted(glob.glob(SOTD + "sotd_20*_full.json")):
    data = json.load(open(fn))
    for r in data:
        if (r.get("thread_date") or "") >= "2026-11-20":
            nrows += 1
            note = (r.get("notes") or "").lower()
            if any(p in note for p in pats):
                hits += 1
                print(" ", r.get("thread_date"), r.get("author"), "|", (r.get("notes") or "")[:200].replace("\n", " "))
print("slice rows:", nrows, "| pattern hits:", hits)
