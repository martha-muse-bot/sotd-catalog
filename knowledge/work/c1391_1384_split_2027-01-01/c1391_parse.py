#!/usr/bin/env python3
"""(1384) Parse the 2025-05-18 titanium collection capture: post-split state?
Is the single 84-variant engraving product gone? Are the 6 per-shape engraving
products present? Prices (lunar $250? Van Gogh?)."""
import json, re
def products_json(s):
    m = re.search(r'\{"products":\[', s)
    if not m:
        return None
    i = m.start(); depth = 0; j = i
    while j < len(s):
        c = s[j]
        if c == '{': depth += 1
        elif c == '}':
            depth -= 1
            if depth == 0: j += 1; break
        elif c == '"':
            j += 1
            while j < len(s) and s[j] != '"':
                if s[j] == '\\': j += 1
                j += 1
        j += 1
    return json.loads(s[i:j])["products"]
s = open("coll_ti_20250518.html", encoding="utf-8", errors="replace").read()
ps = products_json(s)
print(f"json_products={len(ps)}")
links = []
for m in re.finditer(r'href="/products/([^"]+)"', s):
    h = m.group(1)
    if h not in links: links.append(h)
titles = re.findall(r'card-information__text[^>]*>\s*([^<]+?)\s*<', s)
froms = re.findall(r'From \$([\d.]+) USD', s)
print("grid_links:", len(links), links)
print("grid_titles:", len(titles), titles)
print("grid_froms:", froms)
for k, p in enumerate(ps):
    vs = p.get("variants", [])
    handle = links[k] if k < len(links) else "?"
    title = titles[k] if k < len(titles) else "?"
    frm = froms[k] if k < len(froms) else "?"
    print(f"\n[{k+1}] title={title!r} handle={handle} grid_From=${frm} variants={len(vs)} vendor={p.get('vendor')!r} created={p.get('created_at')} published={p.get('published_at')}")
    byprice = {}
    for v in vs:
        byprice.setdefault(v["price"]/100, []).append(v.get("public_title"))
    for price in sorted(byprice):
        print(f"    ${price:.2f} x{len(byprice[price])}: {byprice[price][:12]}")
# targeted checks
print("\n--- targeted ---")
print("old single engraving handle present in grid links:",
      "titanium-color-engraving-brush-handle-only-handle" in links)
print("old single engraving handle present anywhere in file:",
      "titanium-color-engraving-brush-handle-only-handle" in s)
print("Van Gogh anywhere:", "Van Gogh" in s, "| van-gogh handle:", "van-gogh" in s.lower())
print("engraving handles in grid:", [h for h in links if "engrav" in h])
