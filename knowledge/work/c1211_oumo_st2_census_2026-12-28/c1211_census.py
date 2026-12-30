#!/usr/bin/env python3
"""(1211) Oumo Super Fiber ST-2 dataset census.
Questions: first rows/authors; row + author totals; forms/sizes; does ST-2
need its own knot entry vs folding to ST-1? (Catalog check first: merged
shards already list verified knot/oumo-super-fiber-st-2, promoted
2026-12-11 — census verifies its attestation 150 uses / 2 authors /
2024-2026 and maps the combo clusters.)
Method: full-corpus scan (sotd_20*_full.json), brush-field primary;
ST-2 token variants: st-2, st2, st 2 (with Oumo context required for
bare forms); also 'super fiber' rows mentioning st-2. False positives
(e.g. 'ST2' as another maker's code, 'st 2' fragments) listed separately.
"""
import json, glob, re, collections

rows = []
for f in sorted(glob.glob("/home/hatch/workspace/sotd/sotd_20*_full.json")):
    rows.extend(json.load(open(f)))
print("rows:", len(rows))

ST2 = re.compile(r"\bst[\s\-]?2\b", re.I)
OUMO = re.compile(r"oumo", re.I)

def segs(r, fields):
    out = []
    for f in fields:
        v = r.get(f)
        if v is None:
            continue
        if isinstance(v, dict):
            for k, vals in v.items():
                for x in (vals if isinstance(vals, list) else [vals]):
                    out.append((f, f"{k}: {x}"))
        else:
            for piece in str(v).split("|"):
                for ln in piece.split("\n"):
                    out.append((f, ln))
    return out

FIELDS = ["brush", "razor", "soap", "aftershave", "fragrance", "other", "notes"]
hits = []
for r in rows:
    for f, s in segs(r, FIELDS):
        if ST2.search(s):
            hits.append((r, f, s))
print("raw ST-2-token rows (any field):", len(hits))

genuine = []
suspect = []
for r, f, s in hits:
    low = s.lower()
    if OUMO.search(s) or "super fiber" in low or "superfiber" in low:
        genuine.append((r, f, s))
    else:
        suspect.append((r, f, s))
print("genuine (oumo/super-fiber context):", len(genuine))
print("suspect (no oumo context):", len(suspect))
for r, f, s in suspect[:40]:
    print("  SUSPECT", r.get("thread_date"), r.get("author"), f, "|", s.strip()[:160])

brush = [x for x in genuine if x[1] == "brush"]
print("genuine brush-field rows:", len(brush))
authors = collections.Counter(r.get("author") for r, f, s in genuine)
print("distinct authors (genuine, all fields):", len(authors))
print("top authors:", authors.most_common(15))
dates = sorted(r.get("thread_date") for r, f, s in genuine if r.get("thread_date"))
print("date range:", dates[0] if dates else None, "->", dates[-1] if dates else None)
byyear = collections.Counter(d[:4] for d in dates)
print("by year:", dict(sorted(byyear.items())))

# forms: size + shape tokens near st-2
forms = collections.Counter()
for r, f, s in genuine:
    m = re.findall(r"(2[13579]|3[01])\s*mm", s, re.I)
    shape = "bulb" if re.search(r"bulb", s, re.I) else ("fan" if re.search(r"\bfan\b", s, re.I) else "-")
    forms[(tuple(sorted(set(m))), shape)] += 1
print("size/shape forms:", forms.most_common(20))

# first 15 genuine rows chronologically
print("\n--- first 15 genuine rows ---")
for r, f, s in sorted(genuine, key=lambda x: (x[0].get("thread_date") or "", x[0].get("author") or ""))[:15]:
    print(r.get("thread_date"), r.get("author"), f, "|", s.strip()[:200])

# brush-field authors
bauth = collections.Counter(r.get("author") for r, f, s in brush)
print("\nbrush-field distinct authors:", len(bauth), bauth.most_common(10))

json.dump([{"date": r.get("thread_date"), "author": r.get("author"),
            "thread": r.get("thread_id"), "field": f, "text": s.strip()}
           for r, f, s in genuine],
          open("c1211_st2_rows.json", "w"), indent=1)
print("\nwrote c1211_st2_rows.json with", len(genuine), "rows")
