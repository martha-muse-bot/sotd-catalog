#!/usr/bin/env python3
"""Full body copy of the co-brand handle + the Journey/Conquer soap + one GS soap."""
import json, glob, re, html

ps = []
for f in sorted(glob.glob("/home/hatch/workspace/sotd/knowledge/work/c1331_twoface_2026-12-31/watches/oumo_alt_p*.json")):
    ps += json.load(open(f))["products"]

def clean(b):
    b = re.sub(r"<[^>]+>", " ", b or "")
    b = html.unescape(b)
    b = re.sub(r"\s+", " ", b).strip()
    return b

for h in ["oumo-x-twoface-co-brand-shaving-brush",
          "twoface-handmade-artisan-shaving-soap-悲喜-115g-4oz",
          "twoface-brothers-golden-supreme-series-西沙之夜-100g-3-5oz"]:
    p = next((x for x in ps if x["handle"] == h), None)
    if not p:
        print("MISSING", h); continue
    print("=" * 80)
    print(p["title"], "| vendor:", p.get("vendor"), "| type:", p.get("product_type"))
    print("variants:", [(v.get("title"), v.get("price"), v.get("available")) for v in p.get("variants", [])])
    print("tags:", p.get("tags"))
    print(clean(p.get("body_html")))
    print()
