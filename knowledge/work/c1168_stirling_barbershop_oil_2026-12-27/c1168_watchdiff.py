import json, os
OLD_DIR = '/home/hatch/workspace/sotd/knowledge/work/c1181_tfs_511_2026-12-27/watches'
NEW_DIR = '/home/hatch/workspace/sotd/knowledge/work/c1168_stirling_barbershop_oil_2026-12-27/watches'
def load(d, name):
    try:
        return json.load(open(os.path.join(d, name)))['products']
    except Exception as e:
        print(f'{name}: OLD/NEW load failed: {e}')
        return None
def summ(prods):
    avail = sum(1 for p in prods if any(v.get('available') for v in p.get('variants', [])))
    return len(prods), avail
def diff(name, key_titles=None):
    old = load(OLD_DIR, name); new = load(NEW_DIR, name)
    if old is None or new is None: return
    print(f'== {name}: OLD {summ(old)} (total/avail)  NEW {summ(new)} ==')
    om = {p['handle']: p for p in old}; nm = {p['handle']: p for p in new}
    for h in sorted(set(om) | set(nm)):
        if h not in om: print(f'  + NEW HANDLE: {h} ({nm[h]["title"]})')
        elif h not in nm: print(f'  - GONE: {h} ({om[h]["title"]})')
        else:
            o, n = om[h], nm[h]
            ov = o['variants'][0] if o.get('variants') else {}
            nv = n['variants'][0] if n.get('variants') else {}
            changes = []
            if bool(ov.get('available')) != bool(nv.get('available')):
                changes.append(f"avail {ov.get('available')}->{nv.get('available')}")
            if ov.get('price') != nv.get('price'):
                changes.append(f"price {ov.get('price')}->{nv.get('price')}")
            if ov.get('inventory_quantity') != nv.get('inventory_quantity'):
                changes.append(f"qty {ov.get('inventory_quantity')}->{nv.get('inventory_quantity')}")
            if changes: print(f'  ~ {h} ({n["title"]}): ' + '; '.join(changes))
    # shared updated_at check
    uas = {p.get('updated_at') for p in new}
    print(f'  distinct updated_at values: {len(uas)}; sample: {sorted(uas)[-1] if uas else None}')
for n in ['bm_products.json','cl_products.json','wwbw_products.json','st_p1.json']:
    diff(n)
# B&M zero-stock detail (the (1155)/(389) watch): list available-but-qty<=0
new = load(NEW_DIR, 'bm_products.json')
if new:
    zero = [(p['handle'], p['title'], p['variants'][0].get('inventory_quantity')) for p in new
            if p.get('variants') and p['variants'][0].get('available') and (p['variants'][0].get('inventory_quantity') or 0) <= 0]
    print(f'== B&M available-but-zero-stock: {len(zero)} ==')
    for h, t, q in zero: print(f'  {h} | {t} | qty {q}')
    for h in ['seville-aftershave','spice-aftershave','ubrique-aftershave','seville-aftershave-balm','dorco-prime-platinum-10']:
        m = [p for p in new if p['handle'] == h]
        if m:
            v = m[0]['variants'][0]
            print(f'  PIN {h}: avail={v.get("available")} price={v.get("price")} qty={v.get("inventory_quantity")}')
        else:
            print(f'  PIN {h}: NOT IN FEED')
# CL TBD titles
new = load(NEW_DIR, 'cl_products.json')
if new:
    tbd = [p['title'] for p in new if 'To Be Discontinued' in p['title']]
    print(f'== CL TBD titles: {tbd} ==')
    print(f'== CL total products: {len(new)} ==')
# WWBW available list
new = load(NEW_DIR, 'wwbw_products.json')
if new:
    av = [(p['title'], p['variants'][0].get('price')) for p in new if p.get('variants') and p['variants'][0].get('available')]
    print(f'== WWBW available: {av} ==')
# Stirling p1: oil products present?
new = load(NEW_DIR, 'st_p1.json')
if new:
    oils = [(p['handle'], p['title']) for p in new if 'oil' in p['handle']]
    print(f'== Stirling p1 oil handles ({len(oils)}): ==')
    for h, t in oils: print(f'  {h} | {t}')
