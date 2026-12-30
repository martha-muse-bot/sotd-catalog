#!/usr/bin/env python3
"""Learner run 2026-12-18 ~13:06 — (479) TFS 75th aftershave first-use watch
+ (471) TFS 80th aftershave zero-row recheck + catalog shard check.
Census of TFS 75th / 80th anniversary strings across the full corpus.
"""
import json, glob, re, os

BASE = "/home/hatch/workspace/sotd"
FIELDS = ["razor", "blade", "brush", "soap", "preshave", "aftershave",
          "fragrance", "bowl", "notes", "other"]

def rows():
    for f in sorted(glob.glob(BASE + "/sotd_*_full.json")):
        with open(f) as fh:
            for r in json.load(fh):
                yield os.path.basename(f), r

tfs75 = []   # any field mentions TFS + 75th/75
tfs80 = []   # any field mentions TFS + 80th/80
tfs80_as = []  # 80th in aftershave field specifically
tfs75_as = []

for fname, r in rows():
    blob = " | ".join(str(r.get(f) or "") for f in FIELDS)
    low = blob.lower()
    if "tfs" in low and ("75th" in low or "75 anniversary" in low or "75 anniversario" in low):
        tfs75.append((fname, r))
    if "tfs" in low and ("80th" in low or "80 anniversary" in low or "80 anniversario" in low or "80°" in low):
        tfs80.append((fname, r))
    asf = str(r.get("aftershave") or "").lower()
    if "tfs" in asf and ("80th" in asf or "80 anniversary" in asf):
        tfs80_as.append((fname, r))
    if "tfs" in asf and ("75th" in asf or "75 anniversary" in asf):
        tfs75_as.append((fname, r))

print(f"corpus files: {len(glob.glob(BASE + '/sotd_*_full.json'))}")
print(f"TFS 75th rows (any field): {len(tfs75)}")
for fname, r in tfs75:
    print("  75th |", fname, r.get("thread_date"), r.get("author"),
          "| soap:", r.get("soap"), "| AS:", r.get("aftershave"),
          "| frag:", r.get("fragrance"))
print(f"TFS 75th rows (aftershave field): {len(tfs75_as)}")
for fname, r in tfs75_as:
    print("  75th-AS |", fname, r.get("thread_date"), r.get("author"),
          "| AS:", r.get("aftershave"))
print(f"TFS 80th rows (any field): {len(tfs80)}")
for fname, r in tfs80:
    print("  80th |", fname, r.get("thread_date"), r.get("author"),
          "| soap:", r.get("soap"), "| AS:", r.get("aftershave"),
          "| frag:", r.get("fragrance"))
print(f"TFS 80th rows (aftershave field): {len(tfs80_as)}")
for fname, r in tfs80_as:
    print("  80th-AS |", fname, r.get("thread_date"), r.get("author"),
          "| AS:", r.get("aftershave"))

# Catalog shard check: TFS aftershave entries
with open(BASE + "/catalog/catalog_merged/aftershave.json") as fh:
    as_data = json.load(fh)
entries = as_data if isinstance(as_data, list) else as_data.get("entries", [])
print(f"\naftershave shard entries: {len(entries)}")
for e in entries:
    key = (e.get("id") or "") + " " + (e.get("brand") or "") + " " + (e.get("product") or "")
    if "tfs" in key.lower() or "soap opera" in key.lower():
        print("  TFS AS entry:", e.get("id"), "| brand:", e.get("brand"),
              "| product:", e.get("product"), "| status:", e.get("status"))
with open(BASE + "/catalog/catalog_merged/soap.json") as fh:
    soap_data = json.load(fh)
soap_entries = soap_data if isinstance(soap_data, list) else soap_data.get("entries", [])
print(f"soap shard entries: {len(soap_entries)}")
for e in soap_entries:
    key = (e.get("id") or "") + " " + (e.get("brand") or "") + " " + (e.get("product") or "")
    if "75" in key or "80" in key:
        if "tfs" in key.lower() or "soap opera" in key.lower():
            print("  TFS anniv soap entry:", e.get("id"), "| brand:", e.get("brand"),
                  "| product:", e.get("product"), "| status:", e.get("status"))
