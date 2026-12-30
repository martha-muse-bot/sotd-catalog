import json
def load(f):
    d=json.load(open(f))
    return {p['id']: p for p in d['products']}
def diff(old_f, new_f, label, goron=None):
    o=load(old_f); n=load(new_f)
    added=[p for i,p in n.items() if i not in o]
    removed=[p for i,p in o.items() if i not in n]
    flips=[]
    for i,p in n.items():
        if i in o:
            ov=o[i]['variants']; nv=p['variants']
            oa=any(v.get('available') for v in ov); na=any(v.get('available') for v in nv)
            aa=all(v.get('available') for v in ov); ab=all(v.get('available') for v in nv)
            if (oa,aa)!=(na,ab):
                flips.append((p['title'], p['handle'], (oa,aa),(na,ab)))
    print(f"{label}: {len(o)}->{len(n)} products; any-avail {sum(1 for p in o.values() if any(v.get('available') for v in p['variants']))}->{sum(1 for p in n.values() if any(v.get('available') for v in p['variants']))}; all-avail {sum(1 for p in o.values() if all(v.get('available') for v in p['variants']))}->{sum(1 for p in n.values() if all(v.get('available') for v in p['variants']))}")
    for p in added: print('  ADDED:', p['title'], p['handle'], p.get('created_at'))
    for p in removed: print('  REMOVED:', p['title'], p['handle'])
    for t,h,a,b in flips: print('  FLIP:', t, h, a, '->', b)
    if goron:
        for h in goron:
            p=next((x for x in n.values() if x['handle']==h), None)
            if p: print('  Goron:', p['title'], 'avail:', [(v.get('title'), v.get('available'), v.get('price')) for v in p['variants']])
            else: print('  Goron MISSING:', h)
    # bulk updated_at
    uts=set(p.get('updated_at') for p in n.values())
    print('  distinct updated_at:', len(uts), 'sample:', sorted(uts)[-1] if uts else None)

diff('barristerandmann_products_2026-12-15_11.json','barristerandmann_products_2026-12-15_13.json','B&M')
diff('chatillonlux_products_2026-12-15_11.json','chatillonlux_products_2026-12-15_13.json','CL')
for p in (1,2,3,4):
    diff(f'stirlingsoap_products_2026-12-15_11_p{p}.json' if p>1 else 'stirlingsoap_products_2026-12-15_11.json',
         f'stirlingsoap_products_2026-12-15_13_p{p}.json', f'ST p{p}',
         goron=['goron-spice-shave-soap-3oz','goron-spice-aftershave-splash-2oz','goron-spice-eau-de-toilette-cologne'] if p==1 else None)
