#!/usr/bin/env python3
"""(1252) Coin Number hunt + (1251) Cerberus piece-number watch, run 2026-12-29 ~11:06 CST."""
import json, os, re, html

WD = '/home/hatch/workspace/sotd/knowledge/work/c1252_coin_number_2026-12-29'
OLD = '/home/hatch/workspace/sotd/knowledge/work/c1248_cerberus_2026-12-29'

def load_oumo(d):
    out = {}
    for pg in (1, 2, 3, 4):
        p = os.path.join(d, f'oumo_products_p{pg}.json')
        if os.path.exists(p):
            try:
                out.update({x['handle']: x for x in json.load(open(p)).get('products', [])})
            except Exception as e:
                print('oumo load fail', p, e)
    return out

def clean_body(p):
    body = html.unescape(re.sub('<[^>]+>', ' ', p.get('body_html') or ''))
    return ' '.join(body.split())

n = load_oumo(WD)
o = load_oumo(OLD)
print(f'OUMO: old {len(o)} / new {len(n)}')

# --- 1. "coin" anywhere in the feed ---
print('\n== "coin" hits (case-insensitive, title/body/options/tags/variant titles) ==')
for h, p in sorted(n.items()):
    hay = ' '.join([
        p.get('title', ''),
        clean_body(p),
        ' '.join(p.get('tags', [])),
        ' '.join(opt.get('name', '') + ' ' + ' '.join(opt.get('values', [])) for opt in p.get('options', [])),
        ' '.join(v.get('title', '') for v in p.get('variants', [])),
    ])
    if 'coin' in hay.lower():
        print(f'  {h!r} | {p["title"]!r} | created {p["created_at"]}')
        for m in re.finditer(r'.{0,80}coin.{0,80}', hay, re.I | re.S):
            print('    ...' + ' '.join(m.group(0).split()) + '...')

# --- 2. Which listings carry a "Coin Number" option? ---
print('\n== listings with an option named like "Coin Number" ==')
for h, p in sorted(n.items()):
    for opt in p.get('options', []):
        if 'coin' in opt.get('name', '').lower():
            print(f'  {h!r} | {p["title"]!r} | option {opt["name"]!r} values={opt.get("values")} | created {p["created_at"]}')

# --- 3. All option names feed-wide (to spot other odd option names) ---
print('\n== distinct option names feed-wide ==')
from collections import Counter
c = Counter()
for p in n.values():
    for opt in p.get('options', []):
        c[opt.get('name', '')] += 1
for name, cnt in c.most_common():
    print(f'  {name!r}: {cnt}')

# --- 4. Cerberus listings: piece numbers + sold variants (1251) ---
print('\n== Cerberus listings ==')
cerb = {h: p for h, p in n.items() if 'cerberus' in h.lower() or 'cerberus' in p['title'].lower()}
print(f'  count: {len(cerb)}')
for h, p in sorted(cerb.items()):
    nums = sorted(set(v.get('option3') for v in p['variants'] if v.get('option3')))
    unavail = [(v.get('title'), v.get('price')) for v in p['variants'] if not v.get('available')]
    print(f'  {h!r} | {p["title"]!r} | created {p["created_at"]} | coin-number values={nums} | unavailable variants={unavail}')
print('\n== Cerberus vs 09:06 baseline (1251) ==')
old_cerb = {h: p for h, p in o.items() if 'cerberus' in h.lower() or 'cerberus' in p['title'].lower()}
print(f'  old count {len(old_cerb)} / new count {len(cerb)}')
for h in sorted(set(old_cerb) - set(cerb)):
    print(f'  DELISTED: {h!r} | {old_cerb[h]["title"]!r}')
for h in sorted(set(cerb) - set(old_cerb)):
    print(f'  ADDED: {h!r} | {cerb[h]["title"]!r} | created {cerb[h]["created_at"]}')
for h in sorted(set(old_cerb) & set(cerb)):
    ov = {(v['title']): v.get('available') for v in old_cerb[h]['variants']}
    nv = {(v['title']): v.get('available') for v in cerb[h]['variants']}
    for t in sorted(set(ov) | set(nv)):
        if ov.get(t) != nv.get(t):
            print(f'  FLIP {h} :: {t!r}: {ov.get(t)} -> {nv.get(t)}')
    if len(old_cerb[h]['variants']) != len(cerb[h]['variants']):
        print(f'  VARIANT COUNT {h}: {len(old_cerb[h]["variants"])} -> {len(cerb[h]["variants"])}')

# --- 5. Cerberus body copy: does it explain Coin Number? ---
print('\n== Cerberus body copy (first listing) ==')
if cerb:
    h0 = sorted(cerb)[0]
    print(clean_body(cerb[h0])[:3000])

# --- 6. Other Oumo Lab / numbered-piece listings: do any use coin-style options? ---
print('\n== handles with "Number" options (any kind) ==')
for h, p in sorted(n.items()):
    for opt in p.get('options', []):
        if 'number' in opt.get('name', '').lower() and 'coin' not in opt.get('name', '').lower():
            print(f'  {h!r} | {p["title"]!r} | option {opt["name"]!r} values={opt.get("values")}')
