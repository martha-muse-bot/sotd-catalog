import subprocess, json, os
UA = ['-A', 'Mozilla/5.0 (X11; Linux x86_64; rv:128.0) Gecko/20100101 Firefox/128.0',
      '-H', 'Accept: application/json, text/plain, */*',
      '-H', 'Accept-Language: en-US,en;q=0.9',
      '-H', 'Referer: https://www.google.com/']
URLS = {
 'bm_products.json': 'https://barristerandmann.com/products.json?limit=250',
 'cl_products.json': 'https://chatillonlux.com/products.json?limit=250',
 'wwbw_products.json': 'https://wildwestbrushworks.com/products.json?limit=250',
 'st_p1.json': 'https://www.stirlingsoap.com/products.json?limit=250&page=1',
}
os.makedirs('watches', exist_ok=True)
for fn, url in URLS.items():
    out = 'watches/'+fn
    r = subprocess.run(['curl','-sL','--max-time','60']+UA+[url,'-o',out,'-w','HTTP %{http_code} %{size_download}'], capture_output=True, text=True)
    print(fn, r.stdout.strip(), r.stderr.strip()[:120])
    try:
        d = json.load(open(out)); print('  products:', len(d.get('products', [])))
    except Exception as e:
        print('  PARSE FAIL', repr(e))
