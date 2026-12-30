import json
OLD='/home/hatch/workspace/sotd/knowledge/work/c1190_stirling_oil_census_2026-12-28/watches'
NEW='/home/hatch/workspace/sotd/knowledge/work/c1196_stirling_balm_census_2026-12-28/watches'
def load(p):
    d=json.load(open(p)); return {x['id']:x for x in d['products']}
for name in ('bm_products.json','cl_products.json','wwbw_products.json'):
    o=load(f'{OLD}/{name}'); n=load(f'{NEW}/{name}')
    flips=[]
    for pid in sorted(set(o)|set(n)):
        a,b=o.get(pid),n.get(pid)
        if a is None: flips.append((pid,'ADDED',b['title'])); continue
        if b is None: flips.append((pid,'REMOVED',a['title'])); continue
        va=[v.get('available') for v in a['variants']]; vb=[v.get('available') for v in b['variants']]
        pa=[v.get('price') for v in a['variants']]; pb=[v.get('price') for v in b['variants']]
        if va!=vb or pa!=pb: flips.append((pid,'CHANGED',a['title'],va,vb,pa,pb))
    print(f"{name}: old {len(o)} new {len(n)} flips {len(flips)}")
    for f in flips: print("   ",f)
    # B&M summary counts
    if name=='bm_products.json':
        def avail(d): return sum(1 for x in d.values() if any(v.get('available') for v in x['variants']))
        print(f"   B&M available(old/new): {avail(o)}/{avail(n)}")
    if name=='wwbw_products.json':
        def avail(d): return sum(1 for x in d.values() if any(v.get('available') for v in x['variants']))
        print(f"   WWBW available(old/new): {avail(o)}/{avail(n)}")
