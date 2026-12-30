import json, sys, glob
def load(p):
    try:
        d = json.load(open(p))
        return d['products'] if isinstance(d, dict) and 'products' in d else d
    except Exception as e:
        print('LOAD FAIL', p, e); return None
def avail(p):
    return any(v.get('available') for v in p.get('variants', []))
for name, pat in [('B&M','bm_products_2026-12-17_23.json'), ('CL','cl_products_2026-12-17_23.json'), ('Stirling','st1-4_products_2026-12-17_23.json')]:
    old = load(pat); new = load(pat.replace('2026-12-17_23','2026-12-18_01'))
    if old is None or new is None: continue
    om = {p['handle']: p for p in old}; nm = {p['handle']: p for p in new}
    print(f"== {name}: old {len(old)} products / {sum(avail(p) for p in old)} any-avail ; new {len(new)} / {sum(avail(p) for p in new)}")
    for h in sorted(set(om) | set(nm)):
        if h not in om: print('  NEW:', h, '|', nm[h].get('title'))
        elif h not in nm: print('  GONE:', h, '|', om[h].get('title'))
        elif avail(om[h]) != avail(new and nm[h]):
            print('  FLIP:', h, '|', om[h].get('title'), avail(om[h]), '->', avail(nm[h]))
