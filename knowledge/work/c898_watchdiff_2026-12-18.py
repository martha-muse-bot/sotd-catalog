import json, glob, os
def load(p):
    try:
        d = json.load(open(p))
        return d['products'] if isinstance(d, dict) and 'products' in d else d
    except Exception as e:
        print(p, 'ERR', e); return []
def summ(prods):
    tot = len(prods)
    avail = sum(1 for p in prods if any(v.get('available') for v in p.get('variants', [])))
    return tot, avail
for prefix in ['bm','cl']:
    old = sorted(glob.glob(f'{prefix}_products_2026-12-18_05.json'))
    new = f'{prefix}_products_2026-12-18_07.json'
    if not old: print(prefix, 'no 05:06 baseline'); continue
    o, n = load(old[0]), load(new)
    ot, oa = summ(o); nt, na = summ(n)
    print(f"{prefix}: {ot}/{oa} -> {nt}/{na} (total/any-avail)")
    oh = {p['handle']: p for p in o}; nh = {p['handle']: p for p in n}
    for h in sorted(set(oh) | set(nh)):
        if h not in oh: print('  NEW:', h, nh[h].get('title'))
        elif h not in nh: print('  GONE:', h, oh[h].get('title'))
        else:
            oav = any(v.get('available') for v in oh[h].get('variants', []))
            nav = any(v.get('available') for v in nh[h].get('variants', []))
            if oav != nav: print(f"  FLIP {h}: {oav} -> {nav} ({oh[h].get('title')})")
            if oh[h].get('updated_at') != nh[h].get('updated_at'):
                pass
    # price changes on available
    for h in sorted(set(oh) & set(nh)):
        op = sorted(set(v.get('price') for v in oh[h].get('variants', [])))
        np_ = sorted(set(v.get('price') for v in nh[h].get('variants', [])))
        if op != np_: print(f"  PRICE {h}: {op} -> {np_}")
# Stirling: 4 pages
def st_load(fs):
    out = []
    for f in fs: out.extend(load(f))
    return out
old = sorted(glob.glob('st*_products_2026-12-18_05.json'))
new = sorted(glob.glob('st*_products_2026-12-18_07.json'))
o, n = st_load(old), st_load(new)
ot, oa = summ(o); nt, na = summ(n)
print(f"stirling: {ot}/{oa} -> {nt}/{na}")
oh = {p['handle']: p for p in o}; nh = {p['handle']: p for p in n}
for h in sorted(set(oh) | set(nh)):
    if h not in oh: print('  NEW:', h, nh[h].get('title'))
    elif h not in nh: print('  GONE:', h, oh[h].get('title'))
    else:
        oav = any(v.get('available') for v in oh[h].get('variants', []))
        nav = any(v.get('available') for v in nh[h].get('variants', []))
        if oav != nav: print(f"  FLIP {h}: {oav} -> {nav} ({oh[h].get('title')})")
# specific watch items
for h in ['goron-spice-bath-soap','goron-spice-shave-soap','goron-spice-aftershave-splash','goron-spice-edt','goron-spice-solid-cologne','rejuvenation-bath-soap','liguria-shave-soap','peffercorn-shave-soap']:
    if h in nh:
        p = nh[h]
        print('  WATCH', h, 'avail:', any(v.get('available') for v in p.get('variants', [])), '| tags:', p.get('tags'))
# CL TBD titles
for h in sorted(nh.keys()) if False else []: pass
cl = load('cl_products_2026-12-18_07.json')
print('CL products:', len(cl))
for p in cl:
    t = p.get('title','')
    if 'To Be Discontinued' in t or 'Discontinued' in t:
        print('  TBD:', t, 'avail:', any(v.get('available') for v in p.get('variants', [])), 'price:', sorted(set(v.get('price') for v in p.get('variants', []))))
# B&M spice splash / ubrique
bm = load('bm_products_2026-12-18_07.json')
for p in bm:
    if p.get('handle') in ('spice-aftershave-splash','ubrique-aftershave-splash'):
        print('  BM', p['handle'], 'avail:', any(v.get('available') for v in p.get('variants', [])), 'price:', sorted(set(v.get('price') for v in p.get('variants', []))))
