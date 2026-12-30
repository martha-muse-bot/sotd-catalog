#!/usr/bin/env python3
"""(1229) Dataset census for the six Dec-12 Oumo handle-list remainder names.
Corpus: ~/workspace/sotd/sotd_2016-2026_full.json (242,991 rows, max 2026-12-20).
Brush-field only, plus all-field counts for collision check."""
import json, re, glob
from collections import Counter, defaultdict

rows = []
for f in sorted(glob.glob('/home/hatch/workspace/sotd/sotd_20*_full.json')):
    rows += json.load(open(f))
print(f'corpus rows: {len(rows)}')

TERMS = {
    'Babel Nebula': re.compile(r'babel nebula', re.I),
    'Jupiter': re.compile(r'jupiter', re.I),
    'O4 Venus': re.compile(r'o4\s*venus|venus\s*o4', re.I),
    'Passion (Oumo)': re.compile(r'passion', re.I),
    'Universe (Oumo)': re.compile(r'universe', re.I),
    'Venus (Oumo)': re.compile(r'venus', re.I),
    'Hybrid Fan': re.compile(r'hybrid fan', re.I),
    'Classic (Oumo)': re.compile(r'classic', re.I),
    'O4 (bare)': re.compile(r'\bo4\b', re.I),
}
FIELDS = ['brush', 'razor', 'blade', 'soap', 'aftershave', 'fragrance', 'notes', 'other']

for name, pat in TERMS.items():
    brush_rows = []
    all_rows = []
    for r in rows:
        hit_fields = [f for f in FIELDS if isinstance(r.get(f), str) and pat.search(r[f])]
        if hit_fields:
            all_rows.append((r, hit_fields))
            if 'brush' in hit_fields:
                brush_rows.append((r, hit_fields))
    authors = Counter(r.get('author', '?') for r, _ in brush_rows)
    print(f"\n=== {name}: brush-field {len(brush_rows)} rows / {len(authors)} authors; all-field {len(all_rows)} ===")
    print(f"  authors: {dict(authors.most_common(8))}")
    dates = sorted(r.get('date', '') for r, _ in brush_rows)
    if dates:
        print(f"  date range: {dates[0]} -> {dates[-1]}")
    seen = Counter()
    for r, _ in brush_rows:
        seen[r.get('brush', '')] += 1
    for s, c in seen.most_common(12):
        print(f"  x{c} {s!r}")
    # non-brush-field hits (collision check) — show distinct field combos
    if name in ('Universe (Oumo)', 'Passion (Oumo)', 'Classic (Oumo)', 'Venus (Oumo)', 'Jupiter'):
        other = Counter()
        for r, fs in all_rows:
            if 'brush' not in fs:
                other[tuple(fs)] += 1
        print(f"  non-brush field combos: {dict(other.most_common(6))}")
