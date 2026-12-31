#!/usr/bin/env python3
"""Refined census: Pigsy-1 vs Pigsy-2; ST-3 SHD/EX; notes-field knot mentions; Oumo-knot rows overall."""
import json, glob, re
from collections import Counter
rows = []
for f in sorted(glob.glob("/home/hatch/workspace/sotd/sotd_*_full.json")):
    rows += json.load(open(f))

def census(pat, field="brush"):
    rx = re.compile(pat, re.I)
    hits = [r for r in rows if r.get(field) and rx.search(r[field])]
    return hits

p2 = census(r"pigsy[- ]?2")
p1 = [r for r in census(r"pigsy") if not re.search(r"pigsy[- ]?2", r["brush"], re.I)]
print(f"Pigsy-2: {len(p2)} rows / {len(Counter(r['author'] for r in p2))} authors / {min(r['thread_date'] for r in p2)}..{max(r['thread_date'] for r in p2)}")
print(f"Pigsy-1 (pigsy minus pigsy-2): {len(p1)} rows / {len(Counter(r['author'] for r in p1))} authors / {min(r['thread_date'] for r in p1)}..{max(r['thread_date'] for r in p1)}")
for r in p1[:4]: print("   ", r["thread_date"], r["author"], repr(r["brush"]))

st3 = census(r"\bst-?3\b")
print(f"\nST-3 rows: {len(st3)}")
print("  with SHD:", sum(1 for r in st3 if re.search(r"shd", r["brush"], re.I)))
print("  with EX:", sum(1 for r in st3 if re.search(r"\bex\b", r["brush"], re.I)))
print("  bare ST-3 only:", sum(1 for r in st3 if not re.search(r"shd|\bex\b", r["brush"], re.I)))
for r in st3:
    if re.search(r"shd|\bex\b", r["brush"], re.I):
        print("   ", r["thread_date"], r["author"], repr(r["brush"]))
authors = Counter(r["author"] for r in st3)
print("  authors:", dict(authors))

# notes-field mentions of the new knots (posters narrate in notes)
for pat, label in [(r"\bt-?11\b","T-11"), (r"\bm-?10\b","M-10"), (r"\be-?7\b","E-7"),
                   (r"silk[- ]?3","Silk-3"), (r"golden tip","Golden Tip"), (r"vintage badger","Vintage Badger"),
                   (r"elixir","Elixir"), (r"st-?1 ex","ST-1 EX"), (r"suzhou","Suzhou")]:
    hits = census(pat, "notes")
    print(f"notes {label}: {len(hits)} rows" + (f" e.g. {hits[0]['thread_date']} {hits[0]['author']}: {hits[0]['notes'][:120]!r}" if hits else ""))

# Oumo-knot rows: brush field contains 'oumo' AND a knot code
codes = re.compile(r"\b(t-?\d+|m-?\d+|e-?\d+|st-?\d+|pigsy|kirin|elixir|epoch|silk|ace|unsullied|twoface|golden tip|vintage badger)\b", re.I)
ok = [r for r in rows if r.get("brush") and "oumo" in r["brush"].lower() and codes.search(r["brush"])]
print(f"\nOumo brush rows naming a knot: {len(ok)} / {len([r for r in rows if r.get('brush') and 'oumo' in r['brush'].lower()])} Oumo brush rows total")
