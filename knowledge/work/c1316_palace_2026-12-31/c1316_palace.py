import json, re
d = json.load(open("watches/arno_products.json"))
prods = d["products"]
print("total products:", len(prods))
pal = [p for p in prods if "palace" in p["title"].lower()]
print("palace-title products:", len(pal))
for p in pal:
    vs = p["variants"]
    avail = sum(1 for v in vs if v.get("available"))
    print(f"- {p['title']!r} handle={p['handle']} created={p['created_at']} published={p['published_at']} variants={len(vs)} avail={avail} price_range=${min(v['price'] for v in vs)}-${max(v['price'] for v in vs)}")
    body = (p.get("body_html") or "").replace("\n"," ")
    print(f"  body: {body[:600]}")
    print(f"  tags: {p.get('tags')}")
    print(f"  images: {len(p.get('images',[]))}")
