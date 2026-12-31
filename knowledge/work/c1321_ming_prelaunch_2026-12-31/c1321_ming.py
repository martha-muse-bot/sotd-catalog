#!/usr/bin/env python3
"""Run 2026-12-31 ~05:06 — (1319) Five Ming Vessels pre-launch listings:
test listings vs early sales. Uses the saved Dec 29 Oumo feed (c1287)."""
import json, glob
from collections import Counter

prods = []
for f in sorted(glob.glob("/home/hatch/workspace/sotd/knowledge/work/c1287_starry_sky_2026-12-30/oumo_products_p*.json")):
    prods += json.load(open(f))["products"]
print("feed products:", len(prods))

vessels = ["Wusha", "Zhanjiao", "Meiping", "Dougong", "Yuxi"]
ming = [p for p in prods if "ming" in p["title"].lower() or "ming" in p.get("body_html","").lower()]
print("products mentioning Ming:", len(ming))

def vessel_of(p):
    t = p["title"]
    for v in vessels:
        if v.lower() in t.lower():
            return v
    return None

by_vessel = {}
for p in prods:
    v = vessel_of(p)
    if v:
        by_vessel.setdefault(v, []).append(p)
for v in vessels:
    ps = by_vessel.get(v, [])
    print(f"\n== {v}: {len(ps)} products")
    # created_at distribution
    c = Counter(p["created_at"][:10] for p in ps)
    print("  created_at days:", dict(sorted(c.items())))
    pub = Counter(p.get("published_at","")[:10] for p in ps)
    print("  published_at days:", dict(sorted(pub.items())))
    # earliest 5 by created_at
    for p in sorted(ps, key=lambda x: x["created_at"])[:5]:
        vs = p["variants"]
        print(f"  EARLIEST {p['created_at']} pub={p.get('published_at')} | {p['title']} | handle={p['handle']} | variants={len(vs)} prices={sorted(set(v['price'] for v in vs))} avail={sum(1 for v in vs if v['available'])} tags={p.get('tags')}")
    # latest 2
    for p in sorted(ps, key=lambda x: x["created_at"])[-2:]:
        vs = p["variants"]
        print(f"  LATEST   {p['created_at']} pub={p.get('published_at')} | {p['title']} | variants={len(vs)} prices={sorted(set(v['price'] for v in vs))} avail={sum(1 for v in vs if v['available'])}")
    # check whether early (pre-Dec-22) listings differ in variant structure
    early = [p for p in ps if p["created_at"] < "2026-12-22"]
    bulk = [p for p in ps if p["created_at"] >= "2026-12-22"]
    print(f"  pre-Dec22: {len(early)} | Dec22+: {len(bulk)}")
    if early:
        print("  early variant counts:", Counter(len(p["variants"]) for p in early))
        print("  early prices:", Counter(tuple(sorted(set(v["price"] for v in p["variants"]))) for p in early))
        print("  early published_at == created_at date?", Counter(p.get("published_at","")[:10] == p["created_at"][:10] for p in early))
        print("  early avail counts:", Counter(sum(1 for v in p["variants"] if v["available"]) for p in early))
        print("  early updated_at days:", dict(sorted(Counter(p.get("updated_at","")[:10] for p in early).items())))
    print("  bulk variant counts:", Counter(len(p["variants"]) for p in bulk))
    print("  bulk prices:", Counter(tuple(sorted(set(v["price"] for v in p["variants"]))) for p in bulk))
