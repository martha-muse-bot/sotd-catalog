#!/usr/bin/env python3
"""(c4-narrow-250) Speick family census: every dataset row whose soap,
aftershave, fragrance, preshave or other field mentions 'speick'.
Groups by field + exact string, with authors, years, and notes excerpts.
Output to c250_speick_census.json + c250_speick_census.txt (no head-pipe)."""
import json, glob, collections, re

FIELDS = ["soap", "aftershave", "fragrance", "preshave", "other"]
rows = []
for path in sorted(glob.glob("/home/hatch/workspace/sotd/sotd_*_full.json")):
    with open(path) as f:
        rows.extend(json.load(f))
print("total rows:", len(rows), "max date:", max(r["thread_date"] for r in rows))

groups = collections.defaultdict(list)  # (field, string) -> rows
for r in rows:
    for fld in FIELDS:
        v = r.get(fld)
        if isinstance(v, dict):
            v = v.get("text") or json.dumps(v)
        if v and "speick" in v.lower():
            groups[(fld, v)].append(r)

out = {}
print("distinct (field,string) groups:", len(groups))
total = 0
for (fld, s), rs in sorted(groups.items(), key=lambda kv: (-len(kv[1]), kv[0])):
    authors = collections.Counter(r["author"] for r in rs)
    years = sorted({r["thread_date"][:4] for r in rs})
    total += len(rs)
    notes = []
    for r in rs:
        n = (r.get("notes") or "").replace("\n", " ")
        if "speick" in n.lower():
            notes.append((r["thread_date"], r["author"], n[:300]))
    out.setdefault(fld, []).append({
        "string": s, "rows": len(rs),
        "authors": dict(authors), "years": years,
        "notes_with_speick": notes[:5],
    })
    print(f"[{fld}] {len(rs):4d} rows | {len(authors):2d} authors | {years} | {s!r}")
print("TOTAL speick-field rows:", total)

with open("/home/hatch/workspace/sotd/knowledge/work/c250_speick_census.json", "w") as f:
    json.dump(out, f, indent=1, ensure_ascii=False)
print("saved c250_speick_census.json")
