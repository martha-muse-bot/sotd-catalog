import json, os, subprocess
UA = 'Mozilla/5.0 (X11; Linux x86_64; rv:128.0) Gecko/20100101 Firefox/128.0'
URLS = {
 'bm_products.json': 'https://barristerandmann.com/products.json?limit=250',
 'cl_products.json': 'https://chatillonlux.com/products.json?limit=250',
 'wwbw_products.json': 'https://wildwestbrushworks.com/products.json?limit=250',
 'st_p1.json': 'https://www.stirlingsoap.com/products.json?limit=250&page=1',
}
os.makedirs('watches', exist_ok=True)
for fn, url in URLS.items():
    out = 'watches/'+fn
    r = subprocess.run(['curl','-sS','--compressed','-A',UA,'-o',out,'-w','%{http_code} %{size_download}',url], capture_output=True, text=True, timeout=60)
    try:
        d = json.load(open(out))
        print(fn, 'OK', r.stdout.strip(), len(d.get('products', [])), 'products')
    except Exception as e:
        print(fn, 'FAIL', r.stdout.strip(), repr(e), (r.stderr or '')[:200])
