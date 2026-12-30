#!/usr/bin/env python3
"""(1031) WWBW census: every row mentioning WWBW in any field, full-row dump."""
import json, glob, re
rows = []
for f in sorted(glob.glob('/home/hatch/workspace/sotd/sotd_2016_full.json')) + \
         sorted(glob.glob('/home/hatch/workspace/sotd/sotd_20*_full.json')):
    try:
        data = json.load(open(f))
    except Exception as e:
        print("SKIP", f, e); continue
    if isinstance(data, dict):
        data = data.get('entries') or data.get('rows') or []
    for r in data:
        blob = json.dumps(r)
        if re.search(r'wwbw', blob, re.I):
            rows.append((f.split('/')[-1], r))
print(f"total WWBW-mention rows: {len(rows)}")
for fn, r in rows:
    print("=" * 100)
    print(fn, json.dumps(r, ensure_ascii=False)[:2000])
