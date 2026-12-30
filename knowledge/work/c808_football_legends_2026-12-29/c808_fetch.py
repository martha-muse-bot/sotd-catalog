#!/usr/bin/env python3
"""(808) SBS football-legend handles thread + standing watches, run 2026-12-29 ~17:06 CST.
Fetches Oumo p1-p4 + Urkunet + B&M / CL / WWBW / Stirling products.json.
Baseline for diffs: c1260 (2026-12-29 ~15:06)."""
import json, subprocess, os, urllib.request

WD = '/home/hatch/workspace/sotd/knowledge/work/c808_football_legends_2026-12-29'
WATCH_DIR = os.path.join(WD, 'watches')
os.makedirs(WATCH_DIR, exist_ok=True)
UA = 'Mozilla/5.0 (X11; Linux x86_64; rv:128.0) Gecko/20100101 Firefox/128.0'

def curl(url, out, extra=None):
    args = ['curl', '-sSL', '--compressed', '--max-time', '90', '-A', UA,
            '-H', 'Referer: https://oumoshavingbrush.com/', '-w', '\n%{http_code}']
    if extra:
        args += extra
    args += [url]
    r = subprocess.run(args, capture_output=True, text=True, timeout=120)
    body, _, code = r.stdout.rpartition('\n')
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

# --- Urkunet feed via urllib ---
req = urllib.request.Request('https://urkunetrazor.com/products.json?limit=250',
                             headers={'User-Agent': UA, 'Referer': 'https://urkunetrazor.com/'})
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
