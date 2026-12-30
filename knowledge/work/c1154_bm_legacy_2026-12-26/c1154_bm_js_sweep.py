import json, urllib.request, time
UA = 'Mozilla/5.0 (X11; Linux x86_64; rv:128.0) Gecko/20100101 Firefox/128.0'
d = json.load(open('watches/bm_products.json'))['products']
out = {}
fails = []
for p in d:
    h = p['handle']
    for attempt in range(3):
        try:
            req = urllib.request.Request(f'https://barristerandmann.com/products/{h}.js',
                headers={'User-Agent': UA, 'Referer': 'https://barristerandmann.com/'})
            with urllib.request.urlopen(req, timeout=30) as r:
                pj = json.loads(r.read())
            vs = [(v.get('title'), v.get('available'), v.get('inventory_quantity'), v.get('inventory_policy')) for v in pj.get('variants', [])]
            out[h] = {'title': p['title'], 'created_at': p.get('created_at'), 'variants': vs}
            break
        except Exception as e:
            if attempt == 2:
                fails.append((h, repr(e)[:100]))
            time.sleep(1)
json.dump(out, open('bm_js_sweep.json','w'), indent=1)
print('swept:', len(out), 'fails:', fails)
# census
in_stock = sum(1 for h,v in out.items() if any(a and (q or 0) > 0 for _,a,q,_ in v['variants']))
zero_cont = sum(1 for h,v in out.items() if any(a and (q or 0) <= 0 and pol=='continue' for _,a,q,pol in v['variants']))
unavail = sum(1 for h,v in out.items() if not any(a for _,a,_,_ in v['variants']))
print(f'total {len(out)} | in-stock(qty>0): {in_stock} | avail-zero-stock(continue): {zero_cont} | unavailable: {unavail}')
soaps = {h:v for h,v in out.items() if 'shaving soap' in v['title'].lower()}
print('shaving-soap products:', len(soaps))
for h,v in sorted(soaps.items()):
    vs = v['variants']
    st = 'IN-STOCK' if any(a and (q or 0)>0 for _,a,q,_ in vs) else ('ZERO-CONT' if any(a for _,a,_,_ in vs) else 'OUT')
    print(f'  {st} {v["title"]} ({h})')
