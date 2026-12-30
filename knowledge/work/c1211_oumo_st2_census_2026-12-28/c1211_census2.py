#!/usr/bin/env python3
"""(1211) v2 — classify ST-2 rows: bare-knot vs handle-named combos; check the
Arno 'ST-2' rows; check 'EX' density mentions; verify the verified knot
entry's attestation (150 uses / 2 authors) against bare-knot rows.
"""
import json, glob, re, collections

rows = []
for f in sorted(glob.glob("/home/hatch/workspace/sotd/sotd_20*_full.json")):
    rows.extend(json.load(open(f)))

ST2 = re.compile(r"\bst[\s\-]?2\b", re.I)
HANDLE_MARKERS = ["rdc", "rad dino", "rad dinosaur", "jupiter", "warhammer",
                  "noble black", "metal new chubby", "shave revolution", "blue pj",
                  "diabolo", "destiny", "fortress", "babel", "geaux", "chisel",
                  "dogwood", "el druida", "grizzly", "terrafirma", "akab", "aka brushworx"]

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
allrows = []
for r in rows:
    for f, s in segs(r, FIELDS):
        if ST2.search(s):
            allrows.append((r, f, s))
print("all ST-2-token rows:", len(allrows))

bare, combo, arno, other = [], [], [], []
for r, f, s in allrows:
    low = s.lower()
    if "arno" in low:
        arno.append((r, f, s))
    elif any(m in low for m in HANDLE_MARKERS):
        combo.append((r, f, s))
    elif "oumo" in low or "super fiber" in low or "superfiber" in low:
        bare.append((r, f, s))
    else:
        other.append((r, f, s))
print("bare-knot rows:", len(bare), "| combo rows:", len(combo),
      "| arno rows:", len(arno), "| other/unresolved:", len(other))
for r, f, s in other:
    print("  OTHER", r.get("thread_date"), r.get("author"), f, "|", s.strip()[:180])
print("\n--- arno rows ---")
for r, f, s in arno:
    print(" ", r.get("thread_date"), r.get("author"), f, "|", s.strip()[:180])

bauth = collections.Counter(r.get("author") for r, f, s in bare)
print("\nbare-knot distinct authors:", len(bauth), bauth.most_common(12))
bdates = sorted(r.get("thread_date") for r, f, s in bare if r.get("thread_date"))
print("bare-knot range:", bdates[0], "->", bdates[-1])
print("bare by year:", dict(sorted(collections.Counter(d[:4] for d in bdates).items())))

cauth = collections.Counter(r.get("author") for r, f, s in combo)
print("\ncombo distinct authors:", len(cauth), cauth.most_common(12))
# combo handle breakdown
ch = collections.Counter()
for r, f, s in combo:
    low = s.lower()
    for m in HANDLE_MARKERS:
        if m in low:
            ch[m] += 1
            break
print("combo handle markers:", ch.most_common())

# bare forms
forms = collections.Counter()
for r, f, s in bare:
    t = re.sub(r"[*_~`]+", "", s.strip().lower())
    forms[t] += 1
print("\nbare distinct strings:", len(forms))
for k, v in forms.most_common(25):
    print(f"  {v:4d}  {k}")

# EX density mentions anywhere with st-2
ex = [(r, f, s) for r, f, s in allrows if re.search(r"\bex\b", s, re.I)]
print("\nST-2 rows also carrying 'EX':", len(ex))
for r, f, s in ex[:10]:
    print("  ", r.get("thread_date"), r.get("author"), "|", s.strip()[:160])

# sandstorm99 daily sequence detail: first 30 days
ss = sorted([x for x in bare if x[0].get("author") == "sandstorm99"],
            key=lambda x: x[0].get("thread_date") or "")
print("\nsandstorm99 bare rows:", len(ss), "range:",
      ss[0][0].get("thread_date"), "->", ss[-1][0].get("thread_date"))
# nofun first row
nf = sorted([x for x in bare if x[0].get("author") == "nofun"],
            key=lambda x: x[0].get("thread_date") or "")
print("nofun bare rows:", len(nf), "first:", nf[0][0].get("thread_date") if nf else None,
      "|", nf[0][2].strip()[:120] if nf else "")
fb = sorted([x for x in bare if x[0].get("author") == "FredBikes9876"],
            key=lambda x: x[0].get("thread_date") or "")
print("FredBikes9876 bare rows:", len(fb), "first:", fb[0][0].get("thread_date") if fb else None,
      "|", fb[0][2].strip()[:120] if fb else "")
json.dump([{"date": r.get("thread_date"), "author": r.get("author"),
            "thread": r.get("thread_id"), "field": f, "text": s.strip(),
            "class": ("bare" if (r,f,s) in bare else "combo" if (r,f,s) in combo else "arno" if (r,f,s) in arno else "other")}
           for r, f, s in allrows],
          open("c1211_st2_rows_v2.json", "w"), indent=1)
print("\nwrote c1211_st2_rows_v2.json")
