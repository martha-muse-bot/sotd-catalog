#!/usr/bin/env python3
"""Dataset census for Oumo knot strings: brush field + notes, all sotd_*_full.json."""
import json, glob, re
from collections import Counter

rows = []
for f in sorted(glob.glob("/home/hatch/workspace/sotd/sotd_*_full.json")):
    rows += json.load(open(f))
print("rows:", len(rows), "max thread_date:", max(r.get("thread_date") or "" for r in rows))

PATS = {
 "T-11": r"\bt-?11\b", "T-10": r"\bt-?10\b", "T-9": r"\bt-?9\b", "T-8": r"\bt-?8\b",
 "M-10": r"\bm-?10\b", "M-9": r"\bm-?9\b", "M-8": r"\bm-?8\b", "M-7": r"\bm-?7\b",
 "E-7": r"\be-?7\b", "E-6": r"\be-?6\b", "E-5": r"\be-?5\b",
 "Elixir": r"elixir", "Elixir-2": r"elixir[- ]?2\b",
 "X-2/Golden Tip": r"(golden tip|\bx-?2\b)", "Silk-3": r"silk[- ]?3\b", "Silk-2": r"silk[- ]?2\b",
 "Vintage Badger": r"vintage badger", "ST-3": r"\bst-?3\b", "ST-3 SHD": r"shd",
 "ST-1": r"\bst-?1\b", "Pigsy-2": r"pigsy[- ]?2\b", "Pigsy": r"pigsy",
 "Epoch": r"epoch", "Kirin": r"kirin", "ACE A-2": r"\bace[- ]?a-?2\b",
 "TWOFACE": r"twoface", "Unsullied": r"unsullied",
 "Oumo (any brush)": r"oumo",
 "Suzhou": r"suzhou",
}
for name, pat in PATS.items():
    rx = re.compile(pat, re.I)
    hits = [r for r in rows if r.get("brush") and rx.search(r["brush"])]
    if hits:
        authors = Counter(r["author"] for r in hits)
        dates = sorted(r["thread_date"] for r in hits if r.get("thread_date"))
        print(f"{name}: brush-field {len(hits)} rows / {len(authors)} authors / {dates[0]}..{dates[-1]}")
        for r in hits[:6]:
            print(f"    {r['thread_date']} {r['author']}: {r['brush']!r}")
    else:
        print(f"{name}: brush-field 0 rows")
