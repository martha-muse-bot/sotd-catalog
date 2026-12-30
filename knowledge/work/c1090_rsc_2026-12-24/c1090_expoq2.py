import json, glob, re, collections
rows = []
for f in sorted(glob.glob('/home/hatch/workspace/sotd/sotd_20*_full.json')):
    rows.extend(json.load(open(f)))
exp = [r for r in rows if r.get('author') == 'expoqeteer']
# 'Red' mentions in expoqeteer's notes
for kw in ['Red', '3D print', '3D-print', 'printer', 'LEGO', 'Lego', 'lego', 'Make a Brush', 'make a brush']:
    hits = [r for r in exp if kw.lower() in (r.get('notes') or '').lower()]
    print(f"=== '{kw}': {len(hits)} rows ===")
    for r in hits[:8]:
        print(' ', r.get('thread_date'), '|', (r.get('notes') or '')[:220].replace('\n',' '))
# corpus-wide: RSC in ANY field
any_rsc = [r for r in rows if any(re.search(r'\bRSC\b', (r.get(k) or ''), re.I) for k in ('brush','razor','soap','aftershave','fragrance','notes','bowl','preshave','other'))]
print("\n=== corpus RSC in any field:", len(any_rsc), "===")
for r in any_rsc:
    print(r.get('thread_date'), r.get('author'), '| brush:', (r.get('brush') or '')[:100])
# corpus-wide: "The Traveler" brush strings
trav = [r for r in rows if 'traveler' in (r.get('brush') or '').lower()]
print("\n=== 'traveler' in brush field:", len(trav), "===")
for r in trav:
    print(r.get('thread_date'), r.get('author'), '|', r.get('brush'))
# "On the Road Again" brush strings
ora = [r for r in rows if 'on the road again' in (r.get('brush') or '').lower()]
print("\n=== 'on the road again' in brush field:", len(ora), "===")
for r in ora:
    print(r.get('thread_date'), r.get('author'), '|', r.get('brush'))
