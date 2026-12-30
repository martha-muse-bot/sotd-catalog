import json, subprocess
UA = 'Mozilla/5.0 (X11; Linux x86_64; rv:128.0) Gecko/20100101 Firefox/128.0'
for page in (1, 2, 3, 4):
    url = f'https://oumoshavingbrush.com/products.json?limit=250&page={page}'
    r = subprocess.run(['curl','-sSL','--compressed','-A',UA,'-H','Referer: https://oumoshavingbrush.com/','-w','\n%{http_code}',url], capture_output=True, text=True, timeout=90)
    body, _, code = r.stdout.rpartition('\n')
    open(f'oumo_products_p{page}.json','w').write(body)
    try:
        d = json.loads(body); print(f'page {page}: HTTP {code.strip()}, {len(d.get("products",[]))} products')
    except Exception as e:
        print(f'page {page}: HTTP {code.strip()}, PARSE FAIL {e}', body[:200])
