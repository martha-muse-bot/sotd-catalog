import json, glob, re, html

def load(pattern):
    prods = []
    for f in sorted(glob.glob(pattern)):
        with open(f) as fh:
            d = json.load(fh)
        prods.extend(d.get('products', []))
    return prods

dec29 = load('work/c1229_oumo_handles_2026-12-29/oumo_products_p*.json')
print(f"Dec29 feed: {len(dec29)} products")

# 1. Ming Exceed bodies + options
for p in dec29:
    if 'Ming Exceed' in p.get('title',''):
        print("\n### ", p['title'])
        print("vendor:", p.get('vendor'), "| type:", p.get('product_type'), "| tags:", p.get('tags'))
        print("options:", [(o['name'], o.get('values')) for o in p.get('options',[])])
        for v in p.get('variants', []):
            print("  variant:", v.get('title'), "| price:", v.get('price'), "| avail:", v.get('available'), "| sku:", v.get('sku'))
        body = re.sub(r'<[^>]+>', ' ', p.get('body_html') or '')
        body = html.unescape(re.sub(r'\s+', ' ', body)).strip()
        print("body:", body[:1500])

# 2. Master Edition census
me = [p for p in dec29 if 'Master Edition' in p.get('title','')]
print(f"\n== 'Master Edition' titles: {len(me)} ==")
for p in sorted(me, key=lambda x: x.get('created_at','')):
    print(f"- {p['title']!r} | created={p.get('created_at')} published={p.get('published_at')} | price={sorted({v.get('price') for v in p.get('variants',[])})} | tags={p.get('tags')}")

# 3. HorseExceed tag census
he = [p for p in dec29 if any('HorseExceed' in t for t in (p.get('tags') or []))]
print(f"\n== 'HorseExceed' tag: {len(he)} ==")
for p in he:
    print(f"- {p['title']!r} | tags={p.get('tags')}")

# 4. Exceed shape roster summary (title pattern counts)
import collections
pat = re.compile(r'Exceed-[\u58f9\u8d30\u53c1\u8086\u4f0d\u9646\u67d2\u7396\u4e5d]|Exceed-\d|Exceed-1\b', re.I)
print("\n== Exceed-number roster (by Chinese numeral in title) ==")
c = collections.Counter()
for p in dec29:
    m = re.search(r'Exceed-([\u58f9\u8d30\u53c1\u8086\u4f0d\u9646\u67d2\u7396\u4e5d]|\d)', p.get('title',''))
    if m: c[m.group(1)] += 1
print(dict(c))
