#!/usr/bin/env python3
"""(1367) ARNO feed vendor audit + HAGS listing + SM prices."""
import json, re
from collections import Counter
W = "/home/hatch/workspace/sotd/knowledge/work/c1369_hags_arno_audit_2027-01-01/watches/"
ps = json.load(open(W + "arno_products.json"))["products"]
print(f"ARNO products: {len(ps)}")
print("vendors:", Counter(p.get("vendor") for p in ps))
print("product_types:", Counter(p.get("product_type") for p in ps))
# Non-ARNO brand mentions in titles
for kw in ["hags", "smoking", "twoface", "two-face", "montami", "oumo", "griffith", "razor company"]:
    hits = [p for p in ps if kw in p["title"].lower() or kw in p.get("handle","").lower()]
    print(f"\n== {kw}: {len(hits)}")
    for p in hits:
        vs = p.get("variants", [])
        print(f"   {p['title']!r} handle={p['handle']} created={p.get('created_at')} published={p.get('published_at')} price={vs[0].get('price') if vs else None} avail={[v.get('available') for v in vs]} vendor={p.get('vendor')}")
# All SM soap listings with prices (1366)
sm = [p for p in ps if "smoking-monster" in p["handle"]]
print(f"\n== smoking-monster handles live: {len(sm)}")
for p in sm:
    vs = p.get("variants", [])
    print(f"   {p['title']!r} price={[v.get('price') for v in vs]} avail={[v.get('available') for v in vs]} created={p.get('created_at')} updated={p.get('updated_at')}")
# Any title NOT containing arno/oumo/smoking/hags/twoface? Scan for other brand words
other = [p for p in ps if not re.search(r"arno|oumo|smoking|hags|twoface|two-face", p["title"], re.I)]
print(f"\n== titles with no arno/oumo/smoking/hags/twoface: {len(other)}")
for p in other[:40]:
    print(f"   {p['title']!r} handle={p['handle']}")
