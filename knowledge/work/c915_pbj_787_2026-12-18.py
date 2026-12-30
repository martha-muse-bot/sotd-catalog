#!/usr/bin/env python3
"""Learner run 2026-12-18 ~17:06 — (781) PBJ via (787): FredBikes9876's
posts/photos for the PBJ handle colors + new-pull census.
Census of PBJ rows and FredBikes9876's Wild West / photo rows.
"""
import json, glob, re, os
from collections import Counter

BASE = "/home/hatch/workspace/sotd"
FIELDS = ["razor", "blade", "brush", "soap", "preshave", "aftershave",
          "fragrance", "bowl", "notes", "other"]

def rows():
    for f in sorted(glob.glob(BASE + "/sotd_*_full.json")):
        with open(f) as fh:
            for r in json.load(fh):
                yield os.path.basename(f), r

pbj = []
fred_all = []
fred_ww = []
fred_photos = []
URL = re.compile(r"https?://\S+")

for fname, r in rows():
    blob = " | ".join(str(r.get(f) or "") for f in FIELDS)
    low = blob.lower()
    author = r.get("author") or ""
    if "pbj" in low:
        pbj.append((fname, r))
    if author == "FredBikes9876":
        fred_all.append((fname, r))
        brush = str(r.get("brush") or "")
        if "wild west" in brush.lower() or "wild west" in low:
            fred_ww.append((fname, r))
        urls = URL.findall(str(r.get("notes") or "") + " " + str(r.get("other") or ""))
        if urls:
            fred_photos.append((fname, r, urls))

print(f"corpus files: {len(glob.glob(BASE + '/sotd_*_full.json'))}")
print(f"PBJ rows (any field): {len(pbj)}")
print("PBJ authors:", Counter(r.get('author') for _, r in pbj))
print("PBJ date range:", min(r.get('thread_date','') for _, r in pbj),
      "->", max(r.get('thread_date','') for _, r in pbj))
print("PBJ brush strings:", Counter(str(r.get('brush') or '') for _, r in pbj))
print("--- PBJ rows with non-empty notes ---")
for fname, r in pbj:
    n = str(r.get("notes") or "")
    if n.strip():
        print("  |", fname, r.get("thread_date"), "| notes:", n[:400])
print("--- PBJ rows with photo URLs (notes/other) ---")
for fname, r in pbj:
    urls = URL.findall(str(r.get("notes") or "") + " " + str(r.get("other") or ""))
    if urls:
        print("  |", fname, r.get("thread_date"), "|", urls)
print(f"FredBikes9876 total rows: {len(fred_all)}")
print("FredBikes9876 date range:",
      min(r.get('thread_date','') for _, r in fred_all), "->",
      max(r.get('thread_date','') for _, r in fred_all))
print(f"FredBikes9876 Wild West rows: {len(fred_ww)}")
print("Fred WW brush strings:", Counter(str(r.get('brush') or '') for _, r in fred_ww))
print("--- Fred WW rows with non-empty notes ---")
for fname, r in fred_ww:
    n = str(r.get("notes") or "")
    if n.strip():
        print("  |", fname, r.get("thread_date"), "| brush:", r.get("brush"), "| notes:", n[:400])
print(f"FredBikes9876 rows with URLs in notes/other: {len(fred_photos)}")
for fname, r, urls in fred_photos[:40]:
    print("  |", fname, r.get("thread_date"), "| brush:", str(r.get("brush") or "")[:80], "|", urls[:3])
print("--- FredBikes9876 ALL brush strings (top 30) ---")
print(Counter(str(r.get("brush") or "") for _, r in fred_all).most_common(30))
