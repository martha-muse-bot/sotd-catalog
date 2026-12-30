#!/usr/bin/env python3
"""(c4-narrow-253) TFS soap/cream label-split sweep across scents.
Census every TFS string in the full SOTD corpus + catalog entries.
"""
import json, glob, re, sqlite3
from collections import Counter, defaultdict

FIELDS = ["soap", "aftershave", "razor", "blade", "brush", "fragrance"]
PAT = re.compile(r"tcheon|fung sing|\btfs\b", re.I)

rows = 0
hits = []  # (year, field, string, author, date)
max_date = ""
for f in sorted(glob.glob("/home/hatch/workspace/sotd/sotd_*_full.json")):
    data = json.load(open(f))
    for r in data:
        rows += 1
        d = r.get("thread_date", "")
        if d > max_date:
            max_date = d
        for fld in FIELDS:
            v = r.get(fld) or ""
            if isinstance(v, list):
                v = " | ".join(str(x) for x in v)
            if PAT.search(str(v)):
                hits.append((d[:4], fld, str(v).strip(), r.get("author", ""), d))

print("rows:", rows, "max_date:", max_date, "tfs hits:", len(hits))
by_str = Counter()
by_str_field = Counter()
by_year = Counter()
authors = defaultdict(set)
for y, fld, s, a, d in hits:
    by_str[s] += 1
    by_str_field[(fld, s)] += 1
    by_year[y] += 1
    authors[s].add(a)
print("--- distinct strings:", len(by_str), "---")
for s, c in by_str.most_common():
    print(f"{c:5d}  authors={len(authors[s]):2d}  {s!r}")
print("--- by year ---")
for y in sorted(by_year):
    print(y, by_year[y])
print("--- field split ---")
for (fld, s), c in sorted(by_str_field.items()):
    print(f"{fld:12s} {c:5d}  {s!r}")

# catalog entries mentioning tcheon / tfs
con = sqlite3.connect("/home/hatch/workspace/sotd/catalog/catalog.db")
cols = [r[1] for r in con.execute("PRAGMA table_info(entries)")]
print("--- catalog cols:", cols, "---")
try:
    q = con.execute("SELECT id, category, status, brand, product FROM entries WHERE id LIKE '%tcheon%' OR id LIKE '%fung%' OR brand LIKE '%tcheon%' OR product LIKE '%tcheon%'")
    for r in q.fetchall():
        print(r)
except Exception as e:
    print("catalog query err:", e)
    # fallback: dump schema
    print(con.execute("SELECT sql FROM sqlite_master WHERE type='table'").fetchall())
