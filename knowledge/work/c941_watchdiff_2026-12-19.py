"""Run 2026-12-19 ~05:06 CST — store watch diff vs 03:06 feeds.
(478) B&M, (756) Stirling, (e) CL Parfums. Also (840) Northumbria/Lampasas
absence, (844) Eggnog, (849) SB-129, (858) Fresher tin."""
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

bm_old = load('c931_parfumo_tfs_2026-12-19/watches/bm_products_2026-12-19_03.json')
bm_new = load('c941_watches_2026-12-19/bm_products_2026-12-19_05.json')
cl_old = load('c931_parfumo_tfs_2026-12-19/watches/cl_products_2026-12-19_03.json')
cl_new = load('c941_watches_2026-12-19/cl_products_2026-12-19_05.json')
st_old = load('c931_parfumo_tfs_2026-12-19/watches/st*_products_2026-12-19_03.json')
st_new = load('c941_watches_2026-12-19/st*_products_2026-12-19_05.json')
print('== (478) B&M ==')
summ('B&M', bm_old, bm_new)
for h in ['ubrique-aftershave-splash', 'barristers-reserve-spice-aftershave-splash']:
    p = bm_new.get(h)
    if p:
        print(f"  {h}: avail={avail(p)} price={[v.get('price') for v in p['variants']]}")
print('== (e) CL ==')
summ('CL', cl_old, cl_new)
for h, p in sorted(cl_new.items()):
    if 'To Be Discontinued' in p['title']:
        print(f"  TBD {p['title']}: avail={avail(p)}")
print('== (756) Stirling ==')
summ('Stirling', st_old, st_new)
for s in ['goron-spice', 'liguria', 'peffercorn', 'rejuvenation']:
    hs = [h for h in st_new if h.startswith(s)]
    for h in sorted(hs):
        print(f"  {h}: avail={avail(st_new[h])}")
for h in ['northumbria-eau-de-toilette', 'northumbria-aftershave-splash-2oz',
          'lampasas-aftershave-splash-2oz', 'eggnog-aftershave-splash-2oz',
          'eggnog-shave-soap-3oz', 'sb-129-eau-de-toilette',
          'sb-129-aftershave-splash-2oz', 'sb-129-shave-soap-3oz',
          'the-fresher-solid-cologne']:
    p = st_new.get(h)
    print(f"  {h}: {'ABSENT' if p is None else 'avail=' + str(avail(p))}")
tags = {}
for p in st_new.values():
    for t in p.get('tags', []):
        tags[t] = tags.get(t, 0) + 1
print('  2026 Discontinued Products tag count:', tags.get('2026 Discontinued Products'))
print('  total products:', len(st_new))
