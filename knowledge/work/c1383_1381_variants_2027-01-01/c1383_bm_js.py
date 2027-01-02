#!/usr/bin/env python3
"""(1266) B&M .js re-sweep of the 16 zero-stock targets; baseline = c1381 resweep (Sunny Lane AS has NO baseline — it was unfetched in c1381)."""
import json, subprocess, os
WD = '/home/hatch/workspace/sotd/knowledge/work/c1383_1381_variants_2027-01-01'
OLD = '/home/hatch/workspace/sotd/knowledge/work/c1381_titanium_prices_2027-01-01/c1381_bm_js_resweep.json'
UA = 'Mozilla/5.0 (X11; Linux x86_64; rv:128.0) Gecko/20100101 Firefox/128.0'
HANDLES = ['sunny-lane-aftershave-splash','sunny-lane-shaving-soap','ubrique-shaving-soap',
 'barristers-reserve-lavender-aftershave-splash','42-limited-edition-tallow-shaving-soap-essential-oil-fragrance-oil',
 'first-snow-shaving-soap','leviathan-eau-de-toilette-30-ml','leviathan-aftershave-balm-seasonal',
 'savedby-package-protection','fougere-gothique-shaving-soap','barristers-reserve-waves-shaving-soap',
 'cheshire-shaving-soap','barristers-reserve-spice-shaving-soap','leviathan-shaving-soap-fragrance-oil',
 'seville-shaving-soap','bay-rum-shaving-soap-essential-oil-fragrance-oil']
out = {}
fails = 0
for h in HANDLES:
    url = f'https://barristerandmann.com/products/{h}.js'
    r = subprocess.run(['curl','-sSL','--compressed','-A',UA,'-H','Referer: https://barristerandmann.com/','-w','\n%{http_code}',url], capture_output=True, text=True, timeout=60, errors='replace')
    body, _, code = r.stdout.rpartition('\n')
    try:
        d = json.loads(body)
        out[h] = [[v.get('title'), v.get('available'), v.get('inventory_quantity'), v.get('inventory_policy')] for v in d.get('variants', [])]
    except Exception as e:
        print('FAIL', h, 'http', code.strip(), repr(e)[:100], (r.stderr or '')[:100]); fails += 1
if fails == len(HANDLES):
    print('fails:', fails, 'targets:', len(out), '— ALL-FAIL, baseline NOT written (guard)')
else:
    json.dump(out, open(os.path.join(WD, 'c1383_bm_js_resweep.json'),'w'), indent=1)
    print('fails:', fails, 'targets:', len(out))
old = json.load(open(OLD))
for h in HANDLES:
    o, n = old.get(h), out.get(h)
    if h not in old:
        mark = 'NO-BASELINE'
    elif o == n:
        mark = 'SAME'
    elif n is None:
        mark = 'UNFETCHED'
    else:
        mark = 'CHANGED'
    print(f'{mark} {h}: {n}')
any_pos = [h for h,v in out.items() if any(q is not None and q>0 for _,_,q,_ in v)]
print('any qty>0:', any_pos)
