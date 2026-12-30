#!/usr/bin/env python3
"""(1039) WWBW Nebula/Creamsicle/Monsoon: shape vs colourway?
(1041) 'Wild West Brush Works' three-word variant census.
Corpus: sotd_2016_full + sotd_20*_full.json (242,991 rows, max 2026-12-20)."""
import json, glob, re
from collections import Counter, defaultdict

rows = []
for f in sorted(glob.glob('/home/hatch/workspace/sotd/sotd_2016_full.json')) + \
         sorted(glob.glob('/home/hatch/workspace/sotd/sotd_20*_full.json')):
    data = json.load(open(f))
    if isinstance(data, dict):
        data = data.get('entries') or data.get('rows') or []
    rows.extend(data)
print(f"corpus rows: {len(rows)}")

def fields(r):
    return {k: (r.get(k) or '') for k in
            ('brush', 'notes', 'soap', 'aftershave', 'fragrance', 'razor', 'blade')}

# --- (1041) three-word variant ---
three = [r for r in rows if re.search(r'wild west brush works', ' '.join(fields(r).values()), re.I)]
print(f"\n(1041) 'Wild West Brush Works' any-field rows: {len(three)}")
for r in sorted(three, key=lambda r: r.get('thread_date') or ''):
    print(f"  {r['author']} {r.get('thread_date')}: brush={r.get('brush')!r} notes={(r.get('notes') or '')[:120]!r}")

# --- (1039) the three names, WWBW-qualified brush rows ---
genuine = []
for r in rows:
    b = r.get('brush') or ''
    if re.search(r'wwbw|wild west brushworks?', b, re.I) and len(b) < 300 and 'Post:' not in b:
        genuine.append(r)
print(f"\ngenuine WWBW brush rows: {len(genuine)}")

for name in ('Nebula', 'Creamsicle', 'Monsoon'):
    hits = [r for r in genuine if re.search(name, r.get('brush') or '', re.I)]
    authors = sorted(set(r['author'] for r in hits))
    print(f"\n=== {name}: {len(hits)} rows / {len(authors)} authors {authors} ===")
    # distinct brush strings per author (knot variation = colourway signal)
    by_author = defaultdict(Counter)
    for r in hits:
        by_author[r['author']][r['brush']] += 1
    for a, c in sorted(by_author.items()):
        for s, n in c.most_common():
            print(f"  [{a}] x{n} {s!r}")
    yrs = sorted(set((r.get('thread_date') or '')[:4] for r in hits))
    print(f"  years: {yrs}")

# --- unqualified uses of the three names in brush field (other makers?) ---
for name in ('Nebula', 'Creamsicle', 'Monsoon'):
    hits = [r for r in rows if re.search(rf'\b{name}\b', r.get('brush') or '', re.I)
            and not re.search(r'wwbw|wild west brushworks?', r.get('brush') or '', re.I)]
    print(f"\n{name} brush-field rows WITHOUT WWBW: {len(hits)}")
    for r in hits[:15]:
        print(f"  {r['author']} {r.get('thread_date')}: {r.get('brush')!r}")

# --- notes-field language about the three names (shape? colour? resin? pour?) ---
for name in ('Nebula', 'Creamsicle', 'Monsoon'):
    hits = [r for r in genuine if re.search(name, r.get('notes') or '', re.I)]
    print(f"\n{name} in NOTES of WWBW rows: {len(hits)}")
    for r in hits:
        print(f"  {r['author']} {r.get('thread_date')}: {(r.get('notes') or '')[:300]!r}")
