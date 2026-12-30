import json
def load(p):
    d=json.load(open(p)); return d['products'] if isinstance(d,dict) else d
def summ(p):
    ps=load(p); all_av=sum(1 for x in ps if any(v.get('available') for v in x.get('variants',[])))
    any_av=sum(1 for x in ps if any(v.get('available') for v in x.get('variants',[])))
    return ps, len(ps), all_av, any_av
for name,old,new in [('B&M','barristerandmann_products_2026-12-15_05.json','barristerandmann_products_2026-12-15_07.json'),
                     ('Stirling','stirlingsoap_products_2026-12-15_05.json','stirlingsoap_products_2026-12-15_07.json'),
                     ('CL','chatillonlux_products_2026-12-15_05.json','chatillonlux_products_2026-12-15_07.json')]:
    po,co,ao,ano=summ(old); pn,cn,an,ann=summ(new)
    o={x['id']:x for x in po}; n={x['id']:x for x in pn}
    flips=[]
    for i in set(o)|set(n):
        if i not in o: flips.append(('NEW', n[i].get('title')))
        elif i not in n: flips.append(('GONE', o[i].get('title')))
        else:
            oa_=any(v.get('available') for v in o[i].get('variants',[]))
            na_=any(v.get('available') for v in n[i].get('variants',[]))
            if oa_!=na_: flips.append(('FLIP %s->%s'%(oa_,na_), o[i].get('title')))
            op={v.get('price') for v in o[i].get('variants',[])}; np_={v.get('price') for v in n[i].get('variants',[])}
            if op!=np_: flips.append(('PRICE %s->%s'%(op,np_), o[i].get('title')))
    print(f"{name}: {co}->{cn} products, all-avail {ao}->{an}, any-avail {ano}->{ann}; flips={flips}")
    # Goron / TBD specifics
    if name=='Stirling':
        for x in pn:
            if 'goron' in x.get('handle','').lower():
                print('  Goron:', x.get('title'), x.get('handle'), [ (v.get('title'),v.get('available'),v.get('price')) for v in x.get('variants',[])])
    if name=='CL':
        tbd=[x.get('title') for x in pn if 'discontinu' in x.get('title','').lower()]
        print('  TBD titles:', tbd)
        print('  updated_at set:', sorted({x.get('updated_at') for x in pn})[:3])
    if name=='B&M':
        ub=[x for x in pn if 'ubrique' in x.get('title','').lower()]
        for x in ub: print('  Ubrique:', x.get('title'), [(v.get('title'),v.get('available'),v.get('price')) for v in x.get('variants',[])])
        soaps=[x for x in pn if 'shaving soap' in x.get('title','').lower() or 'sample' in x.get('title','').lower()]
        print('  soap-ish listings:', len(soaps), 'avail:', sum(1 for x in soaps if any(v.get('available') for v in x.get('variants',[]))))
