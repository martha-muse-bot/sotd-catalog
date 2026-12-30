#!/usr/bin/env python3
"""(1260) standing-watch diff vs c1258 (2026-12-29 13:06 baseline)."""
import json, os
NEW = '/home/hatch/workspace/sotd/knowledge/work/c1260_ac_expansion_2026-12-29'
OLD = '/home/hatch/workspace/sotd/knowledge/work/c1258_cdx_leviathan_sparrow_passion_2026-12-29'

def load(d, f):
    try:
        return {p['handle']: p for p in json.load(open(os.path.join(d, f)))['products']}
    except Exception as e:
        print(f'load fail {f}: {e}'); return {}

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

o, n = load_oumo(OLD), load_oumo(NEW)
print(f'OUMO: old {len(o)} / new {len(n)}')
for h in sorted(set(o) - set(n)):
    print(f'  DELISTED: {h!r} | {o[h]["title"]!r} | created {o[h]["created_at"]}')
for h in sorted(set(n) - set(o)):
    print(f'  ADDED: {h!r} | {n[h]["title"]!r} | created {n[h]["created_at"]}')
flips = 0
for h in sorted(set(o) & set(n)):
    ov, nv = o[h]['variants'][0], n[h]['variants'][0]
    if ov.get('available') != nv.get('available') or ov.get('price') != nv.get('price'):
        print(f'  FLIP {h}: {ov.get("available")}->{nv.get("available")} ${ov.get("price")}->${nv.get("price")} | {o[h]["title"]!r}')
        flips += 1
print(f'  Oumo flips: {flips}')
for h, p in sorted(n.items()):
    t = p['title'].lower()
    if 'st-3' in t or 'st3' in t:
        print(f'  ST-3 {h!r} | {p["title"]!r} | created {p["created_at"]} | avail {[v.get("available") for v in p["variants"]]}')
print('  ST-3 listings: done (none printed = zero)')
for h, p in sorted(n.items()):
    t = p['title'].lower()
    if any(k in t for k in ('epoch', 'elixir', 'zhuque', 'golden tip', 'origin', 'cerberus')):
        print(f'  2026-KNOT/HANDLE {h!r} | {p["title"]!r} | created {p["created_at"]} | avail {p["variants"][0].get("available")} | updated {p["updated_at"]}')

# Urkunet diff (Strix watch 1259 + parts watch 1263)
def load_urk(d):
    try:
        return {p['handle']: p for p in json.load(open(os.path.join(d, 'urkunet_products.json')))['products']}
    except Exception as e:
        print(f'urkunet load fail: {e}'); return {}
uo, un = load_urk(OLD), load_urk(NEW)
print(f'URKUNET: old {len(uo)} / new {len(un)}')
for h in sorted(set(un) - set(uo)):
    print(f'  ADDED: {h!r} | {un[h]["title"]!r} | created {un[h]["created_at"]}')
for h in sorted(set(uo) - set(un)):
    print(f'  REMOVED: {h!r} | {uo[h]["title"]!r}')
for h in sorted(set(uo) & set(un)):
    ov, nv = uo[h]['variants'][0], un[h]['variants'][0]
    if ov.get('available') != nv.get('available') or ov.get('price') != nv.get('price'):
        print(f'  FLIP {h}: {ov.get("available")}->{nv.get("available")} ${ov.get("price")}->${nv.get("price")} | {uo[h]["title"]!r}')

for f in ['bm_products.json', 'cl_products.json', 'wwbw_products.json', 'st_p1.json', 'st_p2.json', 'st_p3.json', 'st_p4.json']:
    oo, nn = load(os.path.join(OLD, 'watches'), f), load(os.path.join(NEW, 'watches'), f)
    print(f'== {f}: old {len(oo)} / new {len(nn)}')
    if not oo or not nn:
        continue
    fl = []
    for h in set(oo) | set(nn):
        if h not in oo:
            fl.append((h, 'ADDED', nn[h]['title']))
        elif h not in nn:
            fl.append((h, 'REMOVED', oo[h]['title']))
        else:
            ov, nv = oo[h]['variants'][0], nn[h]['variants'][0]
            if ov.get('available') != nv.get('available') or ov.get('price') != nv.get('price'):
                fl.append((h, f'{ov.get("available")}->{nv.get("available")} ${ov.get("price")}->${nv.get("price")}', oo[h]['title']))
    print('  flips:', len(fl))
    for x in fl:
        print('   ', x)
    if f == 'bm_products.json':
        av = sum(1 for p in nn.values() if p['variants'][0].get('available'))
        print(f'  B&M available (first-variant): {av}/{len(nn)}')
        print(f'  B&M shared updated_at: {sorted(set(p.get("updated_at") for p in nn.values()))[:2]}')
    if f == 'wwbw_products.json':
        av = [p['title'] for p in nn.values() if p['variants'][0].get('available')]
        print(f'  WWBW available ({len(av)}): {av}')
    if f == 'cl_products.json':
        tbd = [p['title'] for p in nn.values() if 'To Be Discontinued' in p['title']]
        print(f'  CL TBD titles: {tbd}')
    if f.startswith('st_'):
        print(f'  Stirling page total: {len(nn)}')
