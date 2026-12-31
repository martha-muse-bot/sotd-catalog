#!/usr/bin/env python3
"""(1269) Warhammer handle-shape family census — maker feed side.

Lists every Oumo feed listing whose title/handle mentions Warhammer:
colourway (title suffix), created_at, availability, price range, knot
options. Also scans for any other 'warhammer' mention (tags/body).
"""
import json, os, re
WD = '/home/hatch/workspace/sotd/knowledge/work/c1270_warhammer_census_2026-12-29'
prods = {}
for pg in (1, 2, 3, 4):
    p = os.path.join(WD, f'oumo_products_p{pg}.json')
    if os.path.exists(p):
        prods.update({x['handle']: x for x in json.load(open(p)).get('products', [])})
print(f'feed total: {len(prods)}')
wh = [p for p in prods.values() if 'warhammer' in (p['title'] + ' ' + p['handle'] + ' ' + ' '.join(p.get('tags', []))).lower()]
print(f'Warhammer listings: {len(wh)}')
rows = []
for p in sorted(wh, key=lambda x: x['created_at']):
    vs = p['variants']
    prices = sorted(set(v['price'] for v in vs))
    av = any(v.get('available') for v in vs)
    opts = [o['name'] for o in p.get('options', [])]
    rows.append((p['created_at'][:10], p['title'], p['handle'], av, prices, opts))
    print(f"{p['created_at'][:10]} | {p['title']!r} | {p['handle']} | avail={av} | prices={prices} | options={opts}")
# distinct colourway tokens: title after 'Warhammer - '
cws = {}
for p in wh:
    m = re.search(r'warhammer\s*[-–]\s*(.+?)\s*-\s*original', p['title'], re.I)
    cw = m.group(1).strip() if m else p['title']
    cws.setdefault(cw, []).append(p['handle'])
print(f'\ndistinct colourway slots: {len(cws)}')
for cw, hs in sorted(cws.items()):
    print(f'  {cw!r}: {len(hs)} listing(s) {hs}')
# any warhammer mention outside titles/handles/tags?
body_hits = []
for p in prods.values():
    if 'warhammer' in (p.get('body_html') or '').lower() and p not in wh:
        body_hits.append(p['handle'])
print(f'\nbody-only Warhammer mentions (not in title/handle/tags): {len(body_hits)} {body_hits[:20]}')
json.dump([{'created': r[0], 'title': r[1], 'handle': r[2], 'avail': r[3], 'prices': r[4], 'options': r[5]} for r in rows],
          open(os.path.join(WD, 'c1270_warhammer_feed.json'), 'w'), indent=1)
