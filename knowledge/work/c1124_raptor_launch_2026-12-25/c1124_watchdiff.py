import json, os
OLD = '/home/hatch/workspace/sotd/knowledge/work/c1123_manchuridon_loose_2026-12-25/watches'
NEW = '/home/hatch/workspace/sotd/knowledge/work/c1124_raptor_launch_2026-12-25/watches'
def load(p):
    try:
        d = json.load(open(p)); return d.get('products', [])
    except Exception as e:
        print('  LOAD FAIL', p, e); return None
def summary(ps):
    if ps is None: return 'UNREADABLE'
    avail = sum(1 for p in ps if any(v.get('available') for v in p.get('variants',[])))
    allavail = sum(1 for p in ps if all(v.get('available') for v in p.get('variants',[])))
    return f"{len(ps)} products, {avail} any-avail, {allavail} all-avail"
def state(ps):
    return {p['handle']: (p['title'], tuple((v.get('title'), v.get('available'), v.get('price')) for v in p.get('variants',[]))) for p in ps}
for name, fn in [('B&M','bm_products.json'),('CL','cl_products.json'),('WWBW','wwbw_products.json'),('Stirling p1','st_p1.json')]:
    old = load(os.path.join(OLD, fn)); new = load(os.path.join(NEW, fn))
    print(f"== {name} ==")
    print('  old:', summary(old))
    print('  new:', summary(new))
    if old is not None and new is not None:
        so, sn = state(old), state(new)
        nflips=0
        for h in sorted(set(so)|set(sn)):
            if h not in so: print('  ADDED:', sn[h][0], sn[h][1]); nflips+=1
            elif h not in sn: print('  REMOVED:', so[h][0], so[h][1]); nflips+=1
            elif so[h] != sn[h]: print('  CHANGED:', sn[h][0], '\n    old:', so[h][1], '\n    new:', sn[h][1]); nflips+=1
        print('  flips:', nflips)
        if name=='B&M':
            for h in ['barristers-reserve-spice-aftershave-splash','seville-aftershave-splash','seville-aftershave-balm','ubrique-aftershave-splash','dorco-prime-platinum-de-blades-10','shaving-soap-sample-lavanille']:
                if h in sn: print('  watch', h, sn[h][1])
                else: print('  watch', h, 'NOT IN FEED')
        if name=='CL':
            for h,v in sn.items():
                if 'discontinu' in v[0].lower(): print('  TBD:', v[0], v[1])
        if name=='WWBW':
            for h,v in sn.items():
                if any(a for _,a,_ in v[1]): print('  avail:', v[0], v[1])
        if name=='Stirling p1':
            # (1101) BF2026 bath-soap watch: bath soaps by scent
            def bath(ps):
                out = {}
                for p in ps:
                    if 'bath soap' in p['title'].lower():
                        out[p['title']] = any(v.get('available') for v in p.get('variants', []))
                return out
            bo, bn = bath(old), bath(new)
            for t in sorted(set(bo)|set(bn)):
                mark = '' if bo.get(t)==bn.get(t) else '  <-- FLIP'
                print(f"  bath {t}: old={bo.get(t)} new={bn.get(t)}{mark}")
