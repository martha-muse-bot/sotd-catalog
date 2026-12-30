import json, glob
rows = []
for f in sorted(glob.glob('/home/hatch/workspace/sotd/sotd_20*_full.json')):
    rows.extend(json.load(open(f)))
print("--- FredBikes9876 rows mentioning Summer Break / ROTY / raspberry / puck ---")
for r in rows:
    if r.get('author')=='FredBikes9876':
        blob = ' '.join(str(v) for v in r.values() if isinstance(v,str)).lower()
        if any(k in blob for k in ('summer break','roty','rookie','raspberry','puck')):
            print(json.dumps({k:r.get(k,'') for k in ('thread_date','soap','fragrance','notes')}, ensure_ascii=False)[:2500])
            print('-'*80)
print("--- FredBikes9876 total rows:", sum(1 for r in rows if r.get('author')=='FredBikes9876'))
print("--- all authors with 'ROTY 2025' in soap field ---")
import collections
c = collections.Counter()
for r in rows:
    if 'roty 2025' in str(r.get('soap','')).lower():
        c[r.get('author')] += 1
print(c)
