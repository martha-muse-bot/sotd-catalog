#!/usr/bin/env python3
"""Audit: are the 2,541 'Wild West' brush rows single-brush or multi-brush dumps?"""
import json, glob, re
from collections import Counter
rows = []
for f in sorted(glob.glob('/home/hatch/workspace/sotd/sotd_2016_full.json')) + \
         sorted(glob.glob('/home/hatch/workspace/sotd/sotd_20*_full.json')):
    data = json.load(open(f))
    if isinstance(data, dict):
        data = data.get('entries') or data.get('rows') or []
    for r in data:
        b = r.get('brush') or ''
        if re.search(r'wwbw|wild west brushworks?', b, re.I):
            rows.append(r)
print("brush-field rows:", len(rows))
print("contain '|':", sum(1 for r in rows if '|' in (r.get('brush') or '')))
print("contain 'Post:':", sum(1 for r in rows if 'Post:' in (r.get('brush') or '')))
print("len>200:", sum(1 for r in rows if len(r.get('brush') or '') > 200))
print("len distribution:", Counter(min(len(r.get('brush') or '')//50*50, 400) for r in rows))
print("\n--- sample intertextonics rows ---")
n=0
for r in rows:
    if r.get('author')=='intertextonics' and n<4:
        print(repr(r.get('brush'))[:400], '|', r.get('thread_date'))
        n+=1
print("\n--- sample Terciel1976 rows ---")
n=0
for r in rows:
    if r.get('author')=='Terciel1976' and n<4:
        print(repr(r.get('brush'))[:400], '|', r.get('thread_date'))
        n+=1
print("\n--- sample Madflava81 rows ---")
n=0
for r in rows:
    if r.get('author')=='Madflava81' and n<4:
        print(repr(r.get('brush'))[:400], '|', r.get('thread_date'))
        n+=1
