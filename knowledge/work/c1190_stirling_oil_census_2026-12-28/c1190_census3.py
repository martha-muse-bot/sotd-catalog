#!/usr/bin/env python3
"""(1190) v3 — SEGMENT-level census. A segment is one '|' piece of one field
(or one dict-value of the 'other' field, serialised as 'Key: value').
A segment counts as an OIL hit for scent S iff it contains 'stirling' AND S
AND an oil token (oil | preshave | pre-shave | beard) AND NOT a soap-word
(soap | bar | shampoo | bath | butter | cube) — the Stirling Pre-Shave Soap
is a different product and was polluting the field-level census (v2 killed).
Segments with stirling+S+preshave but NO 'oil' and NO soap-word are counted
separately as AMBIGUOUS (rendered 'Preshave' strings = oil per (1168), but a
bare 'pre shave' can also be soap shorthand).
Scents: 36 live + delisted candidates found in preshave strings:
Island Man, Ben Franklin, Hipster, Agar, Dunshire, Weekend in Malibu."""
import json, glob, re, collections
SCENTS = ["Christmas Eve","British Leather","Bonafide","Carmichael","Alighieri",
"Oud Sigma","Autumn Glory","Sandalwood","Stirling Black","Oro Valley","Deton-8",
"Stirling Clubman","Friends to the End","I, Rich Moose","Duke","Cool Blue",
"Campania","Margaritas in the Arctic","Ramblin' Man","Stirling Spice",
"Deep Blue Sea","Haverford","Piacenza","Arkadia","Sandpiper","Unscented",
"Stirling Gentleman","Sharp Dressed Man","Ozark Mountain","Mountain Man",
"Executive Man","Coniferous","Bergamot Lavender","Bay Rum","Barbershop",
"Baker Street",
"Island Man","Ben Franklin","Hipster","Agar","Dunshire","Weekend in Malibu"]
SRE = {s: re.compile(r"(?<!\w)" + re.escape(s.lower()) + r"(?!\w)") for s in SCENTS}
OIL_RE = re.compile(r"\boil\b|preshave|pre[\s\-]shave|beard", re.I)
# NOTE: bare \bsoap\b NOT excluded — the brand name "Stirling Soap Company"
# contains it. Exclude only preshave-soap phrasings + bar/shampoo/bath/butter/cube.
SOAP_RE = re.compile(r"preshave[\s\-]*soap|pre[\s\-]shave[\s\-]*soap|soap[\s\-]*bar|\bbar\b|shampoo|\bbath\b|butter|\bcube\b", re.I)
# v3c: notes back IN, but segments split on "|" AND newline — a notes blob is a
# multi-line SOTD template, and cross-line matches false-positive (SDM 2016-05-08:
# wife's "RazoRock Essential Oil" line + his "Stirling Sharp Dressed Man" soap
# line; Banes_Pubes 2017-01-30/31 Baker Street soap + WK Beard Oil lines).
FIELDS = ["preshave","other","notes","soap","aftershave","fragrance"]
rows=[]
for f in sorted(glob.glob("/home/hatch/workspace/sotd/sotd_20*_full.json")):
    rows.extend(json.load(open(f)))
print(f"corpus rows: {len(rows)}  max date: {max(r['thread_date'] for r in rows)}")

def segments(r):
    out=[]
    for f in FIELDS:
        v=r.get(f)
        if v is None: continue
        if isinstance(v,dict):
            for k,vals in v.items():
                for x in (vals if isinstance(vals,list) else [vals]):
                    out.append(f"{k}: {x}")
        else:
            for piece in str(v).split("|"):
                out.extend(piece.split("\n"))
    return out

oil={s:[] for s in SCENTS}; amb={s:[] for s in SCENTS}
for r in rows:
    for seg in segments(r):
        t=seg.lower()
        if "stirling" not in t: continue
        if SOAP_RE.search(t): continue
        if not OIL_RE.search(t): continue
        for s in SCENTS:
            if SRE[s].search(t):
                if re.search(r"\boil\b", t):
                    oil[s].append((r,seg.strip()))
                else:
                    amb[s].append((r,seg.strip()))
out={}
for s in SCENTS:
    h=oil[s]; a=amb[s]
    au=collections.Counter(x[0]["author"] for x in h)
    dates=sorted(x[0]["thread_date"] for x in h)
    out[s]=dict(oil_n=len(h), oil_authors=len(au), top=au.most_common(3),
        span=(dates[0],dates[-1]) if dates else None, amb_n=len(a),
        sample=[(x[0]["author"],x[0]["thread_date"],x[1][:110]) for x in h[:3]])
    print(f"{s}: OIL {len(h)} rows / {len(au)} authors span={out[s]['span']} | AMB {len(a)}")
json.dump(out, open("/home/hatch/workspace/sotd/knowledge/work/c1190_stirling_oil_census_2026-12-28/c1190_results.json","w"), indent=1, default=str)
print("\nTOTAL oil rows (sum):", sum(v["oil_n"] for v in out.values()))
print("TOTAL amb rows (sum):", sum(v["amb_n"] for v in out.values()))
print("scents with >=1 oil row:", sum(1 for v in out.values() if v["oil_n"]>0))
print("scents with 0 oil rows:", [s for s,v in out.items() if v["oil_n"]==0])
