import json, glob, re, html

def load(pattern):
    prods = []
    for f in sorted(glob.glob(pattern)):
        with open(f) as fh:
            d = json.load(fh)
        prods.extend(d.get('products', []))
    return prods

dec29 = load('work/c1229_oumo_handles_2026-12-29/oumo_products_p*.json')
for pat in ['Inscribed', 'ChiTu', 'Seal Edition', 'Pigsy']:
    hits = [p for p in dec29 if re.search(pat, p.get('title','') or '', re.I) or re.search(pat, p.get('body_html','') or '', re.I)]
    print(f"== /{pat}/ : {len(hits)} ==")
    for p in sorted(hits, key=lambda x: x.get('created_at','')):
        print(f"- {p['title']!r} | created={p.get('created_at')} published={p.get('published_at')} | price={sorted({v.get('price') for v in p.get('variants',[])})} | tags={p.get('tags')}")

# Full ChiTu body
for p in dec29:
    if 'ChiTu' in p.get('title',''):
        body = re.sub(r'<[^>]+>', ' ', p.get('body_html') or '')
        body = html.unescape(re.sub(r'\s+', ' ', body)).strip()
        print("\n### FULL BODY:", p['title'])
        print(body)
        print("options:", [(o['name'], o.get('values')) for o in p.get('options',[])])
        for v in p.get('variants', []):
            print("  variant:", v.get('title'), "| price:", v.get('price'), "| avail:", v.get('available'))
        break
