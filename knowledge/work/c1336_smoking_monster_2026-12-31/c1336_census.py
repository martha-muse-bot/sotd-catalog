#!/usr/bin/env python3
"""Dataset census: every 'smoking monster' / 'montami' string in sotd_*.json + matched_*.json."""
import json, glob, collections

rows = []
for f in sorted(glob.glob("/home/hatch/workspace/sotd/sotd_*.json")):
    try:
        d = json.load(open(f))
    except Exception as e:
        print("skip", f, e); continue
    items = d if isinstance(d, list) else d.get("rows", d.get("data", []))
    rows += items
print("sotd rows:", len(rows))

FIELDS = ["razor", "blade", "brush", "soap", "aftershave", "fragrance", "notes", "other",
          "pre_shave", "post_shave", "bowl", "scuttle", "author", "username"]
def hit(v):
    v = v.lower()
    return "smoking monster" in v or "smokingmonster" in v or "montami" in v

hits = []
for r in rows:
    blob = " ".join(str(r.get(k, "")) for k in FIELDS if isinstance(r.get(k), str))
    if hit(blob):
        hits.append(r)
print("sm rows:", len(hits))
byfield = collections.Counter()
authors = collections.Counter()
dates = []
strings = collections.Counter()
for r in hits:
    for k in FIELDS:
        v = r.get(k)
        if isinstance(v, str) and hit(v):
            byfield[k] += 1
            strings[(k, v.strip()[:140])] += 1
    a = r.get("author") or r.get("username") or "?"
    authors[a] += 1
    d = r.get("thread_date") or r.get("date") or ""
    dates.append(str(d)[:10])
print("by field:", dict(byfield))
print("authors:", dict(authors))
print("date range:", min(dates) if dates else None, "->", max(dates) if dates else None)
print("distinct strings:")
for (k, s), c in strings.most_common(60):
    print(f"  {c}x [{k}] {s}")
print()
print("sample rows (first 15):")
for r in hits[:15]:
    print(" ", {k: r.get(k) for k in ["thread_date", "author", "brush", "soap", "aftershave", "notes"] if r.get(k)})
