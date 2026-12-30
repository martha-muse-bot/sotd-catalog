import json, re, html
prods={}
for pg in (1,2,3):
    d=json.load(open(f'oumo_products_p{pg}.json'))
    for p in d.get('products',[]): prods[p['handle']]=p
cerb=sorted([p for p in prods.values() if 'cerberus' in p['handle']], key=lambda x:x['created_at'])
nums=[int(re.search(r'#(\d+)$',p['title']).group(1)) for p in cerb]
print("numbers present:", nums)
print("missing in 1..max:", [n for n in range(1,max(nums)+1) if n not in nums])
p=cerb[0]
print("\n=== BODY of first listing ===")
body=html.unescape(re.sub('<[^>]+>',' ',p.get('body_html') or ''))
print(' '.join(body.split()))
print("\n=== variant options ===")
opts={}
for v in p['variants']:
    opts.setdefault('option1',set()).add(v.get('option1'))
    opts.setdefault('option2',set()).add(v.get('option2'))
    opts.setdefault('option3',set()).add(v.get('option3'))
for k,v in opts.items(): print(k, sorted(v, key=str))
print("\n=== variant titles sample ===")
for v in p['variants'][:8]: print(' ', v.get('title'), v.get('price'), v.get('available'))
print("\n=== do all 29 share identical variant sets? ===")
sig0={(v.get('option1'),v.get('option2'),v.get('option3'),v.get('price')) for v in cerb[0]['variants']}
for q in cerb[1:]:
    sig={(v.get('option1'),v.get('option2'),v.get('option3'),v.get('price')) for v in q['variants']}
    print(q['handle'], 'identical-variants' if sig==sig0 else 'DIFFERS')
print("\n=== images count ===", len(p.get('images',[])))
print("first image src:", (p.get('images') or [{}])[0].get('src'))
print("\n=== tags across all ===", sorted(set(t for q in cerb for t in q.get('tags',[]))))
print("=== product_type across all ===", sorted(set(q.get('product_type','') for q in cerb)))
