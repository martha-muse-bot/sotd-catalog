import json, re
d = json.load(open("watches/arno_products.json"))
prods = d["products"]
# all products whose body mentions Palace (any case) or title/handle mentions it
hits = []
for p in prods:
    blob = (p["title"] + " " + p["handle"] + " " + (p.get("body_html") or "")).lower()
    if "palace" in blob:
        hits.append(p)
print("products mentioning palace anywhere:", len(hits))
for p in hits:
    if "palace" not in p["title"].lower():
        print(f"  body-only: {p['title']!r} handle={p['handle']} created={p['created_at']}")
# image filenames for the key products
for p in prods:
    if p["handle"] in ("arno-palace-shaving-brush-7-resin",
                       "arno-palace-2-shaving-brush-7-acrylic-acid",
                       "arno-palace-2-shaving-brush-2-acrylic-acid",
                       "arno-palace-2-shaving-brush-16-resin",
                       "arno-artisan-ironwood-tomahawk-复制",
                       "titanium-color-engraving-palace-lunar-surface-brush-handle-only-handle"):
        print("\n==", p["title"], p["created_at"])
        for im in p.get("images", []):
            print("   img:", im.get("src","")[-110:])
        # full size block
        body = re.sub(r"<[^>]+>", " ", p.get("body_html") or "")
        body = re.sub(r"\s+", " ", body)
        i = body.find("Size")
        print("   size block:", body[max(0,i-40):i+220] if i>=0 else body[:200])
