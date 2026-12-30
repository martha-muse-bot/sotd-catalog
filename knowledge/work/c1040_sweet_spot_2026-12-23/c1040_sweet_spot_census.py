#!/usr/bin/env python3
"""c1040: 'Sweet Spot' census — backlog (1040) WWBW house-knot confirmation.
Scan sotd_20*_full.json (glob alone; never double-load 2016) for 'sweet spot'
in brush field + all fields; per-author, per-knot-context breakdown; also
'sweetspot' variant. Output: counts, authors, distinct strings, note hits.
"""
import json, glob, re, collections

files = sorted(glob.glob("/home/hatch/workspace/sotd/sotd_20*_full.json"))
rows = []
for f in files:
    rows.extend(json.load(open(f)))
print(f"corpus rows: {len(rows)} files={len(files)}")

def field_vals(r):
    # dataset rows are dicts; brush field key varies — collect all string values
    out = {}
    for k, v in r.items():
        if isinstance(v, str):
            out[k] = v
    return out

pat = re.compile(r"sweet[\s\-]?spot", re.I)
brush_hits, all_hits = [], []
for r in rows:
    fv = field_vals(r)
    hit_fields = [k for k, v in fv.items() if pat.search(v)]
    if hit_fields:
        all_hits.append((r, hit_fields))
        # brush field: key containing 'brush'
        if any("brush" in k.lower() for k in hit_fields):
            brush_hits.append((r, hit_fields))

print(f"all-field 'sweet spot' rows: {len(all_hits)}")
print(f"brush-field rows: {len(brush_hits)}")

def show(name, hits):
    print(f"\n=== {name}: {len(hits)} rows ===")
    authors = collections.Counter()
    strs = collections.Counter()
    years = collections.Counter()
    for r, hf in hits:
        authors[r.get("author", "?")] += 1
        years[str(r.get("date", ""))[:4]] += 1
        for k in hf:
            strs[r[k]] += 1
    print("authors:", dict(authors))
    print("years:", dict(sorted(years.items())))
    print("distinct strings:")
    for s, c in strs.most_common(60):
        print(f"  {c:4d}  {s!r}")

show("brush-field", brush_hits)
# non-brush hits: what fields?
nonbrush = [(r, hf) for r, hf in all_hits if not any("brush" in k.lower() for k in hf)]
print(f"\n=== non-brush-field rows: {len(nonbrush)} ===")
nf = collections.Counter()
for r, hf in nonbrush:
    for k in hf:
        nf[k] += 1
print("fields:", dict(nf))
for r, hf in nonbrush[:40]:
    print(f"  {r.get('date')} {r.get('author')} {[(k, r[k]) for k in hf]}")
