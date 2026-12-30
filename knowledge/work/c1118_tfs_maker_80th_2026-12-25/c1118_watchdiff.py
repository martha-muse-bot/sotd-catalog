import json, os
BASE = os.path.dirname(os.path.abspath(__file__))
OLD = '../c1116_wish4blades_80th_2026-12-25/watches'
NEW = os.path.join(BASE, 'watches')
def load(d, fn):
    return json.load(open(os.path.join(d, fn)))['products']
def avail(p):
    return any(v.get('available') for v in p.get('variants', []))
def summary(fn):
    ps = load(NEW, fn)
    return len(ps), sum(1 for p in ps if avail(p)), sum(1 for p in ps if all(v.get('available') for v in p.get('variants', [])))
def flips(fn):
    old = {p['handle']: p for p in load(OLD, fn)}
    new = {p['handle']: p for p in load(NEW, fn)}
    out = []
    for h in sorted(set(old) | set(new)):
        if h not in old: out.append(f'NEW {h} {new[h]["title"]}')
        elif h not in new: out.append(f'GONE {h} {old[h]["title"]}')
        elif avail(old[h]) != avail(new[h]):
            out.append(f'FLIP {h} {old[h]["title"]} {avail(old[h])} -> {avail(new[h])} ${new[h]["variants"][0]["price"]}')
    return out
for fn in ['bm_products.json','cl_products.json','wwbw_products.json','st_p1.json']:
    o = (len(load(OLD, fn)), sum(1 for p in load(OLD, fn) if avail(p)))
    n = summary(fn)
    print(fn, 'OLD', o, 'NEW', n[:2])
    f = flips(fn)
    print('  flips:', f if f else 'none')
# B&M spot check with CORRECTED handles
bm = {p['handle']: p for p in load(NEW, 'bm_products.json')}
for h in ['barristers-reserve-spice-aftershave-splash','seville-aftershave','shaving-soap-sample-lavanille','seville-aftershave-balm','ubrique-aftershave-splash','dorco-prime-platinum-de-blades-10']:
    p = bm.get(h)
    print('BM', h, '->', ('avail '+str(avail(p))+' $'+p['variants'][0]['price']) if p else 'MISSING')
# CL TBD titles
cl = load(NEW, 'cl_products.json')
print('CL TBD:', [p['title'] for p in cl if 'To Be Discontinued' in p['title']], 'all avail:', all(avail(p) for p in cl if 'To Be Discontinued' in p['title']))
# WWBW available
ww = load(NEW, 'wwbw_products.json')
print('WWBW avail:', [(p['title'], p['variants'][0]['price']) for p in ww if avail(p)])
# Stirling BF2026 bath soaps
st = load(NEW, 'st_p1.json')
bf = [p for p in st if 'bath soap' in p['title'].lower() and any(s in p['title'] for s in ['Liguria','Peffercorn','Verbena','Mellon','Brutish','Goron','Yue','Rejuvenation','Senescence'])]
for p in bf: print('ST bath:', p['title'], avail(p), p['variants'][0]['price'])
