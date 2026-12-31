import json, glob, re, html

def load(pattern):
    prods = []
    for f in sorted(glob.glob(pattern)):
        with open(f) as fh:
            d = json.load(fh)
        prods.extend(d.get('products', []))
    return prods

dec29 = load('work/c1229_oumo_handles_2026-12-29/oumo_products_p*.json')
# Horse anywhere: title, tags, body
hits = []
for p in dec29:
    body = p.get('body_html') or ''
    if re.search(r'horse', p.get('title',''), re.I) or any(re.search(r'horse', t, re.I) for t in (p.get('tags') or [])) or re.search(r'Year of the Horse', body, re.I):
        hits.append(p)
print(f"Horse hits: {len(hits)}")
for p in sorted(hits, key=lambda x: x.get('created_at','')):
    body = re.sub(r'<[^>]+>', ' ', p.get('body_html') or '')
    body = html.unescape(re.sub(r'\s+', ' ', body)).strip()
    i = body.lower().find('horse')
    print(f"- {p['title']!r} | created={p.get('created_at')} published={p.get('published_at')} | price={sorted({v.get('price') for v in p.get('variants',[])})} | tags={p.get('tags')}")
    if i >= 0:
        print(f"    ...{body[max(0,i-120):i+400]}...")
