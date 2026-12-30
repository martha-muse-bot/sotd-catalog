#!/usr/bin/env python3
"""(1190) Stirling Beard & Pre-Shave Oil line — dataset census.
For each of the 36 maker-listed oil scents, count dataset rows that name
the scent + Stirling + an oil token (oil | preshave | pre-shave | beard).
Fields checked: preshave, other, notes, soap, aftershave, fragrance.
Also: overall Stirling-oil footprint, bare-oil rows, no-Stirling scent+oil rows.
Corpus: sotd_2016-2026_full.json (242,991 rows expected, max 2026-12-20)."""
import json, glob, re, collections

SCENTS = ["Christmas Eve","British Leather","Bonafide","Carmichael","Alighieri",
"Oud Sigma","Autumn Glory","Sandalwood","Stirling Black","Oro Valley","Deton-8",
"Stirling Clubman","Friends to the End","I, Rich Moose","Duke","Cool Blue",
"Campania","Margaritas in the Arctic","Ramblin' Man","Stirling Spice",
"Deep Blue Sea","Haverford","Piacenza","Arkadia","Sandpiper","Unscented",
"Stirling Gentleman","Sharp Dressed Man","Ozark Mountain","Mountain Man",
"Executive Man","Coniferous","Bergamot Lavender","Bay Rum","Barbershop",
"Baker Street"]

OIL_RE = re.compile(r"\boil\b|preshave|pre[\s\-]shave|beard", re.I)
FIELDS = ["preshave","other","notes","soap","aftershave","fragrance"]

def norm(s):
    if isinstance(s, dict): s = json.dumps(s)
    return re.sub(r"\s+", " ", (s or "")).strip()

rows = []
for f in sorted(glob.glob("/home/hatch/workspace/sotd/sotd_20*_full.json")):
    rows.extend(json.load(open(f)))
print(f"corpus rows: {len(rows)}  max date: {max(r['thread_date'] for r in rows)}")

def field_text(r):
    return " | ".join(norm(r.get(f)) for f in FIELDS if r.get(f))

results = {}
for scent in SCENTS:
    sre = re.compile(r"(?<!\w)" + re.escape(scent.lower()) + r"(?!\w)")
    hits = []
    for r in rows:
        t = field_text(r).lower()
        if "stirling" in t and sre.search(t) and OIL_RE.search(t):
            hits.append(r)
    authors = collections.Counter(h["author"] for h in hits)
    dates = sorted(h["thread_date"] for h in hits)
    results[scent] = dict(n=len(hits), authors=len(authors),
        top=authors.most_common(3),
        span=(dates[0], dates[-1]) if dates else None,
        sample=[(h["author"], h["thread_date"], norm(h.get("preshave") or h.get("other") or "")) for h in hits[:3]])
    print(f"{scent}: {len(hits)} rows / {len(authors)} authors  span={results[scent]['span']}")

# overall Stirling-oil footprint (any scent): preshave/other field with stirling + oil token
any_oil = [r for r in rows if "stirling" in field_text(r).lower() and OIL_RE.search(field_text(r).lower())]
print(f"\nOVERALL stirling+oil-token rows (any field): {len(any_oil)}")
# preshave-field only
ps = [r for r in rows if r.get("preshave") and "stirling" in r["preshave"].lower() and OIL_RE.search(r["preshave"].lower())]
print(f"preshave-field stirling+oil rows: {len(ps)}")
# bare stirling oil without any listed scent
bare = [r for r in any_oil if not any(re.search(r"(?<!\w)"+re.escape(s.lower())+r"(?!\w)", field_text(r).lower()) for s in SCENTS)]
print(f"bare (no listed scent) stirling+oil rows: {len(bare)}")
for r in bare[:10]:
    print("  BARE:", r["author"], r["thread_date"], "|", norm(r.get("preshave") or ""), "|", norm(r.get("other") or "")[:80])
# scent+oil WITHOUT 'stirling' anywhere in the checked fields (ambiguity pool)
for scent in SCENTS:
    sre = re.compile(r"(?<!\w)" + re.escape(scent.lower()) + r"(?!\w)")
    n = sum(1 for r in rows if sre.search(field_text(r).lower()) and OIL_RE.search(field_text(r).lower()) and "stirling" not in field_text(r).lower())
    if n: print(f"no-Stirling '{scent}'+oil rows: {n}")

json.dump({k: {**v, "sample": v["sample"]} for k, v in results.items()},
          open("/home/hatch/workspace/sotd/knowledge/work/c1190_stirling_oil_census_2026-12-28/c1190_results.json","w"), indent=1)
print("\nTOTAL attested rows (sum over scents):", sum(v["n"] for v in results.values()))
print("scents with >=1 row:", sum(1 for v in results.values() if v["n"]>0))
print("scents with 0 rows:", sum(1 for v in results.values() if v["n"]==0))
