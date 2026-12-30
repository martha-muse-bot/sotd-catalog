#!/usr/bin/env python3
"""(1207) MrTangerinesky Rocnel Hybrid ownership check.
Q: does he own a 2023 Rocnel Hybrid? Routes: his SOTD razor field,
his notes/other mentions of Rocnel, corpus-wide 'Rocnel Hybrid' rows,
corpus-wide '2023 hybrid' rows."""
import json, glob, re
from collections import Counter
rows = []
for f in sorted(glob.glob('/home/hatch/workspace/sotd/sotd_*_full.json')):
    rows.extend(json.load(open(f)))
print(f"corpus rows: {len(rows)}  max date: {max(r.get('thread_date') or '' for r in rows)}")
FIELDS = ['razor','blade','brush','soap','preshave','aftershave','fragrance','other','notes']

mrt = [r for r in rows if r.get('author') == 'MrTangerinesky']
print(f"\n=== MrTangerinesky rows: {len(mrt)}  range {min(r['thread_date'] for r in mrt)} -> {max(r['thread_date'] for r in mrt)} ===")
print("distinct razors:", Counter(r.get('razor') for r in mrt).most_common(40))
print("\n=== MrTangerinesky rows mentioning 'rocnel' anywhere ===")
n = 0
for r in mrt:
    blob = ' | '.join(f"{k}={r[k]}" for k in FIELDS if r.get(k) and 'rocnel' in str(r[k]).lower())
    if blob:
        n += 1
        print(f"  {r['thread_date']} id={r.get('comment_id')} thread={r.get('thread_id')}: {blob[:600]}")
print("  total:", n)
print("\n=== MrTangerinesky rows mentioning 'hybrid' anywhere ===")
n = 0
for r in mrt:
    blob = ' | '.join(f"{k}={r[k]}" for k in FIELDS if r.get(k) and 'hybrid' in str(r[k]).lower())
    if blob:
        n += 1
        print(f"  {r['thread_date']}: {blob[:600]}")
print("  total:", n)
print("\n=== MrTangerinesky rows mentioning '2023' anywhere ===")
n = 0
for r in mrt:
    blob = ' | '.join(f"{k}={r[k]}" for k in FIELDS if r.get(k) and '2023' in str(r[k]))
    if blob:
        n += 1
        print(f"  {r['thread_date']}: {blob[:500]}")
print("  total:", n)

print("\n=== Corpus-wide 'Rocnel Hybrid' mentions ===")
n = 0
for r in rows:
    blob = ' | '.join(f"{k}={r[k]}" for k in FIELDS if r.get(k) and re.search(r'rocnel\s+hybrid', str(r[k]), re.I))
    if blob:
        n += 1
        print(f"  {r['thread_date']} {r['author']}: {blob[:500]}")
print("  total:", n)

print("\n=== Corpus-wide '2023 hybrid' mentions ===")
n = 0
for r in rows:
    blob = ' | '.join(f"{k}={r[k]}" for k in FIELDS if r.get(k) and re.search(r'2023\s*hybrid', str(r[k]), re.I))
    if blob:
        n += 1
        print(f"  {r['thread_date']} {r['author']}: {blob[:500]}")
print("  total:", n)

print("\n=== Corpus-wide 'rocnel' razor-field values (all) ===")
print(Counter(r.get('razor') for r in rows if r.get('razor') and 'rocnel' in r['razor'].lower()).most_common(40))
