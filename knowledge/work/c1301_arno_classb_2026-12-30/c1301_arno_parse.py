import json
d = json.load(open('arno_products.json'))
ps = d['products']
print("total products:", len(ps))
print("== knot products (product_type contains knot or title contains Class/Manchuria/SPY/Leader) ==")
for p in ps:
    t = p['title']
    if 'knot' in t.lower() or 'Class' in t or 'Manchuria' in t or 'SPY' in t or 'Leader' in t:
        vs = p['variants']
        av = sum(1 for v in vs if v['available'])
        prices = sorted(set(v['price'] for v in vs))
        print(f"- {t!r} | handle={p['handle']} | created={p['created_at'][:10]} published={p['published_at'][:10]} | type={p['product_type']!r} | variants={len(vs)} avail={av} | prices={prices} | tags={p['tags']}")
print("== all product titles (first 200 chars each) ==")
for p in ps:
    print(f"{p['created_at'][:10]} | {p['title']!r} | avail_variants={sum(1 for v in p['variants'] if v['available'])}/{len(p['variants'])}")
