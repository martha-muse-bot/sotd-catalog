import urllib.request, json, os
UA = 'Mozilla/5.0 (X11; Linux x86_64; rv:128.0) Gecko/20100101 Firefox/128.0'
TARGETS = {
 'bm_products.json': ('https://barristerandmann.com/products.json?limit=250', 'https://barristerandmann.com/'),
 'cl_products.json': ('https://chatillonlux.com/products.json?limit=250', 'https://chatillonlux.com/'),
 'wwbw_products.json': ('https://wildwestbrushworks.com/products.json?limit=250', 'https://wildwestbrushworks.com/'),
 'urkunet_products.json': ('https://urkunetrazor.com/products.json?limit=250', 'https://urkunetrazor.com/'),
 'arno_products.json': ('https://arnoshavingbrush.com/products.json?limit=250', 'https://arnoshavingbrush.com/'),
}
for out, (url, ref) in TARGETS.items():
    try:
        req = urllib.request.Request(url, headers={'User-Agent': UA, 'Referer': ref, 'Accept': 'application/json'})
        with urllib.request.urlopen(req, timeout=60) as r:
            data = r.read()
        open(f'watches/{out}','wb').write(data)
        d = json.loads(data)
        print(out, 'OK', len(data), 'bytes,', len(d.get('products',[])), 'products')
    except Exception as e:
        print(out, 'FAIL', repr(e)[:200])
for i in (1,2,3,4):
    url = f'https://stirlingsoap.com/products.json?limit=250&page={i}'
    try:
        req = urllib.request.Request(url, headers={'User-Agent': UA, 'Referer': 'https://stirlingsoap.com/', 'Accept': 'application/json'})
        with urllib.request.urlopen(req, timeout=60) as r:
            data = r.read()
        open(f'watches/st_p{i}.json','wb').write(data)
        d = json.loads(data)
        print(f'st_p{i}.json', 'OK', len(data), 'bytes,', len(d.get('products',[])), 'products')
    except Exception as e:
        print(f'st_p{i}.json', 'FAIL', repr(e)[:200])
