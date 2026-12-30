import json, subprocess, os, sys
W='knowledge/work'
def fetch(url, out):
    r=subprocess.run(['curl','-sL','-A','Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0 Safari/537.36',url,'-o',out,'-w','%{http_code}'],capture_output=True,text=True,timeout=120)
    return r.stdout.strip()
def load(p):
    try: return json.load(open(p))
    except Exception as e: print('LOAD FAIL',p,e); return None
def prods(d):
    if isinstance(d,dict): return d.get('products',[])
    return d if isinstance(d,list) else []
def summarize(name, old, new):
    if old is None or new is None:
        print(name,'SKIP (fetch/load fail)'); return
    o={p['handle']:p for p in prods(old)}; n={p['handle']:p for p in prods(new)}
    print(f'== {name}: {len(o)} -> {len(n)} products')
    added=[h for h in n if h not in o]; removed=[h for h in o if h not in n]
    print(' added:',added)
    print(' removed:',removed)
    def avail(p):
        return any(v.get('available') for v in p.get('variants',[]))
    flips=[]
    for h in o:
        if h in n and avail(o[h])!=avail(n[h]): flips.append((h,avail(o[h]),avail(n[h])))
    print(' avail flips:',flips)
    # price changes on available variants
    pc=[]
    for h in o:
        if h in n:
            for vo,vn in zip(o[h].get('variants',[]), n[h].get('variants',[])):
                if vo.get('price')!=vn.get('price'): pc.append((h,vo.get('title'),vo.get('price'),vn.get('price')))
    print(' price changes:',pc[:20])
# B&M
print('fetch bm', fetch('https://barristerandmann.com/products.json?limit=250', f'{W}/bm_products_2026-12-17_19.json'))
print('fetch cl', fetch('https://chatillonlux.com/products.json?limit=250', f'{W}/cl_products_2026-12-17_19.json'))
for i in range(1,5):
    print(f'fetch st{i}', fetch(f'https://stirlingsoap.com/products.json?limit=250&page={i}', f'{W}/st{i}_products_2026-12-17_19.json'))
old_bm=load(f'{W}/bm_products_2026-12-17_17.json'); new_bm=load(f'{W}/bm_products_2026-12-17_19.json')
summarize('B&M', old_bm, new_bm)
old_cl=load(f'{W}/cl_products_2026-12-17_17.json'); new_cl=load(f'{W}/cl_products_2026-12-17_19.json')
summarize('CL', old_cl, new_cl)
old_st=[]; new_st=[]
for i in range(1,5):
    o=load(f'{W}/st{i}_products_2026-12-17_17.json'); n=load(f'{W}/st{i}_products_2026-12-17_19.json')
    if o: old_st+=prods(o)
    if n: new_st+=prods(n)
summarize('Stirling', {'products':old_st}, {'products':new_st})
# Stirling detail: Goron Spice / Rejuvenation / Liguria / Peffercorn status
for p in new_st:
    t=p['title'].lower()
    if any(s in t for s in ['goron','rejuvenation','liguria','peffercorn']):
        print(' ST:', p['title'], '|', p['handle'], '| avail:', any(v.get('available') for v in p.get('variants',[])), '| variants:', [(v.get('title'),v.get('available')) for v in p.get('variants',[])])
