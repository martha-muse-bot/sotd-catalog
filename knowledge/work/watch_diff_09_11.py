import json
def load(f):
    d=json.load(open(f))
    return d['products'] if isinstance(d,dict) and 'products' in d else d
def avail(p):
    vs=p.get('variants',[])
    return (any(v.get('available') for v in vs), all(v.get('available') for v in vs))
def summarize(name, old_files, new_files):
    old={}
    for f in old_files: 
        for p in load(f): old[p['id']]=p
    new={}
    for f in new_files:
        for p in load(f): new[p['id']]=p
    print(f"== {name}: old {len(old)} new {len(new)}")
    flips=[]
    for pid,p in new.items():
        if pid in old:
            oa,aa=avail(old[pid]); na,na2=avail(p)
            if (oa,aa)!=(na,na2):
                flips.append((p.get('handle'), p.get('title'), (oa,aa), (na,na2)))
    for pid in new:
        if pid not in old: print('  NEW:', new[pid].get('handle'), new[pid].get('title'))
    for pid in old:
        if pid not in new: print('  GONE:', old[pid].get('handle'), old[pid].get('title'))
    for f in flips: print('  FLIP:', f)
    def counts(d):
        a=sum(1 for p in d.values() if avail(p)[0]); b=sum(1 for p in d.values() if avail(p)[1])
        return a,b
    print('  counts any/all old', counts(old), 'new', counts(new))
    return old,new
bm_old,bm_new=summarize('B&M',['barristerandmann_products_2026-12-15_09.json'],['barristerandmann_products_2026-12-15_11.json'])
# B&M specifics
for pid,p in bm_new.items():
    h=p.get('handle','')
    if 'ubrique' in h and 'aftershave' in h: print('  Ubrique splash:', p.get('title'), avail(p), [v.get('price') for v in p.get('variants',[])])
soaps=[p for p in bm_new.values() if 'shaving-soap' in (p.get('handle') or '') or 'shave-soap' in (p.get('handle') or '')]
print('  B&M soap-ish listings:', len(soaps), 'avail:', sum(1 for p in soaps if avail(p)[0]))
print('  B&M newest created:', max(p.get('created_at','') for p in bm_new.values()))
print('  B&M bulk updated_at:', max(p.get('updated_at','') for p in bm_new.values()))
st_old,st_new=summarize('Stirling',['stirlingsoap_products_2026-12-15_09.json','stirlingsoap_products_2026-12-15_09_p2.json','stirlingsoap_products_2026-12-15_09_p3.json','stirlingsoap_products_2026-12-15_09_p4.json'],['stirlingsoap_products_2026-12-15_11.json','stirlingsoap_products_2026-12-15_11_p2.json','stirlingsoap_products_2026-12-15_11_p3.json','stirlingsoap_products_2026-12-15_11_p4.json'])
for h in ('goron-spice-shave-soap-3oz','goron-spice-aftershave-splash-2oz','goron-spice-eau-de-toilette-cologne'):
    for pid,p in st_new.items():
        if p.get('handle')==h: print('  Goron', h, avail(p), [v.get('price') for v in p.get('variants',[])])
print('  Stirling batch avail:', sum(1 for p in st_new.values() if 'batch' in (p.get('handle') or '').lower() and avail(p)[0]), '/', sum(1 for p in st_new.values() if 'batch' in (p.get('handle') or '').lower()))
cl_old,cl_new=summarize('CL',['chatillonlux_products_2026-12-15_09.json'],['chatillonlux_products_2026-12-15_11.json'])
for pid,p in cl_new.items():
    t=p.get('title','')
    if 'To Be Discontinued' in t: print('  TBD:', t, avail(p), [v.get('price') for v in p.get('variants',[])])
