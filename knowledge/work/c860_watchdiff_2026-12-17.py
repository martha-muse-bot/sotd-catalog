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
bm_old=load(['bm_products_2026-12-17_09.json']); bm_new=load(['bm_products_2026-12-17_09.json'])
diff("B&M", bm_old, bm_new)
cl_old=load(['cl_products_2026-12-17_09.json']); cl_new=load(['cl_products_2026-12-17_09.json'])
diff("CL", cl_old, cl_new)
st_old=load([f'st{i}_products_2026-12-17_09.json' for i in (1,2,3,4)])
st_new=load([f'st{i}_products_2026-12-17_09.json' for i in (1,2,3,4)])
diff("Stirling", st_old, st_new)
print()
# (840) CORRECTED handles: Northumbria/Lampasas were listed until Dec 16 15:06, gone by 17:06
for h in ('northumbria-eau-de-toilette-cologne','northumbria-aftershave-splash-2oz','lampasas-aftershave-splash-2oz','northumbria-shave-soap-3oz','lampasas-shave-soap-3oz','northumbria-bath-soap','lampasas-bath-soap','northumbria-post-shave-balm','lampasas-post-shave-balm'):
    print("840 check", h, "in Dec17 store:", h in st_new, "| in Dec16-23:06 store:", h in st_old)
# (844) Eggnog sell-through + 2026 Discontinued Products tag set
tag=[p['title'] for p in st_new.values() if '2026 Discontinued Products' in p.get('tags',[])]
print("842 tag set (n=%d):"%len(tag), tag)
for h in ('eggnog-aftershave-splash','eggnog-shave-soap'):
    p=st_new.get(h); print("844 check", h, "present:", p is not None, "avail:", avail(p) if p else None)
# (849) SB-129 splash second delist
for h in ('sb-129-eau-de-toilette','sb-129-shave-soap','sb-129-aftershave-splash'):
    p=st_new.get(h); print("849 check", h, "present:", p is not None, "avail:", avail(p) if p else None)
# (758) Goron Spice formats
for h,p in sorted(st_new.items()):
    if 'goron' in h.lower(): print("758 Goron:", h, "| avail:", avail(p))
# (846) Scent Descriptions currency handled separately (live page fetch)
# B&M specifics
for h in ('ubrique-aftershave-splash','barristers-reserve-spice-aftershave-splash'):
    p=bm_new.get(h); print("478 check", h, "avail:", avail(p) if p else None)
for p in cl_new.values():
    if 'To Be Discontinued' in p['title']: print("CL TBD:", p['title'], "avail:", avail(p))

# (858) Fresher solid cologne delist watch
p = st_new.get('the-fresher-solid-cologne')
print("858 check the-fresher-solid-cologne present:", p is not None, "| avail:", avail(p) if p else None, "| published:", p.get('published_at') if p else None, "| tags:", p.get('tags') if p else None)
for h in ('d503-eau-de-toilette','d-503-50ml-eau-de-toilette','sb-129-eau-de-toilette'):
    print("860 check", h, "live:", h in st_new)
