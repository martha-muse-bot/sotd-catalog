import json, glob, re
rows = []
for f in sorted(glob.glob('/home/hatch/workspace/sotd/sotd_20*_full.json')):
    rows.extend(json.load(open(f)))
print("corpus:", len(rows), "max date:", max(r.get('thread_date','') for r in rows))

def fieldstr(r):
    parts = []
    for k in ('soap','aftershave','fragrance','brush','razor','blade'):
        v = r.get(k)
        if v:
            parts.append(f"{k}={v}")
    return " | ".join(parts)

# All ROTY 2022 rows (any field)
r22 = [r for r in rows if 'ROTY 2022' in str(r.get('soap','')) or 'ROTY 2022' in str(r.get('fragrance','')) or 'ROTY 2022' in str(r.get('aftershave',''))]
print("\nROTY 2022 rows:", len(r22))
from collections import Counter
print("by author:", Counter(r.get('author') for r in r22))
print("by year:", Counter(r.get('thread_date','')[:4] for r in r22))
for r in sorted(r22, key=lambda x: x.get('thread_date','')):
    print("\n===", r.get('thread_date'), r.get('author'))
    print("  ", fieldstr(r))
    n = str(r.get('notes','') or '')
    print("  NOTE:", n[:1200].replace('\n',' '))

# All str8_razor rows, any year
s8 = [r for r in rows if r.get('author') == 'str8_razor']
print("\n\nstr8_razor total rows:", len(s8))
for r in sorted(s8, key=lambda x: x.get('thread_date','')):
    n = str(r.get('notes','') or '')
    if re.search(r'roty|rookie|scent|summer break|kyle|rocket', n, re.I) or 'ROTY' in str(r.get('soap','')) or 'ROTY' in str(r.get('fragrance','')):
        print("\n===", r.get('thread_date'), "|", fieldstr(r))
        print("  NOTE:", n[:1000].replace('\n',' '))
