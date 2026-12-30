"""Run 2026-12-20 ~02:06 EST — store watch diff vs 2026-12-20 00:06 feeds (c954).
(756) Stirling, (e) CL Parfums. (478) B&M UNCHECKED (empty-reply wall,
see evidence note). Also (849) SB-129, (846) Scent Descriptions not
re-fetched this run (no new trigger); BF2026 bath sell-through table.
"""
import json, glob

def load(pat):
    fs = sorted(glob.glob(pat))
    prods = []
    for f in fs:
        d = json.load(open(f))
        prods.extend(d.get('products', []))
    return {p['handle']: p for p in prods}

def avail(p):
    return any(v.get('available') for v in p.get('variants', []))

def allavail(p):
    vs = p.get('variants', [])
    return bool(vs) and all(v.get('available') for v in vs)

def summ(store, old, new):
    o, n = set(old), set(new)
    added, removed = n - o, o - n
    flips = []
    for h in sorted(o & n):
        oa, na = avail(old[h]), avail(new[h])
        if oa != na:
            flips.append((h, old[h]['title'], oa, na))
    print(f"{store}: old {len(old)} new {len(new)}; any-avail "
          f"{sum(avail(p) for p in old.values())}->{sum(avail(p) for p in new.values())}; "
          f"all-avail {sum(allavail(p) for p in old.values())}->{sum(allavail(p) for p in new.values())}")
    print(f"  added: {sorted(added)}")
    print(f"  removed: {sorted(removed)}")
    for h, t, oa, na in flips:
        print(f"  FLIP {h} ({t}): {oa} -> {na}")
    return flips

OLD = '../c954_lig_pef_2026-12-20/watches'
NEW = 'watches'
cl_old = load(f'{OLD}/cl_products_2026-12-20_00.json')
cl_new = load(f'{NEW}/cl_products_2026-12-20_02.json')
st_old = load(f'{OLD}/st*_products_2026-12-20_00.json')
st_new = load(f'{NEW}/st*_products_2026-12-20_02.json')
print('== (e) CL Parfums ==')
summ('CL', cl_old, cl_new)
for h, p in sorted(cl_new.items()):
    tbd = 'To Be Discontinued' in p['title']
    print(f"  {h}: {p['title']} | TBD={tbd} | avail={avail(p)} | "
          f"price={[v.get('price') for v in p.get('variants', [])]}")
print('== (756) Stirling ==')
summ('Stirling', st_old, st_new)
print('-- Goron Spice five formats --')
for h in ['goron-spice-shave-soap-3oz', 'goron-spice-aftershave-splash-2oz',
          'goron-spice-eau-de-toilette-cologne', 'goron-spice-bath-soap',
          'goron-spice-post-shave-balm']:
    p = st_new.get(h)
    print(f"  {h}: {'MISSING' if p is None else (avail(p), [v.get('price') for v in p.get('variants', [])])}")
print('-- BF2026 bath soaps --')
for s in ['liguria', 'goron-spice', 'yue', 'rejuvenation', 'senescence',
          'verbena', 'peffercorn', 'mellon', 'brutish']:
    h = f'{s}-bath-soap'
    p = st_new.get(h)
    print(f"  {h}: {'MISSING' if p is None else avail(p)}")
print('-- (849) SB-129 --')
for h in ['sb-129-eau-de-toilette', 'sb-129-shave-soap', 'sb-129-aftershave-splash']:
    p = st_new.get(h)
    print(f"  {h}: {'ABSENT (delisted)' if p is None else (avail(p), [v.get('price') for v in p.get('variants', [])], p['title'])}")
print('-- Discontinued tag set --')
disc2026 = sorted(h for h, p in st_new.items() if '2026 Discontinued Products' in p.get('tags', []))
disc_any = sorted(h for h, p in st_new.items() if any('iscontinued' in t.lower() for t in p.get('tags', [])))
print(f"  '2026 Discontinued Products' tag: {len(disc2026)}: {disc2026}")
print(f"  any discontinued-containing tag: {len(disc_any)}: {disc_any}")
print('-- price check: Stirling oil/balm (389 context) --')
for h in ['executive-man-beard-pre-shave-oil', 'executive-man-post-shave-balm',
          'sandalwood-beard-pre-shave-oil', 'sandalwood-post-shave-balm']:
    p = st_new.get(h)
    print(f"  {h}: {'MISSING' if p is None else ([v.get('price') for v in p.get('variants', [])], avail(p))}")
