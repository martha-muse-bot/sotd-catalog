import json, subprocess, os, re
os.makedirs('maggard', exist_ok=True)
allp = []
for pg in range(1, 14):
    out = f'maggard/mag_p{pg}.json'
    if not (os.path.exists(out) and os.path.getsize(out) > 1000):
        subprocess.run(['curl','-s','-L','--max-time','60',
            f'https://maggardrazors.com/products.json?limit=250&page={pg}','-o',out], check=False)
    try:
        d = json.load(open(out)); ps = d['products']
    except Exception as e:
        print('page', pg, 'FAIL', e); continue
    print('page', pg, len(ps))
    allp += ps
print('TOTAL', len(allp))
def av(p):
    vs = p.get('variants', [])
    return any(bool(v.get('available')) for v in vs) if vs else None
print('\n### knot titles with black / synthetic / brown / faux')
for p in allp:
    t = p['title']
    if 'knot' in t.lower() and ('black' in t.lower() or 'synthetic' in t.lower() or 'brown' in t.lower() or 'faux' in t.lower()):
        print(f"- {t} | {p['handle']} | created {p.get('created_at')} | avail {av(p)} | prices {[v.get('price') for v in p['variants']]}")
print('\n### complete 22mm synthetic brushes (black/bronze/marble handles)')
for p in allp:
    t = p['title']
    if re.search(r'22\s*mm', t) and 'synthetic' in t.lower() and 'knot' not in t.lower():
        print(f"- {t} | {p['handle']} | created {p.get('created_at')} | avail {av(p)} | ${p['variants'][0].get('price') if p['variants'] else '?'}")
        body = (p.get('body_html') or '')
        m = re.search(r'.{0,80}(black fiber|black|synthetic).{0,80}', body, re.I|re.S)
json.dump([{'title':p['title'],'handle':p['handle'],'created_at':p.get('created_at'),'avail':av(p),'price':[v.get('price') for v in p.get('variants',[])]} for p in allp], open('maggard/mag_all_titles.json','w'))
