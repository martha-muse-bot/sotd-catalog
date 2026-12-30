#!/usr/bin/env python3
"""Watch rechecks for the 2026-12-02 ~01:06 learner run (suffix fn).
Reads the fn snapshots in the goal hidden_files/watch-snapshots dir and
prints the standing recheck items. Run: python3 c301_watch_rechecks_fn.py
"""
import json

S = "/home/hatch/workspace/goals/sotd-canonical-product-catalog/hidden_files/watch-snapshots/"

def load(prefix, suffix="fn", pages=None):
    if pages:
        out = []
        for i in range(1, pages + 1):
            out.extend(json.load(open(f"{S}{prefix}_products_2026-12-02{suffix}_p{i}.json"))["products"])
        return out
    return json.load(open(f"{S}{prefix}_products_2026-12-02{suffix}.json"))["products"]

def avail(p):
    return any(v.get("available") for v in p["variants"])

def find(prods, handle):
    for p in prods:
        if p["handle"] == handle:
            return p
    return None

bm = load("barristerandmann"); cl = load("chatillonlux"); bs = load("blackshipgroomingco")
bb = load("battlebrothers"); hom = load("houseofmammoth"); tbs = load("c304_tbs")
na = load("nakedarmor", pages=7); mg = load("maggardrazors", pages=14)

print("== (359) Black Ship endgame ==")
print(f"  products: {len(bs)} avail: {sum(avail(p) for p in bs)} latest created: {max(p['created_at'] for p in bs)}")
print("== (e) CL Parfums wind-down ==")
for p in cl:
    if "To Be Discontinued" in p["title"]:
        print(f"  {p['title']} | avail {avail(p)} | min variant ${min(v['price'] for v in p['variants'])}")
print(f"  CL total: {len(cl)}")
print("== Battle Brothers watches ==")
for p in bb:
    if "Non US" in p["title"]:
        print(f"  {p['handle']} | {p['title']} | avail {avail(p)} | ${min(v['price'] for v in p['variants'])}")
print(f"  BB total: {len(bb)} BattleSisters mentions: {sum(1 for p in bb if 'sister' in (p.get('title','')+p.get('body_html','')).lower())}")
print("== (235)/(239)/(259) B&M ==")
for h in ["hand-body-soap-lavanille", "hand-body-soap-fougere-gothique",
          "hand-body-soap-the-full-measure-of-man", "hand-body-soap-le-grand-chypre"]:
    p = find(bm, h)
    print(f"  {h}: {'avail '+str(avail(p)) if p else 'ABSENT'}")
for p in bm:
    if "lavanille" in p["handle"] or "fougere-gothique" in p["handle"]:
        print(f"  BM {p['handle']} | {p['title']} | avail {avail(p)}")
print("== (303) HoM Sonder ==")
for p in hom:
    if "sonder" in p["handle"]:
        print(f"  {p['handle']} | {p['title']} | avail {avail(p)}")
print(f"  HoM total: {len(hom)} avail: {sum(avail(p) for p in hom)}")
print("== (274) Merkur 46C in Maggard ==")
print("  46C handles:", [p["handle"] for p in mg if "46c" in p["handle"].lower()])
print("  Merkur handles total:", sum(1 for p in mg if "merkur" in p["handle"].lower()))
print("== (181) Seaforth in HoM ==", sum(1 for p in hom if "seaforth" in (p["handle"] + p["title"]).lower()))
print("== (152) deo/lip in B&M ==", [p["handle"] for p in bm if "deodorant" in p["handle"] or "lip-balm" in p["handle"]])
print("== NA Figarose / Samhain ==")
for p in na:
    if "figarose" in (p["handle"] + p["title"]).lower() or ("samhain" in p["handle"] and "splash" in p["handle"]):
        print(f"  NA {p['handle']} | {p['title']} | avail {avail(p)} | ${min(v['price'] for v in p['variants'])}")
print("== (379) TBS mystery gift ==")
for p in tbs:
    if "mystery" in p["handle"]:
        print(f"  {p['handle']} | {p['title']} | avail {avail(p)} | published {p.get('published_at')}")

print("== (396) Maggard MR14 Black Friday kit ==")
for p in mg:
    if "mr14" in p["handle"].lower() or "maggard-razors-mr14" in p["handle"] or p["handle"] == "black-friday-maggard-razors-special-de-shaving-kit":
        print(f"  {p['handle']} | {p['title']} | avail {avail(p)} | published {p.get('published_at')}")
print("== (397) Stirling Scots Pine splash at Maggard ==")
for p in mg:
    if "scots-pine" in p["handle"]:
        print(f"  {p['handle']} | {p['title']} | avail {avail(p)}")
print("== (220) FG/LGC/Muire Wood HB ==")
for h in ["hand-body-soap-fougere-gothique", "hand-body-soap-le-grand-chypre"]:
    p = find(bm, h)
    print(f"  B&M {h}: {'avail '+str(avail(p)) if p else 'ABSENT'}")
print("  Muire Wood HB in HoM:", [p["handle"] for p in hom if "muire" in p["handle"].lower()])
print("== (398) Chiseled Face in Maggard (exit watch) ==", sum(1 for p in mg if "chiseled" in p["handle"].lower()))
print("== (399) Shear Revival Scott Street in Maggard (exit watch) ==", [p["handle"] for p in mg if "scott-street" in p["handle"].lower()])
print("== (404) CF beard balm stick in Maggard ==", [p["handle"] for p in mg if "chiseled" in p["handle"].lower() and "beard" in p["handle"].lower()])
print("== (402)/(403) Gemutlichkeit entries: validator jobs, no store check ==")
print(f"== counts == B&M {len(bm)}/{sum(avail(p) for p in bm)} CL {len(cl)} BS {len(bs)}/{sum(avail(p) for p in bs)} BB {len(bb)} HoM {len(hom)}/{sum(avail(p) for p in hom)} TBS {len(tbs)}/{sum(avail(p) for p in tbs)} NA {len(na)}/{sum(avail(p) for p in na)} Maggard {len(mg)}/{sum(avail(p) for p in mg)}")
print("== B&M bulk updated_at ==", sorted(set(p.get("updated_at", "") for p in bm)))
