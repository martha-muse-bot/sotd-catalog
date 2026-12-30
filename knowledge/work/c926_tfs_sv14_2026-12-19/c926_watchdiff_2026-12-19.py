import json, os
BASE='c926_tfs_sv14_2026-12-19/watches'
OLD='c924_tfs_marte_2026-12-18/watches'
def load(d, f):
    p=os.path.join(d,f)
    try:
        return json.load(open(p))['products']
    except Exception as e:
        print('LOAD FAIL', p, e); return None
def summ(prods):
    avail=sum(1 for pr in prods if any(v.get('available') for v in pr.get('variants',[])))
    return len(prods), avail
def diff(name, oldf, newf):
    old=load(OLD,oldf); new=load(BASE,newf)
    if old is None or new is None: return
    print(f'--- {name}: {summ(old)} -> {summ(new)}')
    om={p['id']:p for p in old}; nm={p['id']:p for p in new}
    for pid in sorted(set(om)|set(nm)):
        o=om.get(pid); n=nm.get(pid)
        if o is None: print('  NEW:', n['title'], '| avail', any(v.get('available') for v in n['variants']))
        elif n is None: print('  GONE:', o['title'])
        else:
            oa=any(v.get('available') for v in o['variants']); na=any(v.get('available') for v in n['variants'])
            if oa!=na: print(f"  FLIP: {n['title']} {oa}->{na}")
            if o['title']!=n['title']: print('  RETITLE:', o['title'],'->',n['title'])
diff('B&M','bm_products_2026-12-18_23.json','bm_products_2026-12-19_01.json')
diff('CL','cl_products_2026-12-18_23.json','cl_products_2026-12-19_01.json')
def load_st(d, prefix, suffix):
    out=[]
    for i in (1,2,3,4):
        p=os.path.join(d, f'{prefix}{i}_products_2026-12-18_{suffix}.json')
        try: out+=json.load(open(p))['products']
        except Exception as e: print('LOAD FAIL', p, e)
    return out
old=load_st(OLD,'st','23'); new=load_st(BASE,'st','01')
print(f'--- Stirling: {summ(old)} -> {summ(new)}')
om={p['id']:p for p in old}; nm={p['id']:p for p in new}
for pid in sorted(set(om)|set(nm)):
    o=om.get(pid); n=nm.get(pid)
    if o is None: print('  NEW:', n['title'],'| avail',any(v.get('available') for v in n['variants']))
    elif n is None: print('  GONE:', o['title'])
    else:
        oa=any(v.get('available') for v in o['variants']); na=any(v.get('available') for v in n['variants'])
        if oa!=na: print(f"  FLIP: {n['title']} {oa}->{na}")
for prod in new:
    t=prod['title'].lower()
    if 'goron spice' in t or 'liguria' in t or 'peffercorn' in t or 'rejuvenation' in t:
        print('  SPOT:', prod['title'], '| avail', any(v.get('available') for v in prod['variants']))
for prod in load(BASE,'bm_products_2026-12-19_01.json'):
    t=prod['title'].lower()
    if 'ubrique' in t or 'spice' in t or 'seville' in t or 'lavanille' in t:
        print('  BM SPOT:', prod['title'], '| avail', any(v.get('available') for v in prod['variants']), '| price', prod['variants'][0].get('price'))
for prod in load(BASE,'cl_products_2026-12-19_01.json'):
    print('  CL:', prod['title'], '| avail', any(v.get('available') for v in prod['variants']))
