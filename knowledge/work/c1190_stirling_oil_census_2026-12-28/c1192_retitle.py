#!/usr/bin/env python3
"""(1192) Stirling oil retitle date — earliest dataset phrasings.
One pass over the corpus; field text computed once per row.
Phrasings: 'pre-shave oil', 'preshave oil', 'beard oil', 'beard & pre-shave oil',
'beard and pre-shave oil', 'beard & preshave oil'. Rows must contain 'stirling'."""
import json, glob, re, collections

PHRASES = ["beard & pre-shave oil","beard and pre-shave oil","beard & preshave oil",
           "beard oil","pre-shave oil","preshave oil","pre shave oil"]
rows=[]
for f in sorted(glob.glob("/home/hatch/workspace/sotd/sotd_20*_full.json")):
    rows.extend(json.load(open(f)))
FIELDS=["preshave","other","notes","soap","aftershave","fragrance"]
def ftext(r):
    parts=[]
    for f in FIELDS:
        v=r.get(f)
        if isinstance(v,dict): v=json.dumps(v)
        if v: parts.append(re.sub(r"\s+"," ",str(v)).strip())
    return " | ".join(parts)

first=collections.defaultdict(list)   # phrase -> (date, author, field-snippet)
per_year=collections.Counter()
for r in rows:
    t=ftext(r).lower()
    if "stirling" not in t: continue
    if not re.search(r"\boil\b|preshave|pre[\s\-]shave", t): continue
    for p in PHRASES:
        if p in t:
            first[p].append((r["thread_date"], r["author"],
                next((re.sub(r"\s+"," ",str(r.get(f))).strip()[:110] for f in ["preshave","other"] if r.get(f) and p in str(r.get(f)).lower()), "")))
    per_year[r["thread_date"][:4]] += 1

for p in PHRASES:
    hits=sorted(first[p])
    print(f"\n== {p!r}: {len(hits)} rows")
    for h in hits[:5]: print("   ", h)
print("\nStirling+oil rows per year:", dict(sorted(per_year.items())))
json.dump({p: sorted(v)[:20] for p,v in first.items()},
          open("/home/hatch/workspace/sotd/knowledge/work/c1190_stirling_oil_census_2026-12-28/c1192_firsts.json","w"), indent=1)
