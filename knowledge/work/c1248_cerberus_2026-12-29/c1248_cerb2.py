import json
prods={}
for pg in (1,2,3):
    d=json.load(open(f'oumo_products_p{pg}.json'))
    for p in d.get('products',[]): prods[p['handle']]=p
p=prods['oumo-lab-cerberus']
print("OPTIONS:", json.dumps(p.get('options'), indent=1))
print("\nPRICE BY KNOT (Bulb/2):")
for v in p['variants']:
    if v.get('option2')=='Bulb' and str(v.get('option3'))=='2':
        print(f"  {v.get('option1'):10s} ${v.get('price')} avail={v.get('available')}")
print("\nPRICE BY OPTION3 (Manchuria Bulb):")
for v in p['variants']:
    if v.get('option1')=='Manchuria' and v.get('option2')=='Bulb':
        print(f"  opt3={v.get('option3')} ${v.get('price')} avail={v.get('available')}")
print("\nSOLD-OUT VARIANTS across all 29:")
for h,q in sorted(prods.items()):
    if 'cerberus' not in h: continue
    for v in q['variants']:
        if not v.get('available'):
            print(f"  {h} :: {v.get('title')} ${v.get('price')}")
print("\nIMAGE COUNTS per listing (Beacon #1 vs others):")
for h in ['oumo-lab-cerberus','oumo-lab-cerberus-beacon-tower-2','oumo-lab-cerberus-the-sovereigns-staff-shaving-brush-2']:
    print(" ", h, len(prods[h].get('images',[])))
print("\nBody identical across all 29?")
import re, html
def bodytext(q):
    return ' '.join(html.unescape(re.sub('<[^>]+>',' ',q.get('body_html') or '')).split())
b0=bodytext(prods['oumo-lab-cerberus'])
for h,q in sorted(prods.items()):
    if 'cerberus' in h:
        print(" ", h, 'same-body' if bodytext(q)==b0 else 'DIFFERS')
print("\n--- 'Sharp:' occurrences in knot-listing bodies ---")
for h,q in sorted(prods.items()):
    bt=bodytext(q)
    if 'Sharp:' in bt:
        print(f"  {h}: {bt[bt.find('Sharp:')-40:bt.find('Sharp:')+120]!r}")
