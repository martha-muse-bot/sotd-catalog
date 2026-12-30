import json, os
OLD='/home/hatch/workspace/sotd/knowledge/work/c1207_menthol_std_watches_2026-12-28/watches'
NEW='/home/hatch/workspace/sotd/knowledge/work/c1208_rocnel_hybrid_mrt_2026-12-28/watches'
def load(d,f):
    try: return {p['handle']:p for p in json.load(open(os.path.join(d,f)))['products']}
    except Exception as e: print(f'load fail {f}: {e}'); return {}
for f in ['bm_products.json','cl_products.json','wwbw_products.json','st_p1.json','st_p2.json','st_p3.json','st_p4.json']:
    o,n=load(OLD,f),load(NEW,f)
    print(f"== {f}: old {len(o)} / new {len(n)}")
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
    if f=='bm_products.json':
        av=sum(1 for p in n.values() if p['variants'][0].get('available'))
        print(f"  B&M available (first-variant basis): {av}/{len(n)}")
        print(f"  B&M shared updated_at: {sorted(set(p.get('updated_at') for p in n.values()))[:3]}")
    if f=='wwbw_products.json':
        av=[p['title'] for p in n.values() if p['variants'][0].get('available')]
        print(f"  WWBW available ({len(av)}): {av}")
    if f=='cl_products.json':
        tbd=[p['title'] for p in n.values() if 'To Be Discontinued' in p['title']]
        print(f"  CL TBD titles: {tbd}")
        print(f"  CL prices: {[(p['title'], p['variants'][0].get('price')) for p in n.values() if 'EdT' in p['title'] or 'Eau' in p['title']][:12]}")
