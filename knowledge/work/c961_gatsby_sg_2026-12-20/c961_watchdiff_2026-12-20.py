"""Run 2026-12-20 ~08:06 EST — store watch diff vs 06:06 feeds (c957).
(830)/(831) Gatsby SG thread (see evidence note); (478) B&M (canonical
barristerandmann.com), (756) Stirling, (e) CL Parfums, (844) Eggnog,
(849) SB-129, (846) Scent Descriptions, (919) 5.11, (925) 75th
(La Barberia canonical URLs), (840) Northumbria/Lampasas restock watch.
"""
import json, glob, re, difflib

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

OLD = '../c957_bm_dns_2026-12-20/watches'
NEW = 'watches'
bm_old = load(f'{OLD}/bm_and_products_2026-12-20_06.json')
bm_new = load(f'{NEW}/bm_products_2026-12-20_08.json')
cl_old = load(f'{OLD}/cl_products_2026-12-20_06.json')
cl_new = load(f'{NEW}/cl_products_2026-12-20_08.json')
st_old = load(f'{OLD}/st*_products_2026-12-20_06.json')
st_new = load(f'{NEW}/st*_products_2026-12-20_08.json')
print('== (478) B&M (canonical barristerandmann.com) ==')
summ('B&M', bm_old, bm_new)
for h in ['ubrique-aftershave-splash', 'barristers-reserve-spice-aftershave-splash', 'seville-aftershave']:
    p = bm_new.get(h)
    print(f"  {h}: {'MISSING' if p is None else (avail(p), [v.get('price') for v in p.get('variants', [])])}")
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
print('-- (844) Eggnog --')
for h in ['eggnog-aftershave-splash', 'eggnog-shave-soap']:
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

print('== (846) Scent Descriptions ==')
new_sd = open(f'{NEW}/scent_desc.html', 'rb').read()
old_sd = open(f'{OLD}/scent_desc.html', 'rb').read()
print(f"  old size {len(old_sd)} new size {len(new_sd)}; byte-identical={old_sd == new_sd}")
if old_sd != new_sd:
    a = old_sd.decode('utf-8', 'replace').splitlines()
    b = new_sd.decode('utf-8', 'replace').splitlines()
    for line in list(difflib.unified_diff(a, b, lineterm=''))[:40]:
        print('   ', line[:300])

print('== (919)/(925) La Barberia ==')
def lb_status(path):
    html = open(path, encoding='utf-8', errors='replace').read()
    m = re.search(r'availability[^>]*?(InStock|OutOfStock)', html)
    upd = re.search(r'date_upd[^0-9]*([0-9-]+)', html)
    return (m.group(1) if m else '?', upd.group(1) if upd else '?')
for name, f in [('5.11 soap', 'tfs511_soap.html'), ('5.11 AS', 'tfs511_as.html'),
                ('75th soap', 'tfs75_soap.html'), ('75th AS', 'tfs75_as.html')]:
    print(f"  {name}: avail={lb_status(f'{NEW}/{f}')} (old: {lb_status(f'{OLD}/tfs511_soap.html' if '511_soap' in f else f'{OLD}/tfs511_as.html' if '511_as' in f else f'{OLD}/tfs75_soap.html' if '75_soap' in f else f'{OLD}/tfs75_as.html')})")
