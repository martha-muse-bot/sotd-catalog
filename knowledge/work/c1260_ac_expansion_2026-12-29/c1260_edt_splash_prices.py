#!/usr/bin/env python3
"""(1260) B&M EdT/splash price census vs c1258 baseline."""
import json, os
NEW='/home/hatch/workspace/sotd/knowledge/work/c1260_ac_expansion_2026-12-29/watches'
OLD='/home/hatch/workspace/sotd/knowledge/work/c1258_cdx_leviathan_sparrow_passion_2026-12-29/watches'
def load(d):
    return {p['handle']:p for p in json.load(open(os.path.join(d,'bm_products.json')))['products']}
o,n=load(OLD),load(NEW)
print(f"products old {len(o)} new {len(n)}")
def is_edt(p):
    t=(p['title']+' '+p['handle']).lower()
    return 'eau de toilette' in t or 'edt' in t or 'eau-de-toilette' in t
def is_splash(p):
    t=(p['title']+' '+p['handle']).lower()
    return 'splash' in t
for kind, fn in [('EdT', is_edt), ('Splash', is_splash)]:
    hs=sorted(set(o)|set(n), key=lambda h: (o.get(h) or n.get(h))['title'])
    print(f"== {kind} products ==")
    for h in hs:
        p = n.get(h) or o.get(h)
        if not fn(p): continue
        ov=o.get(h,{}).get('variants',[{}])[0] if o.get(h) else None
        nv=n.get(h,{}).get('variants',[{}])[0] if n.get(h) else None
        op=ov.get('price') if ov else 'ABSENT'
        np_=nv.get('price') if nv else 'ABSENT'
        oa=ov.get('available') if ov else '-'
        na=nv.get('available') if nv else '-'
        flag='  <-- PRICE CHANGE' if op!=np_ else ''
        print(f"  {p['title']!r} handle={h} ${op}({oa}) -> ${np_}({na}){flag}")
print("== ALL store-wide price changes (any variant) ==")
cnt=0
for h in set(o)|set(n):
    if h not in o or h not in n: continue
    for i,(ov,nv) in enumerate(zip(o[h]['variants'], n[h]['variants'])):
        if ov.get('price')!=nv.get('price'):
            print(f"  {o[h]['title']!r} v{i} ${ov.get('price')} -> ${nv.get('price')}")
            cnt+=1
print("  total variant price changes:", cnt)
