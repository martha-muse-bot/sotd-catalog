#!/usr/bin/env python3
"""(1031) WWBW breakdown: authors, brush-field vs notes-only, date range, handle names."""
import json, glob, re
from collections import Counter
rows = []
for f in sorted(glob.glob('/home/hatch/workspace/sotd/sotd_2016_full.json')) + \
         sorted(glob.glob('/home/hatch/workspace/sotd/sotd_20*_full.json')):
    data = json.load(open(f))
    if isinstance(data, dict):
        data = data.get('entries') or data.get('rows') or []
    for r in data:
        if re.search(r'wwbw|wild west brushworks', json.dumps(r), re.I):
            rows.append(r)
print(f"total rows mentioning WWBW/Wild West Brushworks: {len(rows)}")
print("authors:", Counter(r.get('author') for r in rows))
dates = sorted(r.get('thread_date') or '' for r in rows)
print("date range:", dates[0], "->", dates[-1])
brush_field = [r for r in rows if r.get('brush') and re.search(r'wwbw|wild west', r['brush'], re.I)]
print(f"brush-field rows: {len(brush_field)}; notes/other-only rows: {len(rows)-len(brush_field)}")
print("\ndistinct brush strings:")
for s in sorted(set(r['brush'] for r in brush_field if r.get('brush'))):
    print(" -", s)
print("\nnotes-only rows (author, date, note excerpt):")
for r in rows:
    if not (r.get('brush') and re.search(r'wwbw|wild west', r['brush'], re.I)):
        note = (r.get('notes') or '')[:220].replace('\n', ' ')
        print(f" - {r.get('author')} {r.get('thread_date')}: {note}")
print("\nper-year counts:", Counter((r.get('thread_date') or '')[:4] for r in rows))
