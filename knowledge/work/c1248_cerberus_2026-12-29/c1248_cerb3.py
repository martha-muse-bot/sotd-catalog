import json, re, html
prods={}
for pg in (1,2,3):
    d=json.load(open(f'oumo_products_p{pg}.json'))
    for p in d.get('products',[]): prods[p['handle']]=p
def bodytext(q):
    return ' '.join(html.unescape(re.sub('<[^>]+>',' ',q.get('body_html') or '')).split())
# (1249) M-8 / T-9 spec tables
for h in ['manchuria-m-8','tyrant-t-9']:
    q=prods.get(h)
    if not q: print(h, "NOT IN FEED"); continue
    bt=bodytext(q)
    i=bt.find('Specifications')
    print(f"--- {h} | {q['title']!r} | variants: {sorted(set((v.get('option1'),v.get('price')) for v in q['variants']))}")
    print("   SPEC TABLE:", bt[i:i+600] if i>=0 else bt[:600])
# carry-says atom: any Cerberus entry?
atom=open('carry_says_atom.xml').read()
print("\nATOM contains 'Cerberus':", 'Cerberus' in atom, "| 'cerberus' lower:", 'cerberus' in atom.lower())
titles=re.findall(r'<title[^>]*>(.*?)</title>', atom, re.S)
print("atom titles (first 12):", [re.sub(r'\s+',' ',t).strip() for t in titles[:12]])
dates=re.findall(r'<published>(.*?)</published>', atom)
print("latest published dates:", dates[:5])
# any other 'cerberus' in feed (non-Oumo?) 
print("\nAll feed products mentioning cerberus:", [h for h in prods if 'cerberus' in h])
