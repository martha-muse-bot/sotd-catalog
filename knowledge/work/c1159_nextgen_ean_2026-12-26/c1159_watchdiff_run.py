import json, os
BASE = '/home/hatch/workspace/sotd/knowledge/work'
OLD = os.path.join(BASE, 'c1156_figaro_2026-12-26/watches')
OLD_ST = os.path.join(BASE, 'c1137_rdc_break_2026-12-26/watches')
NEW = os.path.join(BASE, 'c1159_nextgen_ean_2026-12-26/watches')
print('OLD =', OLD)
print('OLD_ST =', OLD_ST)
print('NEW =', NEW)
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
for name, fn, old_dir in [('B&M','bm_products.json',OLD),('CL','cl_products.json',OLD),('WWBW','wwbw_products.json',OLD),('Stirling p1','st_p1.json',OLD_ST)]:
    old = load(os.path.join(old_dir, fn)); new = load(os.path.join(NEW, fn))
    print(f"== {name} ==")
    print('  old:', summary(old))
    print('  new:', summary(new))
    if old is None or new is None:
        print('  UNCHECKED this run (missing feed) — not a delist')
        continue
    so, sn = state(old), state(new)
    nflips=0
    for h in sorted(set(so)|set(sn)):
        if h not in so: print('  ADDED:', sn[h][0], sn[h][1]); nflips+=1
        elif h not in sn: print('  REMOVED:', so[h][0], so[h][1]); nflips+=1
        elif so[h] != sn[h]: print('  CHANGED:', sn[h][0], '\n    old:', so[h][1], '\n    new:', sn[h][1]); nflips+=1
    print('  flips:', nflips)
    if name=='B&M':
        for h in ['barristers-reserve-spice-aftershave-splash','seville-aftershave','seville-aftershave-balm','ubrique-aftershave-splash','dorco-prime-platinum-de-blades-10','shaving-soap-sample-lavanille']:
            if h in sn: print('  watch', h, sn[h][1])
            else: print('  watch', h, 'NOT IN FEED')
        # (1154) the 8 legacy re-added products
        print('  -- (1154) legacy 8 --')
        for p in new:
            if p['handle'] in ('42-shaving-soap-le-2015',):
                print('   ', p['handle'], p['title'], p.get('created_at'))
        for h in ['42-shaving-soap-le-2015']:
            pass
        import re
        legacy_titles = ['42 Shaving Soap', 'Lavender', 'First Snow', 'Leviathan', 'Sunny Lane', 'Ubrique']
        for p in new:
            if any(t.lower() in p['title'].lower() for t in legacy_titles) and not any(v.get('available') for v in p.get('variants',[])):
                print('   legacy-soldout:', p['handle'], '|', p['title'], '| created', p.get('created_at'))
        # shared updated_at
        uas = {p.get('updated_at') for p in new}
        print('  distinct updated_at values:', len(uas), sorted(uas)[:3])
    if name=='CL':
        for h,v in sn.items():
            if 'discontinu' in v[0].lower(): print('  TBD:', v[0], v[1])
    if name=='WWBW':
        for h,v in sn.items():
            if any(a for _,a,_ in v[1]): print('  avail:', v[0], v[1])
        print('  -- (1149) cuau handles --')
        for p in new:
            if p['handle'] in ('cuau','cuag','cuau-copy','cuau-copy-1','1776','red-crush'):
                print('   ', p['handle'], '|', p['title'], '| created', p.get('created_at'), '| updated', p.get('updated_at'), '| price', [v.get('price') for v in p.get('variants',[])])
