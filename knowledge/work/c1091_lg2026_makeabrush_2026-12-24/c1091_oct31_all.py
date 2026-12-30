import json, glob, re
rows=[]
for f in sorted(glob.glob('/home/hatch/workspace/sotd/sotd_20*_full.json')):
    with open(f) as fh: rows.extend(json.load(fh))
o31=[r for r in rows if r.get('thread_date')=='2026-10-31']
print("2026-10-31 rows:", len(o31))
for r in sorted(o31, key=lambda x: x.get('author','')):
    n=(r.get('notes') or '')
    chal = bool(re.search(r'make a brush|daily challenge|special challenge', n, re.I))
    print(f"{r.get('author'):22s} chal={int(chal)} | BRUSH: {(r.get('brush') or '')[:100]}")
print()
print("--- 'Pure Bliss' knot rows (all years, brush field):")
pb=[r for r in rows if 'pure bliss' in (r.get('brush') or '').lower()]
print("count:", len(pb))
import collections
print(collections.Counter((r.get('brush') or '')[:60] for r in pb).most_common(12))
print("--- authors using Pure Bliss knot:")
print(collections.Counter(r.get('author') for r in pb).most_common(12))
