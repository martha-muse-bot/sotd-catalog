#!/usr/bin/env python3
"""(1229) Oumo handle-list audit remainder: pin Babel Nebula, Jupiter's Surface,
O4 Venus, Passion, Classic, Universe (model vs colorway vs series) + (1228)
Hybrid Fan maker-side check. Uses live 2026-12-29 feed (592) vs saved 2026-12-28
feed (593) + sitemaps + blog atoms."""
import json, re, os, glob

WD = '/home/hatch/workspace/sotd/knowledge/work/c1229_oumo_handles_2026-12-29'
OLD = '/home/hatch/workspace/sotd/knowledge/work/c1212_sparrow_s1_census_2026-12-28'

def load_feed(d):
    prods = []
    for p in sorted(glob.glob(os.path.join(d, 'oumo_products_p*.json'))):
        try:
            prods += json.load(open(p)).get('products', [])
        except Exception as e:
            print('load fail', p, e)
    return prods

new = load_feed(WD)
old = load_feed(OLD)
print(f'NEW feed: {len(new)} products; OLD feed: {len(old)} products')
new_ids = {p['id'] for p in new}
old_ids = {p['id'] for p in old}
gone = [p for p in old if p['id'] not in new_ids]
added = [p for p in new if p['id'] not in old_ids]
print(f'removed since 2026-12-28 21:10: {len(gone)}')
for p in gone:
    print(f"  GONE id={p['id']} handle={p['handle']} title={p['title']!r} created={p.get('created_at')} avail={any(v.get('available') for v in p.get('variants', []))}")
print(f'added since 2026-12-28 21:10: {len(added)}')
for p in added:
    print(f"  NEW id={p['id']} handle={p['handle']} title={p['title']!r} created={p.get('created_at')}")

# Title classification: handle vs knot vs other
def kind(p):
    t = p['title'].lower()
    if 'knot' in t:
        return 'KNOT'
    if 'handle' in t:
        return 'HANDLE'
    if 'brush' in t:
        return 'BRUSH?'
    return 'OTHER'

from collections import Counter
print('title-kind census:', Counter(kind(p) for p in new))

TERMS = ['babel nebula', 'jupiter', 'o4 venus', 'venus', 'passion', 'classic',
         'universe', 'sparrow', 'kirin', 'hybrid fan', 'oumo-classic', 'o4']
for term in TERMS:
    hits = [p for p in new if term in (p['title'] + ' ' + p.get('body_html', '')).lower()
            or term in p['handle']]
    print(f"\n=== '{term}': {len(hits)} feed hits ===")
    for p in hits[:25]:
        body = re.sub(r'<[^>]+>', ' ', p.get('body_html', '') or '')
        body = re.sub(r'\s+', ' ', body).strip()
        m = ''
        idx = body.lower().find(term)
        if idx >= 0:
            m = ' | body: ...' + body[max(0, idx-90):idx+140] + '...'
        print(f"  [{kind(p)}] {p['title']!r} handle={p['handle']} created={p.get('created_at')}{m}")

# Sitemap / atom text searches
for fname in ['sitemap_products_1.xml', 'sitemap_pages_1.xml', 'sitemap_collections_1.xml',
              'sitemap_articles_1.xml', 'carry_says_atom.xml', 'blogs_update-log-1.atom']:
    path = os.path.join(WD, fname)
    if not os.path.exists(path):
        print(f'{fname}: MISSING'); continue
    txt = open(path, encoding='utf-8', errors='replace').read()
    print(f"\n=== {fname} ({len(txt)} bytes) ===")
    for term in ['babel', 'jupiter', 'venus', 'passion', 'classic', 'universe', 'sparrow',
                 'kirin', 'hybrid fan', 'o4']:
        cnt = txt.lower().count(term)
        if cnt:
            # show first context
            idx = txt.lower().find(term)
            ctx = re.sub(r'\s+', ' ', txt[max(0, idx-120):idx+180])
            print(f"  '{term}': {cnt}x | ...{ctx}...")
