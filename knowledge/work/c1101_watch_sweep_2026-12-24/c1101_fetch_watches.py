import urllib.request, gzip, json, os, subprocess
UA = {'User-Agent': 'Mozilla/5.0 (X11; Linux x86_64; rv:128.0) Gecko/20100101 Firefox/128.0',
      'Accept': 'application/json, text/plain, */*',
      'Accept-Language': 'en-US,en;q=0.9',
      'Accept-Encoding': 'gzip, deflate',
      'Referer': 'https://www.google.com/',
      'Sec-Fetch-Dest': 'empty', 'Sec-Fetch-Mode': 'cors', 'Sec-Fetch-Site': 'cross-site'}
URLS = {
 'bm_products.json': 'https://barristerandmann.com/products.json?limit=250',
 'cl_products.json': 'https://chatillonlux.com/products.json?limit=250',
 'wwbw_products.json': 'https://wildwestbrushworks.com/products.json?limit=250',
 'st_p1.json': 'https://www.stirlingsoap.com/products.json?limit=250&page=1',
}
BASE = os.path.dirname(os.path.abspath(__file__))
os.makedirs(os.path.join(BASE, 'watches'), exist_ok=True)
for fn, url in URLS.items():
    ok = False
    try:
        req = urllib.request.Request(url, headers=UA)
        with urllib.request.urlopen(req, timeout=30) as r:
            raw = r.read()
            if r.headers.get('Content-Encoding') == 'gzip' or raw[:2] == b'\x1f\x8b':
                raw = gzip.decompress(raw)
            open(os.path.join(BASE, 'watches', fn), 'wb').write(raw)
            d = json.loads(raw)
            print(fn, 'OK urllib', len(d.get('products', [])), 'products')
            ok = True
    except Exception as e:
        print(fn, 'urllib FAIL', repr(e))
    if not ok:
        # curl fallback with the same headers (Stirling urllib IncompleteRead is known)
        try:
            out = os.path.join(BASE, 'watches', fn)
            subprocess.run(['curl', '-sS', '--compressed', '-A', UA['User-Agent'],
                            '-H', 'Accept: application/json, text/plain, */*',
                            '-H', 'Referer: https://www.google.com/',
                            '-o', out, url], check=True, timeout=60)
            d = json.load(open(out))
            print(fn, 'OK curl', len(d.get('products', [])), 'products')
        except Exception as e:
            print(fn, 'curl FAIL', repr(e))
