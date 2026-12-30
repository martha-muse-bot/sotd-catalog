"""Run 2026-12-20 ~20:06 EST — store watch diff vs 16:06 feeds (c966).
(478) B&M, (756) Stirling, (e) CL Parfums, (844) Eggnog, (849) SB-129,
(846) Scent Descriptions (fetched separately), (840) Northumbria/Lampasas.
Fetches fresh feeds into watches/ then diffs vs c966.
"""
import json, glob, subprocess, os

UA = "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0 Safari/537.36"
W = "watches"
os.makedirs(W, exist_ok=True)

def fetch(url, out):
    r = subprocess.run(["curl", "-sL", "-A", UA, "-o", out, "-w", "%{http_code}", url],
                       capture_output=True, text=True)
    print(f"fetch {url} -> {out} HTTP {r.stdout.strip()}")
    return r.stdout.strip()

fetch("https://www.barristerandmann.com/products.json?limit=250",
      f"{W}/bm_products_2026-12-20_20.json")
fetch("https://chatillonlux.com/products.json?limit=250",
      f"{W}/cl_products_2026-12-20_20.json")
for p in (1, 2, 3, 4):
    fetch(f"https://www.stirlingsoap.com/products.json?limit=250&page={p}",
          f"{W}/st_p{p}_products_2026-12-20_20.json")
fetch("https://www.stirlingsoap.com/pages/scent-descriptions",
      f"{W}/c973_scent_desc.html")

def load(pat):
    prods = []
    for f in sorted(glob.glob(pat)):
        d = json.load(open(f))
        prods.extend(d.get('products', []))
    return {p['handle']: p for p in prods}

def avail(p):
    return any(v.get('available') for v in p.get('variants', []))

def summ(store, old, new):
    o, n = set(old), set(new)
    added, removed = n - o, o - n
    flips = []
    for h in sorted(o & n):
        oa, na = avail(old[h]), avail(new[h])
        if oa != na:
            flips.append((h, old[h]['title'], oa, na))
    print(f"{store}: old {len(old)} new {len(new)}; any-avail "
          f"{sum(avail(p) for p in old.values())}->{sum(avail(p) for p in new.values())}")
    print(f"  added: {sorted(added)}")
    print(f"  removed: {sorted(removed)}")
    for h, t, oa, na in flips:
        print(f"  FLIP {h} ({t}): {oa} -> {na}")
    return flips

OLD = '../c970_figaro_followups_2026-12-20/watches'
NEW = 'watches'
bm_old = load(f'{OLD}/bm_products_2026-12-20_16.json')
bm_new = load(f'{NEW}/bm_products_2026-12-20_20.json')
cl_old = load(f'{OLD}/cl_products_2026-12-20_16.json')
cl_new = load(f'{NEW}/cl_products_2026-12-20_20.json')
st_old = load(f'{OLD}/st_p*_products_2026-12-20_16.json')
st_new = load(f'{NEW}/st_p*_products_2026-12-20_20.json')
print('== (478) B&M ==')
summ('B&M', bm_old, bm_new)
for h in ['ubrique-aftershave-splash', 'barristers-reserve-spice-aftershave-splash', 'seville-aftershave']:
    p = bm_new.get(h)
    print(f"  {h}: {'MISSING' if p is None else (avail(p), [v.get('price') for v in p.get('variants', [])])}")
print('== (e) CL Parfums ==')
summ('CL', cl_old, cl_new)
for h, p in sorted(cl_new.items()):
    tbd = 'To Be Discontinued' in p['title']
    print(f"  {h}: {p['title']} | TBD={tbd} | avail={avail(p)} | price={[v.get('price') for v in p.get('variants', [])]}")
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
    print(f"  {h}: {'MISSING' if p is None else avail(p)}")
print('-- (840) Northumbria/Lampasas --')
for s in ['northumbria', 'lampasas']:
    hits = [h for h in st_new if s in h]
    print(f"  {s}: {hits if hits else 'ABSENT'}")
