#!/usr/bin/env python3
"""(1049) 'Blemish Dewey' — Letitroll13's 'Wildwest Blemish Dewey Silvertip Badger' 20x.
Is Dewey a WWBW handle name/colourway? What does 'Blemish' mean?
Census every row mentioning blemish / dewey in any field, plus Letitroll13's
full WWBW footprint for context.
Corpus: sotd_20*_full.json only."""
import json, glob, re, collections

rows = []
for f in sorted(glob.glob("/home/hatch/workspace/sotd/sotd_20*_full.json")):
    rows.extend(json.load(open(f)))
print("corpus rows:", len(rows))
print("max thread_date:", max((r.get("thread_date") or "") for r in rows))

def fields(r):
    return [(k, v) for k, v in r.items() if isinstance(v, str)]

for pat_s in (r"blemish", r"dewey"):
    pat = re.compile(pat_s, re.I)
    hits = [r for r in rows if any(pat.search(v) for k, v in fields(r))]
    print(f"\n=== {pat_s!r} rows (any field): {len(hits)}")
    print("authors:", collections.Counter(r.get("author") for r in hits))
    print("years:", collections.Counter((r.get("thread_date") or "?")[:4] for r in hits))
    bstrs = collections.Counter()
    for r in hits:
        b = r.get("brush") or ""
        if pat.search(b):
            bstrs[b] += 1
    print("brush-field strings:")
    for s, c in bstrs.most_common():
        print(f"  {c}x {s!r}")
    for r in sorted(hits, key=lambda x: x.get("thread_date") or ""):
        print("----", r.get("thread_date"), r.get("author"))
        for k, v in fields(r):
            if pat.search(v):
                print(f"   {k}: {v!r}")

# Letitroll13's full Wild West footprint
lr = [r for r in rows if r.get("author") == "Letitroll13" and
      any("wild" in v.lower() or "west" in v.lower() for k, v in fields(r))]
print("\nLetitroll13 Wild-West rows (any field):", len(lr))
bstrs = collections.Counter()
for r in lr:
    bstrs[r.get("brush") or ""] += 1
for s, c in bstrs.most_common(40):
    print(f"  {c}x {s!r}")
