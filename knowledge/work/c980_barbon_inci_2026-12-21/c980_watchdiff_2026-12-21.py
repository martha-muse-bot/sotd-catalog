"""Run 2026-12-21 ~04:06 EST — store watch diff vs 02:06 feeds (c977).
(478) B&M, (756) Stirling, (e) CL Parfums, (844) Eggnog, (849) SB-129,
(846) Scent Descriptions (fetched separately), (840) Northumbria/Lampasas.
Fetches fresh feeds into watches/ then diffs vs c977.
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
      f"{W}/bm_products_2026-12-21_04.json")
fetch("https://chatillonlux.com/products.json?limit=250",
      f"{W}/cl_products_2026-12-21_04.json")
for p in (1, 2, 3, 4):
    fetch(f"https://www.stirlingsoap.com/products.json?limit=250&page={p}",
          f"{W}/st_p{p}_products_2026-12-21_04.json")
fetch("https://www.stirlingsoap.com/pages/scent-descriptions",
      f"{W}/c980_scent_desc.html")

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

OLD = '../c977_caola_export_2026-12-21/watches'
NEW = 'watches'
bm_old = load(f'{OLD}/bm_products_2026-12-21_02.json')
bm_new = load(f'{NEW}/bm_products_2026-12-21_04.json')
cl_old = load(f'{OLD}/cl_products_2026-12-21_02.json')
cl_new = load(f'{NEW}/cl_products_2026-12-21_04.json')
st_old = load(f'{OLD}/st_p*_products_2026-12-21_02.json')
st_new = load(f'{NEW}/st_p*_products_2026-12-21_04.json')
print("== B&M (478) =="); summ('B&M', bm_old, bm_new)
print("== CL (e) =="); summ('CL', cl_old, cl_new)
print("== Stirling (756) =="); summ('Stirling', st_old, st_new)

def show(store, prods, handles):
    for h in handles:
        p = prods.get(h)
        print(f"  {store} {h}: {'MISSING' if p is None else ('AVAILABLE' if avail(p) else 'sold out')}")

print("== spot checks ==")
show('B&M', bm_new, ['barristers-reserve-spice-aftershave-splash', 'seville-aftershave',
                      'ubrique-aftershave-splash'])
show('Stirling', st_new, ['goron-spice-shave-soap', 'goron-spice-aftershave-splash',
                           'goron-spice-balm', 'goron-spice-eau-de-toilette',
                           'goron-spice-bath-soap', 'northumbria-shave-soap',
                           'lampasas-shave-soap', 'eggnog-aftershave-splash',
                           'eggnog-shave-soap', 'sb-129-eau-de-toilette',
                           'sb-129-shave-soap', 'sb-129-aftershave-splash',
                           'the-fresher-solid-cologne'])
print("== CL TBD titles ==")
for h, p in sorted(cl_new.items()):
    if 'To Be Discontinued' in p['title']:
        print(f"  {h}: {p['title']} avail={avail(p)}")
print("== Stirling discontinued-tag set ==")
tagged = sorted(h for h, p in st_new.items() if '2026 Discontinued Products' in (p.get('tags') or []))
print(f"  {len(tagged)}: {tagged}")
print("== Scent descriptions ==")
import re
for label, path in [('old', f'{OLD}/c974_scent_desc.html'), ('new', f'{NEW}/c980_scent_desc.html')]:
    t = open(path, encoding='utf-8', errors='replace').read()
    m = re.search(r'Last Updated:\s*([0-9/]+)', t)
    print(f"  {label}: {len(t)} chars, stamp={m.group(1) if m else '?'}")
