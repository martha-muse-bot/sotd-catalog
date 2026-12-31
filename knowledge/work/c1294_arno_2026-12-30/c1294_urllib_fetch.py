import json, urllib.request, urllib.error, os, time
WD = '/home/hatch/workspace/sotd/knowledge/work/c1294_arno_2026-12-30'
W = os.path.join(WD, 'watches'); os.makedirs(W, exist_ok=True)
UA = 'Mozilla/5.0 (X11; Linux x86_64; rv:128.0) Gecko/20100101 Firefox/128.0'
def get(url, out):
    req = urllib.request.Request(url, headers={'User-Agent': UA, 'Accept': 'application/json,*/*'})
    try:
        with urllib.request.urlopen(req, timeout=60) as r:
            body = r.read().decode('utf-8', 'replace')
        open(out, 'w').write(body)
        try:
            n = len(json.loads(body).get('products', []))
            print(f'{os.path.basename(out)}: HTTP 200 json=True n={n} {len(body)}B')
            return n
        except Exception:
            print(f'{os.path.basename(out)}: HTTP 200 json=False {len(body)}B'); return None
    except urllib.error.HTTPError as e:
        print(f'{os.path.basename(out)}: HTTP {e.code}')
    except Exception as e:
        print(f'{os.path.basename(out)}: ERR {type(e).__name__} {e}')
    return None
targets = [
 ('https://oumoshavingbrush.com/products.json?limit=250&page=1', 'oumo_products_p1.json'),
 ('https://barristerandmann.com/products.json?limit=250', os.path.join('watches','bm_products.json')),
 ('https://chatillonlux.com/products.json?limit=250', os.path.join('watches','cl_products.json')),
 ('https://wildwestbrushworks.com/products.json?limit=250', os.path.join('watches','wwbw_products.json')),
 ('https://stirlingsoap.com/products.json?limit=250&page=1', os.path.join('watches','st_p1.json')),
 ('https://arnoshavingbrush.com/products.json?limit=250', 'arno_products.json'),
]
for url, out in targets:
    get(url, os.path.join(WD, out) if not out.startswith('watches') else os.path.join(WD, out))
    time.sleep(3)
