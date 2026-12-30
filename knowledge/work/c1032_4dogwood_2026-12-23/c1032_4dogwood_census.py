#!/usr/bin/env python3
"""(1032) Letitroll13's '4Dogwood' x16 — what is the '4'?
Census every row whose brush (or any) field mentions 4dogwood / 4 dogwood,
plus Letitroll13's full Dogwood footprint for context.
Corpus: sotd_20*_full.json only (never glob sotd_2016 twice)."""
import json, glob, re, collections

rows = []
for f in sorted(glob.glob("/home/hatch/workspace/sotd/sotd_20*_full.json")):
    rows.extend(json.load(open(f)))
print("corpus rows:", len(rows))

def fields(r):
    out = []
    for k, v in r.items():
        if isinstance(v, str):
            out.append((k, v))
    return out

pat = re.compile(r"4\s*dogwood", re.I)
hits = [r for r in rows if any(pat.search(v) for k, v in fields(r))]
print("4dogwood rows (any field):", len(hits))
print("authors:", collections.Counter(r.get("author") for r in hits))
print("years:", collections.Counter((r.get("thread_date") or "?")[:4] for r in hits))

for r in sorted(hits, key=lambda x: x.get("thread_date") or ""):
    print("----", r.get("thread_date"), r.get("author"))
    for k, v in fields(r):
        if "dogwood" in v.lower() or "brush" in k.lower():
            print(f"   {k}: {v!r}")
    # also print notes if present
    for k, v in fields(r):
        if k.lower() in ("notes", "note", "comments", "comment") and v.strip():
            print(f"   {k}: {v[:600]!r}")

# Letitroll13's full Dogwood footprint
lr = [r for r in rows if r.get("author") == "Letitroll13" and
      any("dogwood" in v.lower() for k, v in fields(r))]
print("\nLetitroll13 Dogwood rows (any field):", len(lr))
print("years:", collections.Counter((r.get("thread_date") or "?")[:4] for r in lr))
brush_strs = collections.Counter()
for r in lr:
    b = r.get("brush") or r.get("Brush") or ""
    brush_strs[b] += 1
for s, c in brush_strs.most_common():
    print(f"  {c}x {s!r}")
