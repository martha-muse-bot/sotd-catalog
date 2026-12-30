#!/usr/bin/env python3
"""(1042) Anniversary Special census — WWBW anniversary drops + all 'anniversary' brush strings.
Corpus: sotd_2016-2026_full.json (glob sotd_20*_full.json alone; never double-load 2016).
"""
import json, glob, re
from collections import Counter, defaultdict

files = sorted(glob.glob('/home/hatch/workspace/sotd/sotd_20*_full.json'))
rows = []
for f in files:
    rows.extend(json.load(open(f)))
print(f"corpus rows: {len(rows)} from {len(files)} files")

FIELDS = ['razor','blade','brush','soap','preshave','aftershave','fragrance','bowl','other','notes']

def show(tag, hits, maxrows=60):
    print(f"\n=== {tag}: {len(hits)} rows ===")
    by_author = Counter(r['author'] for r in hits)
    print("authors:", dict(by_author))
    dates = sorted(r['thread_date'] for r in hits if r.get('thread_date'))
    if dates:
        print("date range:", dates[0], "->", dates[-1])
        print("by year:", dict(Counter(d[:4] for d in dates)))
    for r in hits[:maxrows]:
        print(f"  {r.get('thread_date')} {r['author']}: brush={r.get('brush')!r} notes={str(r.get('notes'))[:160]!r}")

# 1. 'anniversary special' anywhere (case-insensitive)
hits = [r for r in rows if any(isinstance(r.get(f), str) and 'anniversary special' in r[f].lower() for f in FIELDS)]
show("'anniversary special' any field", hits, 80)

# 2. 'anniversary' in brush field
hits2 = [r for r in rows if isinstance(r.get('brush'), str) and 'anniversary' in r['brush'].lower()]
show("'anniversary' in brush field", hits2, 120)

# 3. WWBW rows mentioning anniversary anywhere
hits3 = [r for r in rows if any(isinstance(r.get(f), str) and 'anniversary' in r[f].lower() for f in FIELDS)
         and any(isinstance(r.get(f), str) and ('wild west' in r[f].lower() or 'wildwest' in r[f].lower() or 'wwbw' in r[f].lower()) for f in FIELDS)]
show("WWBW + anniversary", hits3, 80)

# 4. distinct brush strings containing 'anniversary'
c = Counter(r['brush'] for r in hits2)
print("\n=== distinct 'anniversary' brush strings ===")
for s, n in c.most_common(60):
    print(f"  {n}x {s!r}")

# 5. Creamsicle rows with dates (for 1045: 2018 pour vs 2021 re-pour)
hits5 = [r for r in rows if isinstance(r.get('brush'), str) and 'creamsicle' in r['brush'].lower()]
print(f"\n=== 'creamsicle' brush rows: {len(hits5)} ===")
by_author = Counter(r['author'] for r in hits5)
print("authors:", dict(by_author))
dates = sorted(r['thread_date'] for r in hits5 if r.get('thread_date'))
print("date range:", dates[0] if dates else None, "->", dates[-1] if dates else None)
print("by year:", dict(Counter(d[:4] for d in dates)))
print("distinct strings:")
for s, n in Counter(r['brush'] for r in hits5).most_common(40):
    print(f"  {n}x {s!r}")
# anniversary-special creamsicle rows in detail
for r in hits5:
    if 'anniversary' in (r.get('brush') or '').lower():
        print(f"  ANNIV {r.get('thread_date')} {r['author']}: {r['brush']!r} | notes: {str(r.get('notes'))[:300]!r}")
