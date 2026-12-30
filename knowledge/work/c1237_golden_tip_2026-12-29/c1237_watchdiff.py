import json, os, re, html
NEW='/home/hatch/workspace/sotd/knowledge/work/c1237_golden_tip_2026-12-29'
OLD='/home/hatch/workspace/sotd/knowledge/work/c1235_kirin_census_2026-12-29'
def load(d,f):
    try: return {p['handle']:p for p in json.load(open(os.path.join(d,f)))['products']}
    except Exception as e: print(f'load fail {f}: {e}'); return {}
def load_oumo(d):
    out={}
    for pg in (1,2,3,4):
        p=os.path.join(d,f'oumo_products_p{pg}.json')
        if os.path.exists(p):
            try: out.update({x['handle']:x for x in json.load(open(p)).get('products',[])})
            except Exception as e: print('oumo load fail',p,e)
    return out
o,n=load_oumo(OLD),load_oumo(NEW)
print(f"OUMO: old {len(o)} / new {len(n)}")
for h in sorted(set(o)-set(n)): print(f"  DELISTED: {h!r} | {o[h]['title']!r} | created {o[h]['created_at']} | was avail {o[h]['variants'][0].get('available')}")
for h in sorted(set(n)-set(o)): print(f"  ADDED: {h!r} | {n[h]['title']!r} | created {n[h]['created_at']}")
for h in sorted(set(o)&set(n)):
    ov,nv=o[h]['variants'][0],n[h]['variants'][0]
    if ov.get('available')!=nv.get('available') or ov.get('price')!=nv.get('price'):
        print(f"  FLIP {h}: {ov.get('available')}->{nv.get('available')} ${ov.get('price')}->${nv.get('price')} | {o[h]['title']!r}")
# ---- (1237) Golden Tip ----
for h,p in sorted(n.items()):
    t=p['title'].lower()
    if 'golden' in t or 'x-1' in t or 'x-2' in t or t.startswith('x-'):
        print(f"  X-LINE {h!r} | {p['title']!r} | created {p['created_at']} | updated {p['updated_at']} | avail {[v.get('available') for v in p['variants']]} | prices {sorted(set(v.get('price') for v in p['variants']))}")
        body=html.unescape(re.sub('<[^>]+>',' ',p.get('body_html') or ''))
        body=' '.join(body.split())
        print(f"    BODY: {body[:1500]}")
# 2026 knots state
for h,p in sorted(n.items()):
    t=p['title'].lower()
    if any(k in t for k in ('epoch','elixir','zhuque')):
        print(f"  2026-KNOT {h!r} | {p['title']!r} | created {p['created_at']} | avail {p['variants'][0].get('available')} | updated {p['updated_at']}")
# ---- standing watches ----
for f in ['bm_products.json','cl_products.json','wwbw_products.json','st_p1.json','st_p2.json','st_p3.json','st_p4.json']:
    oo,nn=load(os.path.join(OLD,'watches'),f),load(os.path.join(NEW,'watches'),f)
    print(f"== {f}: old {len(oo)} / new {len(nn)}")
    if not oo or not nn: continue
    flips=[]
    for h in set(oo)|set(nn):
        if h not in oo: flips.append((h,'ADDED',nn[h]['title']))
        elif h not in nn: flips.append((h,'REMOVED',oo[h]['title']))
        else:
            ov,nv=oo[h]['variants'][0],nn[h]['variants'][0]
            if ov.get('available')!=nv.get('available') or ov.get('price')!=nv.get('price'):
                flips.append((h,f"{ov.get('available')}->{nv.get('available')} ${ov.get('price')}->${nv.get('price')}",oo[h]['title']))
    print("  flips:", len(flips))
    for x in flips: print("   ", x)
    if f=='bm_products.json':
        av=sum(1 for p in nn.values() if p['variants'][0].get('available'))
        print(f"  B&M available (first-variant): {av}/{len(nn)}")
        print(f"  B&M shared updated_at: {sorted(set(p.get('updated_at') for p in nn.values()))[:2]}")
    if f=='wwbw_products.json':
        av=[p['title'] for p in nn.values() if p['variants'][0].get('available')]
        print(f"  WWBW available ({len(av)}): {av}")
    if f=='cl_products.json':
        tbd=[p['title'] for p in nn.values() if 'To Be Discontinued' in p['title']]
        print(f"  CL TBD titles: {tbd}")
    if f.startswith('st_'):
        print(f"  Stirling page total: {len(nn)}")
