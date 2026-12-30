import json, re, html, os
prods={}
for pg in (1,2,3):
    d=json.load(open(f'oumo_products_p{pg}.json'))
    for p in d.get('products',[]): prods[p['handle']]=p
print(f"feed total: {len(prods)}")
cerb=[p for p in prods.values() if 'cerberus' in p['title'].lower() or 'cerberus' in p['handle']]
print(f"Cerberus listings: {len(cerb)}")
for p in sorted(cerb, key=lambda x:x['created_at']):
    vs=p['variants']
    print(f"- {p['handle']!r}\n  title={p['title']!r}\n  created={p['created_at']} updated={p['updated_at']}\n  vendor={p.get('vendor')!r} type={p.get('product_type')!r} tags={p.get('tags')}\n  variants={len(vs)} prices={sorted(set(v['price'] for v in vs))} avail={sorted(set(v.get('available') for v in vs))}\n  opt1={vs[0].get('option1')} opt2={vs[0].get('option2')} opt3={vs[0].get('option3')}")
