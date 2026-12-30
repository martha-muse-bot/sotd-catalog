import json, os
OLD='/home/hatch/workspace/sotd/knowledge/work/c1168_stirling_barbershop_oil_2026-12-27/watches'
NEW='/home/hatch/workspace/sotd/knowledge/work/c1198_stirling_psbalm_census_2026-12-28/watches'
def load(d,f):
    try: return {p['handle']:p for p in json.load(open(os.path.join(d,f)))['products']}
    except Exception as e: return {}
for f in ['bm_products.json','cl_products.json','wwbw_products.json','st_p1.json','st_p2.json']:
    o,n=load(OLD,f),load(NEW,f)
    print(f"== {f}: old {len(o)} products / new {len(n)}")
    if not o or not n: continue
    flips=[]
    for h in set(o)|set(n):
        if h not in o: flips.append((h,'ADDED',n[h]['title']))
        elif h not in n: flips.append((h,'REMOVED',o[h]['title']))
        else:
            ov=o[h]['variants'][0]; nv=n[h]['variants'][0]
            if ov.get('available')!=nv.get('available') or ov.get('price')!=nv.get('price'):
                flips.append((h,f"{ov.get('available')}->{nv.get('available')} ${ov.get('price')}->${nv.get('price')}",o[h]['title']))
    print("  flips:", len(flips))
    for x in flips: print("   ", x)
    # B&M-style counts
    if f=='bm_products.json':
        av=sum(1 for p in n.values() if p['variants'][0].get('available'))
        print(f"  B&M available: {av}/{len(n)}")
    if f=='wwbw_products.json':
        av=[p['title'] for p in n.values() if p['variants'][0].get('available')]
        print(f"  WWBW available ({len(av)}): {av}")
    if f=='cl_products.json':
        tbd=[p['title'] for p in n.values() if 'To Be Discontinued' in p['title']]
        print(f"  CL TBD titles: {tbd}")
