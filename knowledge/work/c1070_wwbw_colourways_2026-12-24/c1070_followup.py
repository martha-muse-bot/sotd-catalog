#!/usr/bin/env python3
"""(1070) follow-up: author/string detail for the 13 attested titles; BT/OT
bodies from the store feed; PBJ vs Creamsicle listing dates; Monsoon rows."""
import json, re, glob
from collections import Counter

BASE = '/home/hatch/workspace/sotd/knowledge/work/c1070_wwbw_colourways_2026-12-24'
store = json.load(open(f'{BASE}/watches/wwbw_products.json'))
prods = store['products']

print("== BT/OT + Tux Jack product bodies ==")
for p in prods:
    if 'Jack' in p['title']:
        body = re.sub(r'<[^>]+>', ' ', p.get('body_html') or '').strip()
        body = re.sub(r'\s+', ' ', body)
        print(f"  {p['title']!r} created {p['created_at'][:10]} price "
              f"{p['variants'][0].get('price')} avail={p['variants'][0].get('available')}")
        print(f"    body: {body[:400]!r}")
        print(f"    images: {[i.get('src','')[-60:] for i in p.get('images', [])][:2]}")

print("\n== Polyrhthm vs Polyrhythm bodies ==")
for p in prods:
    if 'Polyr' in p['title']:
        body = re.sub(r'<[^>]+>', ' ', p.get('body_html') or '').strip()
        body = re.sub(r'\s+', ' ', body)
        print(f"  {p['title']!r} created {p['created_at'][:10]} handle={p.get('handle')}")
        print(f"    body: {body[:300]!r}")

rows = []
for f in sorted(glob.glob('/home/hatch/workspace/sotd/sotd_20*_full.json')):
    rows.extend(json.load(open(f)))
WW = re.compile(r'wild[\s\-]?west|wwbw', re.I)
wwb = [r for r in rows if r.get('brush') and WW.search(r['brush'])]

def show(title, pat):
    rs = [r for r in wwb if pat.search(r['brush'])]
    print(f"\n== {title}: {len(rs)} rows ==")
    print("  authors:", Counter(r.get('author') for r in rs).most_common())
    print("  distinct strings:")
    for s, c in Counter(r['brush'] for r in rs).most_common(12):
        print(f"    {c:4d}  {s!r}")
    dates = sorted(r.get('thread_date', '') for r in rs if r.get('thread_date'))
    if dates:
        print(f"  span: {dates[0]} -> {dates[-1]}")

show('Tux', re.compile(r'\btux\b', re.I))
show('Ecto', re.compile(r'\becto\b', re.I))
show('Enceladus', re.compile(r'\benceladus\b', re.I))
show('Amethyst', re.compile(r'\bamethyst\b', re.I))
show('Monsoon', re.compile(r'\bmonsoon\b', re.I))
show('Milky Way', re.compile(r'\bmilky[\s\-]+way\b', re.I))
show('Dulce', re.compile(r'\bdulce\b', re.I))
show('Sioux', re.compile(r'\bsioux\b', re.I))
show('Invasion', re.compile(r'\binvasion\b', re.I))
show('Copper King', re.compile(r'\bcopper[\s\-]+king\b', re.I))
show('Kokopelli', re.compile(r'\bkokopelli\b', re.I))
show('Creamsicle', re.compile(r'\bcreamsicle\b', re.I))
show('PBJ', re.compile(r'\bpbj\b', re.I))

# Sioux 2026 rows specifically
print("\n== Sioux rows in 2026 ==")
for r in wwb:
    if re.search(r'\bsioux\b', r['brush'], re.I) and (r.get('thread_date') or '') >= '2026-01-01':
        print(f"  {r.get('thread_date')} {r.get('author')}: {r['brush']!r}")

# Monsoon: any 'Monsoon Sky' anywhere in corpus?
print("\n== 'Monsoon Sky' corpus-wide ==")
ms = [r for r in rows if any(isinstance(r.get(f), str) and re.search(r'monsoon[\s\-]+sky', r[f], re.I)
                          for f in ('brush','soap','aftershave','razor','blade','fragrance','other','notes'))]
print(f"  rows: {len(ms)}")
for r in ms[:5]:
    print(f"  {r.get('thread_date')} {r.get('author')}: brush={r.get('brush')!r}")
