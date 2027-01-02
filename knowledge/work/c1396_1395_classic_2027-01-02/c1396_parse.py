#!/usr/bin/env python3
"""(1395) Parse the 2022-04-04 titanium collection capture: per-product images + titles."""
import re, json
h = open("../c1377_titanium_replay_2027-01-01/coll_ti_20220404.html", encoding="utf-8", errors="ignore").read()
# Find the embedded products JSON: look for '"id":7444328513794' context and try to locate the JSON array.
# Shopify collection pages embed a predictive-search / products JSON. Search for a big JSON object containing "products".
# Strategy: find all occurrences of '"id":' with product-like context and dump the surrounding structure via brace matching.
def extract_json_at(s, start):
    depth = 0
    instr = False
    esc = False
    for i in range(start, len(s)):
        c = s[i]
        if instr:
            if esc: esc = False
            elif c == "\\": esc = True
            elif c == '"': instr = False
        else:
            if c == '"': instr = True
            elif c in "{[": depth += 1
            elif c in "}]":
                depth -= 1
                if depth == 0:
                    return s[start:i+1]
    return None
# find '"products":[' occurrences
for m in re.finditer(r'"products"\s*:\s*\[', h):
    blob = extract_json_at(h, m.end()-1)
    if blob:
        try:
            prods = json.loads(blob)
            print("FOUND products array, n =", len(prods))
            for p in prods:
                print(json.dumps({"id": p.get("id"), "title": p.get("title"), "handle": p.get("handle"), "type": p.get("type"), "featured_image": (p.get("featured_image") or p.get("image")), "images": [im.get("src") if isinstance(im, dict) else im for im in (p.get("images") or [])][:6]}, indent=1))
            json.dump(prods, open("coll_ti_20220404_products.json", "w"), indent=1)
        except Exception as e:
            print("parse fail", e)
# also: card grid hrefs/titles/images in order
cards = re.findall(r'href="/products/([^"]+)"[^>]*>\s*\n?\s*([^<]+?)\s*\n?\s*</a>', h)
print("CARDS:", len(cards))
for href, title in cards:
    print(repr(href), "|", title.strip())
