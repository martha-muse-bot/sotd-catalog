import json, glob, re, collections
rows = []
for f in sorted(glob.glob('/home/hatch/workspace/sotd/sotd_20*_full.json')):
    rows.extend(json.load(open(f)))
print("corpus:", len(rows), "max date:", max(r.get('thread_date','') for r in rows))
# find rows mentioning rookie-of-the-year / ROTY in any field
pat = re.compile(r'rookie of the year|roty', re.I)
hits = []
for r in rows:
    blob = ' '.join(str(v) for k,v in r.items() if k not in ('notes',) for v in ([v] if isinstance(v,str) else []))
    if pat.search(blob):
        hits.append(r)
print("ROTY-ish rows:", len(hits))
# restrict to 2025-labeled ones
y25 = [r for r in hits if '2025' in ' '.join(str(v) for v in r.values() if isinstance(v,str))]
print("with 2025 in any field:", len(y25))
# print all rows whose soap or fragrance field mentions 2025 + rookie/roty
def fields(r):
    return {k: r.get(k,'') for k in ('soap','aftershave','fragrance','brush','razor','blade','author','thread_date')}
for r in y25:
    s = ' '.join(str(r.get(k,'')) for k in ('soap','aftershave','fragrance'))
    if '2025' in s and pat.search(s):
        print(json.dumps(fields(r), ensure_ascii=False))
