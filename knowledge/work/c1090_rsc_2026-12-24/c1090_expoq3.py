import json, glob, re
rows = []
for f in sorted(glob.glob('/home/hatch/workspace/sotd/sotd_20*_full.json')):
    rows.extend(json.load(open(f)))
def s(v):
    return v if isinstance(v, str) else ''
any_rsc = [r for r in rows if any(re.search(r'\bRSC\b', s(r.get(k)), re.I) for k in ('brush','razor','soap','aftershave','fragrance','notes','bowl','preshave'))]
print("=== corpus RSC in any text field:", len(any_rsc), "===")
for r in any_rsc:
    print(r.get('thread_date'), r.get('author'), '| brush:', (r.get('brush') or '')[:100])
trav = [r for r in rows if 'traveler' in s(r.get('brush')).lower()]
print("\n=== 'traveler' in brush field:", len(trav), "===")
for r in trav:
    print(r.get('thread_date'), r.get('author'), '|', r.get('brush'))
ora = [r for r in rows if 'on the road again' in s(r.get('brush')).lower()]
print("\n=== 'on the road again' in brush field:", len(ora), "===")
for r in ora:
    print(r.get('thread_date'), r.get('author'), '|', r.get('brush'))
# full notes of 2026-10-25 row (3D print mention)
exp = [r for r in rows if r.get('author') == 'expoqeteer']
for r in exp:
    if r.get('thread_date','').startswith('2026-10-25'):
        print("\n=== FULL 2026-10-25 ROW notes ===")
        print(r.get('notes'))
        print("brush:", r.get('brush'))
# also 2026-10-27 row (EoLG-6) full notes - check for RSC/Red context
for r in exp:
    if r.get('thread_date','').startswith('2026-10-27'):
        print("\n=== FULL 2026-10-27 ROW notes ===")
        print(r.get('notes'))
