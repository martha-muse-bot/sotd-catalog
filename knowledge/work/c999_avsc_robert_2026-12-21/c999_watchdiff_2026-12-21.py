"""Run 2026-12-21 ~18:06 EST — store watch diff vs 2026-12-21 08:06 feeds (c992).
(990)/(991) Figaro/SUPER NOVA maker — trademark route; (978) Figaró scent split;
(478) B&M, (756) Stirling, (e) CL Parfums, (844) Eggnog, (849) SB-129,
(846) Scent Descriptions, (919) 5.11, (925) 75th (La Barberia canonical URLs),
(840) Northumbria/Lampasas.
"""
import json, glob, re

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

OLD = "../c998_avsc_wayback_2026-12-21/watches"
NEW = 'watches'
bm_old = load(f'{OLD}/bm_products_2026-12-21_16.json')
bm_new = load(f'{NEW}/bm_products_2026-12-21_18.json')
cl_old = load(f'{OLD}/cl_products_2026-12-21_16.json')
cl_new = load(f'{NEW}/cl_products_2026-12-21_18.json')
st_old = load(f'{OLD}/st*_products_2026-12-21_16.json')
st_new = load(f'{NEW}/st*_products_2026-12-21_18.json')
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
    print(f"  {h}: {'MISSING' if p is None else (avail(p), [v.get('price') for v in p.get('variants', [])])}")
print('-- (840) Northumbria / Lampasas --')
for h in ['northumbria-shave-soap', 'lampasas-shave-soap']:
    print(f"  {h}: {'PRESENT' if h in st_new else 'ABSENT'}")
print('-- Stirling discontinued-tagged --')
disc = sorted(h for h, p in st_new.items() if 'discontinued' in ' '.join(p.get('tags', [])).lower())
print(f"  tag 'discontinued': {len(disc)} {disc}")
print('== (846) Scent Descriptions ==')
def visible(path):
    html = open(path, encoding='utf-8', errors='ignore').read()
    txt = re.sub(r'<script.*?</script>|<style.*?</style>', ' ', html, flags=re.S)
    txt = re.sub(r'<[^>]+>', ' ', txt)
    txt = re.sub(r'\s+', ' ', txt).strip()
    return txt
old_txt = visible(f'{OLD}/scent_desc.html')
new_txt = visible(f'{NEW}/scent_desc.html')
print(f"  old visible {len(old_txt)} chars; new visible {len(new_txt)} chars; identical={old_txt == new_txt}")
print('== (919) 5.11 / (925) 75th (La Barberia) ==')
def stock(path):
    html = open(path, encoding='utf-8', errors='ignore').read()
    m = re.search(r'"availability"\s*:\s*"([^"]+)"', html)
    m2 = re.search(r'itemprop="availability"[^>]*href="[^"]*/(InStock|OutOfStock)"', html)
    upd = re.search(r'"date_upd[^>]*?(\d{4}-\d{2}-\d{2})', html)
    return (m.group(1) if m else (m2.group(1) if m2 else 'UNKNOWN'),
            upd.group(1) if upd else 'UNKNOWN')
for label, f in [('5.11 soap', 'tfs511_soap.html'), ('5.11 AS', 'tfs511_as.html'),
                 ('75th soap', 'tfs75_soap.html'), ('75th AS', 'tfs75_as.html')]:
    print(f"  {label}: old={stock(f'{OLD}/{f}')} new={stock(f'{NEW}/{f}')}")
print('== (961) Gatsby ==')
import hashlib
def h(p):
    return hashlib.sha256(open(p,'rb').read()).hexdigest()[:12]
try:
    print(f"  old={h(f'{OLD}/gatsby_sg_shaving_2026-12-21_16.html')} new={h(f'{NEW}/gatsby_sg_shaving_2026-12-21_18.html')} identical={open(f'{OLD}/gatsby_sg_shaving_2026-12-21_16.html','rb').read()==open(f'{NEW}/gatsby_sg_shaving_2026-12-21_18.html','rb').read()}")
except Exception as e:
    print('  gatsby compare error:', e)
