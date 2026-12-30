import json, re, html
prods={}
for pg in (1,2,3):
    d=json.load(open(f'oumo_products_p{pg}.json'))
    for p in d.get('products',[]): prods[p['handle']]=p
def bodytext(q):
    return ' '.join(html.unescape(re.sub('<[^>]+>',' ',q.get('body_html') or '')).split())
for h in ['manchuria-m-8-finest-two-band-badger-handtied-knot','tyrant-t-9-finest-two-band-badger-handtied-knot']:
    q=prods[h]
    bt=bodytext(q)
    i=bt.find('Specifications')
    print(f"--- {h}\n    title={q['title']!r} created={q['created_at']}")
    print("    variants:", [(v.get('title'), v.get('price'), v.get('available')) for v in q['variants']])
    print("    SPEC:", bt[i:i+500] if i>=0 else '(no Specifications section; first 400:) '+bt[:400])
# dataset census for cerberus
import glob
hits=[]
for f in sorted(glob.glob('/home/hatch/workspace/sotd/sotd_20*_full.json')):
    d=json.load(open(f))
    rows=d if isinstance(d,list) else d.get('rows',d.get('data',[]))
    for r in rows:
        s=json.dumps(r)
        if 'cerberus' in s.lower():
            hits.append((f, r))
print(f"\nDATASET 'cerberus' rows: {len(hits)}")
for f,r in hits[:20]:
    print(" ", f.split('/')[-1], json.dumps(r)[:400])
