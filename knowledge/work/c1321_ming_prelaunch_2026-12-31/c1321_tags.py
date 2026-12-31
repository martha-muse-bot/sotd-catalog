#!/usr/bin/env python3
"""Tag census on the Dec 29 Oumo feed: '2027.01 Updates' scope; update-wave tags."""
import json, glob
from collections import Counter
prods = []
for f in sorted(glob.glob("/home/hatch/workspace/sotd/knowledge/work/c1287_starry_sky_2026-12-30/oumo_products_p*.json")):
    prods += json.load(open(f))["products"]
tags = Counter()
for p in prods:
    for t in p.get("tags", []):
        tags[t] += 1
print("top tags:", tags.most_common(15))
jan = [p for p in prods if "2027.01 Updates" in p.get("tags", [])]
print("\n2027.01 Updates products:", len(jan))
print("  created:", dict(sorted(Counter(p["created_at"][:10] for p in jan).items())))
print("  published:", dict(sorted(Counter(p.get("published_at","")[:10] for p in jan).items())))
vessels = ["Wusha", "Zhanjiao", "Meiping", "Dougong", "Yuxi"]
def vessel_of(p):
    for v in vessels:
        if v.lower() in p["title"].lower():
            return v
    return None
print("  vessel split:", Counter(vessel_of(p) or "other" for p in jan))
print("  other titles sample:")
for p in jan:
    if not vessel_of(p):
        print("   ", p["created_at"][:10], "|", p["title"])
