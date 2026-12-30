import json, urllib.request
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
    try:
        req = urllib.request.Request(url, headers={'User-Agent': UA})
        with urllib.request.urlopen(req, timeout=30) as r:
            d = json.load(r)
        out[h] = [[v.get('title'), v.get('available'), v.get('inventory_quantity'), v.get('inventory_policy')] for v in d.get('variants', [])]
    except Exception as e:
        print('FAIL', h, repr(e)[:150]); fails += 1
json.dump(out, open('c1160_bm_js_resweep.json','w'), indent=1)
print('fails:', fails, 'targets:', len(out))
old = json.load(open('../c1159_nextgen_ean_2026-12-26/c1159_bm_js_resweep.json'))
for h in HANDLES:
    o, n = old.get(h), out.get(h)
    mark = 'SAME' if o == n else 'CHANGED'
    print(f'{mark} {h}: {n}')
any_pos = [h for h,v in out.items() if any(q is not None and q>0 for _,_,q,_ in v)]
print('any qty>0:', any_pos)
