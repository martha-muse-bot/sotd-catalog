#!/usr/bin/env python3
"""(1381) Pair grid cards (title + From price + handle) with the embedded
products-JSON variant menus in the 2024-10-13 / 2025-01-18 titanium captures.
Also (1382): 2022-04-04 capture — announcement bar, nav links, product menus."""
import json, re
OLD = "/home/hatch/workspace/sotd/knowledge/work/c1377_titanium_replay_2027-01-01/"
def products_json(s):
    m = re.search(r'\{"products":\[', s)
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
def grid_cards(s):
    # each card: link to /products/<handle> then a card title then a From price
    # find all product-link occurrences in order, dedupe preserving order
    links = []
    for m in re.finditer(r'href="/products/([^"]+)"', s):
        h = m.group(1)
        if h not in links: links.append(h)
    # card titles: <a ... class="full-unstyled-link">TITLE</a> near each link; simpler: search
    # 'card-information__text' blocks
    titles = re.findall(r'card-information__text[^>]*>\s*([^<]+?)\s*<', s)
    froms = re.findall(r'From \$([\d.]+) USD', s)
    return links, titles, froms
for f in ["coll_ti_20241013.html", "coll_ti_20250118.html"]:
    s = open(OLD + f, encoding="utf-8", errors="replace").read()
    ps = products_json(s)
    links, titles, froms = grid_cards(s)
    print(f"=== {f}: json_products={len(ps)} grid_links={len(links)} grid_titles={len(titles)} grid_froms={len(froms)} ===")
    print("  handles:", links)
    print("  titles:", titles)
    print("  froms:", froms)
    for k, p in enumerate(ps):
        vs = p.get("variants", [])
        handle = links[k] if k < len(links) else "?"
        title = titles[k] if k < len(titles) else "?"
        frm = froms[k] if k < len(froms) else "?"
        print(f"\n[{k+1}] grid title={title!r} handle={handle} grid_From=${frm} vendor={p.get('vendor')!r}")
        # group variants by price
        byprice = {}
        for v in vs:
            byprice.setdefault(v["price"]/100, []).append(v.get("public_title"))
        for price in sorted(byprice):
            print(f"    ${price:.2f} x{len(byprice[price])}: {byprice[price]}")
# (1382) 2022 capture
s22 = open(OLD + "coll_ti_20220404.html", encoding="utf-8", errors="replace").read()
ps22 = products_json(s22)
links22, titles22, froms22 = grid_cards(s22)
print(f"\n=== coll_ti_20220404.html: json_products={len(ps22)} grid_links={len(links22)} titles={len(titles22)} froms={len(froms22)} ===")
print("  handles:", links22)
print("  titles:", titles22)
print("  froms:", froms22)
for k, p in enumerate(ps22):
    vs = p.get("variants", [])
    print(f"\n[{k+1}] grid title={titles22[k] if k < len(titles22) else '?'} handle={links22[k] if k < len(links22) else '?'}")
    byprice = {}
    for v in vs:
        byprice.setdefault(v["price"]/100, []).append(v.get("public_title"))
    for price in sorted(byprice):
        print(f"    ${price:.2f} x{len(byprice[price])}: {byprice[price]}")
print("\n--- 2022 announcement-bar / engraving mentions ---")
for pat in [r"available at 2022[^<]{0,80}", r"engraving[^<]{0,120}"]:
    for m in re.finditer(pat, s22, re.I):
        print("  ", repr(s22[max(0,m.start()-80):m.start()+160]))
