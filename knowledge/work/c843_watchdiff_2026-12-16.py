import json

def load(pats):
    out={}
    for p in pats:
        d=json.load(open(p))
        for pr in d['products']:
            out[pr['handle']] = pr
    return out

def avail(pr):
    return any(v.get('available') for v in pr.get('variants',[]))

def diff(name, old, new):
    oh, nh = set(old), set(new)
    gone = sorted(oh-nh); added = sorted(nh-oh)
    flips=[]
    for h in sorted(oh & nh):
        a,b = avail(old[h]), avail(new[h])
        if a!=b: flips.append((h, old[h]['title'], a, b))
    print(f"== {name}: {len(old)} -> {len(new)} products; any-avail {sum(avail(p) for p in old.values())} -> {sum(avail(p) for p in new.values())}")
    for h in gone: print("  GONE:", h, "|", old[h]['title'])
    for h in added: print("  ADDED:", h, "|", new[h]['title'], "| avail:", avail(new[h]), "| created:", new[h].get('created_at'))
    for h,t,a,b in flips: print(f"  FLIP: {h} | {t} | {a} -> {b}")
    return flips, gone, added

bm_old=load(['bm_products_2026-12-16_19.json']); bm_new=load(['bm_products_2026-12-16_21.json'])
diff("B&M", bm_old, bm_new)
cl_old=load(['cl_products_2026-12-16_19.json']); cl_new=load(['cl_products_2026-12-16_21.json'])
diff("CL", cl_old, cl_new)
st_old=load([f'st{i}_products_2026-12-16_19.json' for i in (1,2,3,4)])
st_new=load([f'st{i}_products_2026-12-16_21.json' for i in (1,2,3,4)])
diff("Stirling", st_old, st_new)

# (840) Northumbria / Lampasas presence
for h in ('northumbria-shave-soap','northumbria-aftershave-splash','lampasas-shave-soap','lampasas-aftershave-splash'):
    print("840 check", h, "in store:", h in st_new)
# (844) Eggnog sell-through + 2026 Discontinued Products tag set
tag=[p['title'] for p in st_new.values() if '2026 Discontinued Products' in p.get('tags',[])]
print("842 tag set (n=%d):"%len(tag), tag)
for h in ('eggnog-aftershave-splash','eggnog-shave-soap'):
    p=st_new.get(h); print("844 check", h, "present:", p is not None, "avail:", avail(p) if p else None)
# (758) Goron Spice formats
for h,p in sorted(st_new.items()):
    if 'goron' in h.lower(): print("758 Goron:", h, "| avail:", avail(p))
# B&M specifics
for h in ('barrister-and-mann-ubrique-aftershave-splash','barrister-and-mann-spice-aftershave-splash'):
    p=bm_new.get(h); print("478 check", h, "avail:", avail(p) if p else None)
# CL TBD titles
for p in cl_new.values():
    if 'To Be Discontinued' in p['title']: print("CL TBD:", p['title'], "avail:", avail(p))
