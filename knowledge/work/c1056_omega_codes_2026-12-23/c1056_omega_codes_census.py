#!/usr/bin/env python3
"""(1056) Omega single-author model codes — retailer model-list check, part 1: dataset census.
Q: are Old_Hiker's '11049' (57x), oswald_heist's '13732' (55x) and '13272' (7x)
real Omega model numbers, or author typos of known codes (11047, 11137, 10049...)?
Corpus: sotd_20*_full.json (242,991 rows, max 2026-12-20).
Method: substring census on the BRUSH field (per the 06:06 run's note — an
adjacent-pattern regex undercounts codes with intervening words), plus
any-field check; print distinct strings, authors, year spans, and the
control codes' profiles for comparison."""
import json, glob, re, collections

rows = []
for f in sorted(glob.glob("/home/hatch/workspace/sotd/sotd_20*_full.json")):
    rows.extend(json.load(open(f)))
print("corpus rows:", len(rows))

def brush(r):
    return (r.get("brush") or "") or ""

def yr(r):
    return str(r.get("thread_date") or r.get("date") or "")[:4]

CODES = ["11049", "13732", "13272", "11047", "11137", "10049", "10098", "10066", "20102", "40033", "11037", "11126", "20106"]
for code in CODES:
    hits = [r for r in rows if code in brush(r)]
    authors = collections.Counter(r.get("author") for r in hits)
    years = collections.Counter(yr(r) for r in hits)
    print(f"\n=== {code}: brush-field {len(hits)} rows / {len(authors)} authors ===")
    print("  authors:", dict(authors.most_common(8)))
    print("  years:", dict(sorted(years.items())))
    strs = collections.Counter(brush(r).strip() for r in hits)
    for s, c in strs.most_common(12):
        print(f"  {c}x {s!r}")

# Any-field check for the three suspect codes (catches notes-field mentions)
print("\n--- any-field (brush/soap/aftershave/fragrance/notes) ---")
FIELDS = ["brush", "soap", "aftershave", "fragrance", "notes", "razor", "blade"]
for code in ["11049", "13732", "13272"]:
    per = collections.Counter()
    for r in rows:
        for fld in FIELDS:
            v = (r.get(fld) or "")
            if code in v:
                per[fld] += 1
    print(f"  {code}: {dict(per)}")

# Old_Hiker: does he also use 11047? oswald_heist: does he use 11137 / 10049?
print("\n--- author cross-checks ---")
for author, codes in [("Old_Hiker", ["11049", "11047", "11137"]),
                      ("oswald_heist", ["13732", "13272", "11137", "10049", "1137"])]:
    sub = [r for r in rows if r.get("author") == author]
    print(f"  {author}: {len(sub)} rows total")
    for code in codes:
        n = sum(1 for r in sub if code in brush(r))
        print(f"    brush contains {code}: {n}")
