import json, os, subprocess
NEW='/home/hatch/workspace/sotd/knowledge/work/c1212_sparrow_s1_census_2026-12-28/watches'
OLD='/home/hatch/workspace/sotd/knowledge/work/c1223_bm_edt_reprice_2026-12-28/watches'
def load(d,f):
    try: return {p['handle']:p for p in json.load(open(os.path.join(d,f)))['products']}
    except Exception as e: print(f'load fail {f}: {e}'); return {}
# ---- (1214) Leviathan EdT detail, old vs new ----
for label, d in [('OLD(c1223, 19:06)', OLD), ('NEW(c1212, 21:06)', NEW)]:
    bm = load(d, 'bm_products.json')
    print(f'== {label} ==')
    for h, p in bm.items():
        if 'leviathan' in h and ('toilette' in h or 'edt' in h or 'eau' in h):
            print(f" handle={h} title={p['title']!r} created={p['created_at']} updated={p['updated_at']}")
            for v in p['variants']:
                print(f"   variant title={v['title']!r} price=${v['price']} avail={v['available']} sku={v.get('sku')!r} grams={v.get('grams')} compare_at={v.get('compare_at_price')}")
            print(f"   body_html snippet: {p.get('body_html','')[:400]!r}")
            print(f"   tags: {p.get('tags')}")
    # also any other leviathan EdT-ish products
    for h, p in bm.items():
        if 'leviathan' in h and 'toilette' not in h and 'eau' not in h and 'edt' not in h:
            pass
# ---- watch diff ----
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
    if f.startswith('st_'):
        tot = sum(len(v) for v in [n])
        print(f"  Stirling page total: {len(n)}")
