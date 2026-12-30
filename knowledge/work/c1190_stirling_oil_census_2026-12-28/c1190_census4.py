#!/usr/bin/env python3
"""(1190) v4 — FINAL census. Fields: preshave + other ONLY (notes lines still
false-positive on prose: 'oil warmers', 'essential oil', 'fragrant oil',
'coconut oil', 'fragrance oil' — all retracted this run; soap/aftershave/
fragrance fields mix products in one comma segment, e.g. 'Stirling Black
Cherry aftershave, ... coconut oil').
Segment = one '|' piece or one line of preshave/other (dict values as 'Key: v').
A segment counts for scent S iff it contains 'stirling' AND an oil token
(oil | preshave | pre-shave | beard) AND NO soap-word (preshave-soap,
soap-bar, bar, shampoo, bath, butter, cube) AND S appears in one of two forms:
  A: Stirling['s| Soap Co.| Soap Company] [- ] S [allowed-follow]
  B: Stirling... (preshave|beard|oil) ... [- ] S [end/punct]
allowed-follow after S: end, '|', '-', '&', '/', '(', '.', ',', 'oil',
'preshave', 'pre', 'beard', 'shave' — so 'Stirling Black Cherry' does NOT
count as 'Stirling Black', and 'Stirling Vanilla Sandalwood' does NOT count
as 'Sandalwood'. 'OIL' = segment has the word 'oil'; else AMB (render form)."""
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
FOLLOW = r"(?:$|[\s]*[|\-&/().,]|[\s]+(?:oil|preshave|pre[\s\-]shave|beard|shave)\b)"
# PRE is OPTIONAL: scents named "Stirling X" carry their own Stirling
# ("Stirling Spice" must not require "stirling stirling spice"); the segment
# is already required to contain 'stirling' somewhere.
PRE = r"(?:stirling(?:'s| soap co\.?| soap company)?[\s\-]*|stirling soap co\.?[\s\-]*|stirling soap company[\s\-]*)?"
def pat_a(s):
    return re.compile(PRE + re.escape(s.lower()) + FOLLOW, re.I)
WORDRUN = r"(?:(?:preshave|pre[\s\-]shave|beard|oil|shave)[\s\-]*)"
def pat_b(s):
    return re.compile(r"stirling(?:'s| soap co\.?| soap company)?[\s\-]*" + WORDRUN + r"+" + re.escape(s.lower()) + r"(?:$|[\s]*[|\-&/().,])", re.I)
PA = {s: pat_a(s) for s in SCENTS}
PB = {s: pat_b(s) for s in SCENTS}
SOAP_RE = re.compile(r"preshave[\s\-]*soap|pre[\s\-]shave[\s\-]*soap|soap[\s\-]*bar|\bbar\b|shampoo|\bbath\b|butter|\bcube\b", re.I)
OIL_RE = re.compile(r"\boil\b|preshave|pre[\s\-]shave|beard", re.I)
rows=[]
for f in sorted(glob.glob("/home/hatch/workspace/sotd/sotd_20*_full.json")):
    rows.extend(json.load(open(f)))
print(f"corpus rows: {len(rows)}  max date: {max(r['thread_date'] for r in rows)}")
def segments(r):
    out=[]
    for f in ["preshave","other"]:
        v=r.get(f)
        if v is None: continue
        if isinstance(v,dict):
            for k,vals in v.items():
                for x in (vals if isinstance(vals,list) else [vals]): out.append(f"{k}: {x}")
        else:
            for piece in str(v).split("|"):
                out.extend(piece.split("\n"))
    return out
oil={s:[] for s in SCENTS}; amb={s:[] for s in SCENTS}
for r in rows:
    for seg in segments(r):
        t=seg.lower()
        if "stirling" not in t or SOAP_RE.search(t) or not OIL_RE.search(t): continue
        for s in SCENTS:
            if PA[s].search(t) or PB[s].search(t):
                (oil if re.search(r"\boil\b", t) else amb)[s].append((r,seg.strip()))
out={}
for s in SCENTS:
    h=oil[s]; a=amb[s]
    au=collections.Counter(x[0]["author"] for x in h)
    dates=sorted(x[0]["thread_date"] for x in h)
    out[s]=dict(oil_n=len(h), oil_authors=len(au), top=au.most_common(3),
        span=(dates[0],dates[-1]) if dates else None, amb_n=len(a),
        sample=[(x[0]["author"],x[0]["thread_date"],x[1][:130]) for x in h[:3]],
        amb_sample=[(x[0]["author"],x[0]["thread_date"],x[1][:130]) for x in a[:3]])
    print(f"{s}: OIL {len(h)} rows / {len(au)} authors span={out[s]['span']} | AMB {len(a)}")
json.dump(out, open("/home/hatch/workspace/sotd/knowledge/work/c1190_stirling_oil_census_2026-12-28/c1190_results.json","w"), indent=1, default=str)
print("\nTOTAL oil rows (sum):", sum(v["oil_n"] for v in out.values()))
print("TOTAL amb rows (sum):", sum(v["amb_n"] for v in out.values()))
print("scents with >=1 oil row:", sum(1 for v in out.values() if v["oil_n"]>0))
print("zero-oil scents:", [s for s,v in out.items() if v["oil_n"]==0])
