#!/usr/bin/env python3
"""(1031) Clean WWBW census: genuine single-brush rows only (brush field < 300 chars,
no 'Post:' den dumps); plus notes-only mentions."""
import json, glob, re
from collections import Counter
rows = []
for f in sorted(glob.glob('/home/hatch/workspace/sotd/sotd_2016_full.json')) + \
         sorted(glob.glob('/home/hatch/workspace/sotd/sotd_20*_full.json')):
    data = json.load(open(f))
    if isinstance(data, dict):
        data = data.get('entries') or data.get('rows') or []
    for r in data:
        if re.search(r'wwbw|wild west brushworks?', json.dumps(r), re.I):
            rows.append(r)
genuine = []
notes_only = []
for r in rows:
    b = r.get('brush') or ''
    if re.search(r'wwbw|wild west brushworks?', b, re.I) and len(b) < 300 and 'Post:' not in b:
        genuine.append(r)
    elif not re.search(r'wwbw|wild west brushworks?', b, re.I):
        notes_only.append(r)
print(f"raw mention rows: {len(rows)}; genuine brush rows: {len(genuine)}; notes/other-only: {len(notes_only)}")
print("genuine authors:", Counter(r.get('author') for r in genuine))
print("genuine per-year:", Counter((r.get('thread_date') or '')[:4] for r in genuine))
print("genuine date range:", min(r['thread_date'] for r in genuine), "->", max(r['thread_date'] for r in genuine))
print("\ndistinct genuine brush strings (%d):" % len(set(r['brush'] for r in genuine)))
for s in sorted(set(r['brush'] for r in genuine)):
    print(" -", s)
print("\nnotes-only rows:")
for r in notes_only:
    note = ((r.get('notes') or '')[:200]).replace('\n', ' ')
    other = json.dumps(r.get('other'))[:120] if r.get('other') else ''
    print(f" - {r.get('author')} {r.get('thread_date')}: notes={note!r} other={other}")
print("\n2025-2026 genuine rows:")
for r in genuine:
    if (r.get('thread_date') or '')[:4] in ('2025', '2026'):
        print(f" - {r.get('author')} {r.get('thread_date')}: {r.get('brush')!r}")
