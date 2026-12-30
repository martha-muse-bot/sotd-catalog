#!/usr/bin/env python3
"""(1050) Author-scoped inventory numbering — GENERAL census.
Q: does any author besides Letitroll13 number their brushes (or other
products) with a leading digit as an owner-inventory number?
(1032) established Letitroll13's 1DG..6DG / 3Dogwood / 4Dogwood habit is
author-scoped. This run tests whether the habit exists anywhere else.

Scope: brush field strings whose stripped text starts with a digit.
Classify each hit; then look for SEQUENCE signatures: same author, >=3
distinct leading digits attached to maker names (the Letitroll13 shape).
Also folded in: (1027) B17 Magic Hour row count, (1019) B19 count,
(471) TFS 80th aftershave rows, (479) TFS 75th aftershave first-use watch.
Corpus: sotd_20*_full.json (242,991 rows, max 2026-12-20)."""
import json, glob, re, collections

rows = []
for f in sorted(glob.glob("/home/hatch/workspace/sotd/sotd_20*_full.json")):
    rows.extend(json.load(open(f)))
print("corpus rows:", len(rows))

def brush(r):
    return (r.get("brush") or "") or ""

pat = re.compile(r"^\s*\d")
hits = [r for r in rows if pat.search(brush(r))]
print("brush-field strings starting with a digit:", len(hits))
print("authors:", len(set(r.get("author") for r in hits)))

# --- classification buckets ---
def classify(s):
    t = s.strip()
    if re.match(r"^\d+\s*mm\b", t, re.I): return "size-mm"
    if re.match(r"^\d+\s*(x|×)", t): return "size-dims"
    if "\n" in t[:12] or "\t" in t[:12]: return "line-wrap"
    if re.match(r"^\d{4}\b", t): return "year"
    if re.match(r"^\d+\s*(oz|g|ml)\b", t, re.I): return "size-weight"
    if re.match(r"^\d+(\.\d+)?\s*(in|inch|cm)\b", t, re.I): return "size-length"
    if re.match(r"^#?\d+\s", t): return "digit-space"
    if re.match(r"^\d+[A-Za-z]", t): return "digit-attached"
    return "other"

buckets = collections.Counter()
for r in hits:
    buckets[classify(brush(r))] += 1
print("buckets:", dict(buckets))

print("\n--- digit-attached (inventory-number candidates) ---")
att = [r for r in hits if classify(brush(r)) == "digit-attached"]
print("count:", len(att), "authors:", collections.Counter(r.get("author") for r in att))
strs = collections.Counter(brush(r).strip() for r in att)
for s, c in strs.most_common(60):
    print(f"  {c}x {s!r}")

print("\n--- digit-space ---")
dsp = [r for r in hits if classify(brush(r)) == "digit-space"]
print("count:", len(dsp), "authors:", len(set(r.get("author") for r in dsp)))
strs = collections.Counter(brush(r).strip() for r in dsp)
for s, c in strs.most_common(40):
    print(f"  {c}x {s!r}")

print("\n--- per-author leading-digit sequences (maker-attached) ---")
# per author: distinct (digit, rest-first-token) pairs on digit-attached strings
by_author = collections.defaultdict(set)
for r in att:
    t = brush(r).strip()
    m = re.match(r"^(\d+)([A-Za-z][A-Za-z &']*)", t)
    if m:
        by_author[r.get("author")].add((m.group(1), m.group(2).strip()))
for a, pairs in sorted(by_author.items(), key=lambda kv: -len(kv[1])):
    if len(pairs) >= 2:
        print(f"  {a}: {len(pairs)} distinct -> {sorted(pairs)}")

print("\n--- Letitroll13 full leading-digit brush footprint (control) ---")
lr = [r for r in hits if r.get("author") == "Letitroll13"]
print("count:", len(lr))
strs = collections.Counter(brush(r).strip() for r in lr)
for s, c in strs.most_common(40):
    print(f"  {c}x {s!r}")

print("\n--- other fields: ^\\d+(maker) inventory-style prefixes, any field ---")
makers = r"(DG|Dogwood|Simpson|Th[aä]ter|Paladin|Wolf ?Whiskers|Maggard|Zenith|Semogue|Shavemac|Rudy Vey|Brad Sears|Chisel|Declaration|Trotter|Wald|Varlet|Grizzly|Elite|Yaqi|Omega|Muhle|Mühle|Kent|Plisson)"
mpat = re.compile(r"^\s*\d+" + makers, re.I)
def allstr(r):
    return [v for v in r.values() if isinstance(v, str)]
mhits = [r for r in rows if any(mpat.search(v) for v in allstr(r))]
print("any-field inventory-style rows:", len(mhits))
print("authors:", collections.Counter(r.get("author") for r in mhits))
print("fields:", collections.Counter(k for r in mhits for k, v in r.items() if isinstance(v, str) and mpat.search(v)))
for r in sorted(mhits, key=lambda x: (x.get("author") or "", x.get("thread_date") or "")):
    for k, v in r.items():
        if isinstance(v, str) and mpat.search(v):
            print(f"  {r.get('thread_date')} {r.get('author')} [{k}] {v.strip()!r}")

print("\n--- folded watch rechecks (dataset, no new pull) ---")
def count_pat(p, field="brush"):
    return sum(1 for r in rows if p.search((r.get(field) or "")))
print("B17 Magic Hour brush rows:", count_pat(re.compile(r"B17.*magic hour|magic hour.*B17", re.I)))
print("B19 rows (any field):", sum(1 for r in rows if any(re.search(r"\bB19\b", v) for v in allstr(r))))
print("TFS 80th aftershave rows:", count_pat(re.compile(r"80", re.I), "aftershave"))
tfs75 = [r for r in rows if re.search(r"75", (r.get("aftershave") or ""), re.I)]
print("TFS 75th-ish aftershave rows:", len(tfs75))
for r in sorted(tfs75, key=lambda x: x.get("thread_date") or ""):
    print(f"  {r.get('thread_date')} {r.get('author')} {r.get('aftershave')!r}")
