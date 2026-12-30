#!/usr/bin/env python3
"""(1235) Kirin vs Kirin-2 dataset census; (1231) Oumo 2026 knots first-attestation;
(1233) 'Oumo Classic' 2020-era naming (landreth01 rows).
Corpus: ~/workspace/sotd/sotd_20*_full.json (expect 242,991 rows, max 2026-12-20)."""
import json, re, glob
from collections import Counter, defaultdict

rows = []
for f in sorted(glob.glob('/home/hatch/workspace/sotd/sotd_20*_full.json')):
    rows += json.load(open(f))
print(f'corpus rows: {len(rows)}')
dates = sorted(r.get('thread_date') or r.get('date','') for r in rows if r.get('thread_date') or r.get('date'))
print(f'date range: {dates[0]} -> {dates[-1]}')
FIELDS = ['brush','razor','blade','soap','aftershave','fragrance','notes','other']

def census(name, pat, show_strings=True):
    brush_rows, all_rows = [], []
    for r in rows:
        hit = [f for f in FIELDS if isinstance(r.get(f), str) and pat.search(r[f])]
        if hit:
            all_rows.append((r, hit))
            if 'brush' in hit:
                brush_rows.append((r, hit))
    authors = Counter(r.get('author','?') for r,_ in brush_rows)
    d = sorted((r.get('thread_date') or r.get('date','')) for r,_ in brush_rows)
    print(f"\n=== {name}: brush-field {len(brush_rows)} rows / {len(authors)} authors; all-field {len(all_rows)} ===")
    print(f"  authors: {dict(authors.most_common(10))}")
    if d: print(f"  date range: {d[0]} -> {d[-1]}")
    if show_strings:
        seen = Counter(r.get('brush','') for r,_ in brush_rows)
        for s,c in seen.most_common(20):
            print(f"  x{c} {s!r}")
    other = Counter()
    for r, fs in all_rows:
        if 'brush' not in fs: other[tuple(fs)] += 1
    if other: print(f"  non-brush field combos: {dict(other.most_common(6))}")
    return brush_rows, all_rows

# Kirin: exclude 'kirinite' (Brad Sears resin material) — negative lookahead
census('Kirin (all, excl. kirinite)', re.compile(r'kirin(?!ite)', re.I))
census('Kirin-2 / Kirin 2', re.compile(r'kirin[\s\-]?2\b', re.I))
census('Kirin bare (no -2)', re.compile(r'\bkirin\b(?!-?2)', re.I))
census('Kilin (maker typo)', re.compile(r'kilin', re.I))
# 2026 knots (1231)
for k in ['Epoch','Elixir','X-1','Zhuque']:
    census(f'2026 knot: {k}', re.compile(r'\b'+re.escape(k.lower())+r'\b', re.I), show_strings=False)
census('X-1 bare (all fields)', re.compile(r'\bx-1\b', re.I), show_strings=False)
# (1233) Oumo Classic 2020-era: landreth01 rows
print("\n=== (1233) landreth01 'classic' brush rows ===")
lr = [r for r in rows if r.get('author')=='landreth01' and isinstance(r.get('brush'),str) and re.search(r'classic', r['brush'], re.I)]
print(f"landreth01 classic brush rows: {len(lr)}")
for r in lr:
    print(f"  {r.get('date')} | {r.get('brush')!r}")
print("\n=== (1233) all 'oumo classic' brush rows ===")
oc = [r for r in rows if isinstance(r.get('brush'),str) and re.search(r'oumo', r['brush'], re.I) and re.search(r'classic', r['brush'], re.I)]
print(f"oumo+classic brush rows: {len(oc)} / authors {dict(Counter(r.get('author','?') for r in oc).most_common(10))}")
seen = Counter(r.get('brush','') for r in oc)
for s,c in seen.most_common(20): print(f"  x{c} {s!r}")
d = sorted((r.get('thread_date') or r.get('date','')) for r in oc)
if d: print(f"  date range: {d[0]} -> {d[-1]}")
