#!/usr/bin/env python3
"""(1190) single-pass census: field text computed once per row, all 36 scents tested."""
import json, glob, re, collections
SCENTS = ["Christmas Eve","British Leather","Bonafide","Carmichael","Alighieri",
"Oud Sigma","Autumn Glory","Sandalwood","Stirling Black","Oro Valley","Deton-8",
"Stirling Clubman","Friends to the End","I, Rich Moose","Duke","Cool Blue",
"Campania","Margaritas in the Arctic","Ramblin' Man","Stirling Spice",
"Deep Blue Sea","Haverford","Piacenza","Arkadia","Sandpiper","Unscented",
"Stirling Gentleman","Sharp Dressed Man","Ozark Mountain","Mountain Man",
"Executive Man","Coniferous","Bergamot Lavender","Bay Rum","Barbershop",
"Baker Street"]
SRE = {s: re.compile(r"(?<!\w)" + re.escape(s.lower()) + r"(?!\w)") for s in SCENTS}
OIL_RE = re.compile(r"\boil\b|preshave|pre[\s\-]shave|beard", re.I)
FIELDS = ["preshave","other","notes","soap","aftershave","fragrance"]
rows=[]
for f in sorted(glob.glob("/home/hatch/workspace/sotd/sotd_20*_full.json")):
    rows.extend(json.load(open(f)))
print(f"corpus rows: {len(rows)}  max date: {max(r['thread_date'] for r in rows)}")
hits = {s: [] for s in SCENTS}
any_oil=[]; bare=[]
for r in rows:
    parts=[]
    for f in FIELDS:
        v=r.get(f)
        if isinstance(v,dict): v=json.dumps(v)
        if v: parts.append(re.sub(r"\s+"," ",str(v)).strip())
    t=" | ".join(parts).lower()
    if "stirling" not in t or not OIL_RE.search(t): continue
    any_oil.append(r)
    matched=False
    for s in SCENTS:
        if SRE[s].search(t):
            hits[s].append(r); matched=True
    if not matched: bare.append(r)
out={}
for s in SCENTS:
    h=hits[s]; au=collections.Counter(x["author"] for x in h)
    dates=sorted(x["thread_date"] for x in h)
    out[s]=dict(n=len(h), authors=len(au), top=au.most_common(3),
        span=(dates[0],dates[-1]) if dates else None,
        sample=[(x["author"],x["thread_date"],re.sub(r"\s+"," ",str(x.get("preshave") or x.get("other") or "")).strip()[:110]) for x in h[:3]])
    print(f"{s}: {len(h)} rows / {len(au)} authors  span={out[s]['span']}")
print(f"\nOVERALL stirling+oil-token rows: {len(any_oil)}")
print(f"bare (no listed scent): {len(bare)}")
for r in bare[:12]:
    print("  BARE:", r["author"], r["thread_date"], "|", re.sub(r"\s+"," ",str(r.get("preshave") or "")).strip()[:110], "|", re.sub(r"\s+"," ",str(r.get("other") or "")).strip()[:70])
# no-Stirling scent+oil rows (ambiguity pool)
for s in SCENTS:
    n=0
    for r in rows:
        parts=[]
        for f in FIELDS:
            v=r.get(f)
            if isinstance(v,dict): v=json.dumps(v)
            if v: parts.append(re.sub(r"\s+"," ",str(v)).strip())
        t=" | ".join(parts).lower()
        if SRE[s].search(t) and OIL_RE.search(t) and "stirling" not in t: n+=1
    if n: print(f"no-Stirling '{s}'+oil rows: {n}")
json.dump(out, open("/home/hatch/workspace/sotd/knowledge/work/c1190_stirling_oil_census_2026-12-28/c1190_results.json","w"), indent=1)
print("\nTOTAL attested rows (sum over scents):", sum(v["n"] for v in out.values()))
print("scents >=1 row:", sum(1 for v in out.values() if v["n"]>0))
print("scents 0 rows:", sum(1 for v in out.values() if v["n"]==0))
