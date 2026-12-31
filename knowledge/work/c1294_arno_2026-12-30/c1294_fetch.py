#!/usr/bin/env python3
"""(1294) ARNO brand thread + standing watches, run 2026-12-30 ~13:06 CST.

Fetches:
- Oumo products.json p1-p4 + Carry Says atom + Update Log atom
- Urkunet products.json via urllib (curl gets empty reply per method note)
- Standing watches: B&M / CL / WWBW / Stirling products.json
Baseline for diffs: c1287 (2026-12-30 ~09:06).
"""
import json, subprocess, os, urllib.request

WD = '/home/hatch/workspace/sotd/knowledge/work/c1294_arno_2026-12-30'
WATCH_DIR = os.path.join(WD, 'watches')
os.makedirs(WATCH_DIR, exist_ok=True)
UA = 'Mozilla/5.0 (X11; Linux x86_64; rv:128.0) Gecko/20100101 Firefox/128.0'

def curl(url, out, extra=None):
    args = ['curl', '-sSL', '--compressed', '--max-time', '90', '-A', UA,
            '-H', 'Referer: https://oumoshavingbrush.com/', '-w', '\n%{http_code}']
    if extra:
        args += extra
    args += [url]
    r = subprocess.run(args, capture_output=True, timeout=120)
    r_stdout = r.stdout.decode('utf-8', 'replace')
    body, _, code = r_stdout.rpartition('\n')
    open(out, 'w').write(body)
    print(f'{os.path.basename(out)}: HTTP {code.strip()} {len(body)} bytes')
    return body, code.strip()

# --- Oumo feed ---
total = 0
for page in (1, 2, 3, 4):
    body, code = curl(f'https://oumoshavingbrush.com/products.json?limit=250&page={page}',
                      os.path.join(WD, f'oumo_products_p{page}.json'))
    try:
        d = json.loads(body); n = len(d.get('products', [])); total += n
        print(f'  page {page}: {n} products')
    except Exception as e:
        print(f'  page {page}: PARSE FAIL {e}')
print(f'OUMO TOTAL: {total} products')

# --- Oumo sitemaps + feeds ---
for name, url in {
    'oumo_sitemap.xml': 'https://oumoshavingbrush.com/sitemap.xml',
    'carry_says_atom.xml': 'https://oumoshavingbrush.com/blogs/carry-says.atom',
    'update_log_atom.xml': 'https://oumoshavingbrush.com/blogs/update-log.atom',
}.items():
    curl(url, os.path.join(WD, name))

# --- Urkunet feed via urllib (curl empty-replies per method note) ---
req = urllib.request.Request('https://urkunetrazor.com/products.json?limit=250',
                             headers={'User-Agent': UA,
                                      'Referer': 'https://urkunetrazor.com/'})
try:
    with urllib.request.urlopen(req, timeout=90) as r:
        body = r.read().decode('utf-8', 'replace')
    open(os.path.join(WD, 'urkunet_products.json'), 'w').write(body)
    d = json.loads(body)
    print(f"urkunet_products.json: {len(d.get('products', []))} products")
    for p in d.get('products', []):
        t = p['title'].lower()
        if any(k in t for k in ('strix', 'night owl', 'ac ')):
            print(f"  STRIX-HIT {p['handle']!r} | {p['title']!r}")
    print('  Strix/AC scan done (none printed = zero)')
except Exception as e:
    print(f'urkunet fetch FAIL: {e}')

# --- Standing watches ---
TARGETS = {
    'bm_products.json': 'https://barristerandmann.com/products.json?limit=250',
    'cl_products.json': 'https://chatillonlux.com/products.json?limit=250',
    'wwbw_products.json': 'https://wildwestbrushworks.com/products.json?limit=250',
    'st_p1.json': 'https://www.stirlingsoap.com/products.json?limit=250&page=1',
    'st_p2.json': 'https://www.stirlingsoap.com/products.json?limit=250&page=2',
    'st_p3.json': 'https://www.stirlingsoap.com/products.json?limit=250&page=3',
    'st_p4.json': 'https://www.stirlingsoap.com/products.json?limit=250&page=4',
}
HDRS = ['-A', 'Mozilla/5.0 (Windows NT 10.0; Win64; x64; rv:133.0) Gecko/20100101 Firefox/133.0',
        '-H', 'Referer: https://www.stirlingsoap.com/']
def fetch_watch(url, out):
    for attempt in (1, 2, 3):
        tmp = out + '.tmp'
        r = subprocess.run(['curl', '-s', '--compressed', '--max-time', '60', '-w', '%{http_code}',
                            *HDRS, url, '-o', tmp], capture_output=True, text=True)
        code = r.stdout.strip()
        try:
            d = json.load(open(tmp)); ok = 'products' in d
        except Exception:
            ok = False
        print(f'{os.path.basename(out)} attempt {attempt}: HTTP {code} json={ok} n={len(d.get("products", [])) if ok else "?"}')
        if code == '200' and ok:
            os.replace(tmp, out); return True
        try:
            os.remove(tmp)
        except FileNotFoundError:
            pass
    print(f'FAILED: {out}'); return False
for name, url in TARGETS.items():
    fetch_watch(url, os.path.join(WATCH_DIR, name))

# --- ARNO feed (new this run) ---
body, code = curl('https://arnoshavingbrush.com/products.json?limit=250',
                  os.path.join(WD, 'arno_products.json'))
try:
    d = json.loads(body); print(f"ARNO TOTAL: {len(d.get('products', []))} products")
    for p in d.get('products', []):
        print(f"  {p['handle']!r} | {p['title']!r} | created {p['created_at']} | avail {[v.get('available') for v in p['variants']][:4]}")
except Exception as e:
    print('ARNO PARSE FAIL', e)
