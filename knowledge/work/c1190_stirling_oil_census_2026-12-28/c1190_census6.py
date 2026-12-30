#!/usr/bin/env python3
"""(1190) v6 — FINAL. Same as v5, plus the balm guard: a segment may name TWO
products ('Stirling Deep Blue Sea Beard Oil + Mountain Man Beard Balm').
The oil token must attach to THIS scent: for a form-A match, 'oil' must occur
AFTER the scent match; if only 'balm' follows the scent, the row is the BALM
product and counts for nothing. Form-B matches (scent after the oil words)
are excluded if 'balm' follows the scent. This retires the AMB balm pollution
(107 Unscented + 9 Barbershop AMB rows were beard balm, not oil)."""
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
PRE = r"(?:stirling(?:'s| soap co\.?| soap company)?[\s\-]*|stirling soap co\.?[\s\-]*|stirling soap company[\s\-]*)?"
def pat_a(s): return re.compile(PRE + re.escape(s.lower()) + FOLLOW, re.I)
WORDRUN = r"(?:(?:preshave|pre[\s\-]shave|beard|oil|shave)[\s\-]*)"
def pat_b(s): return re.compile(r"stirling(?:'s| soap co\.?| soap company)?[\s\-]*" + WORDRUN + r"+" + re.escape(s.lower()) + r"(?:$|[\s]*[|\-&/().,])", re.I)
PA={s:pat_a(s) for s in SCENTS}; PB={s:pat_b(s) for s in SCENTS}
SOAP_RE = re.compile(r"preshave[\s\-]*soap|pre[\s\-]shave[\s\-]*soap|soap[\s\-]*bar|\bbar\b|shampoo|\bbath\b|butter|\bcube\b", re.I)
OIL_RE = re.compile(r"\boil\b|preshave|pre[\s\-]shave|beard", re.I)
rows=[]
for f in sorted(glob.glob("/home/hatch/workspace/sotd/sotd_20*_full.json")):
    rows.extend(json.load(open(f)))
def segs(r, fields):
    out=[]
    for f in fields:
        v=r.get(f)
        if v is None: continue
        if isinstance(v,dict):
            for k,vals in v.items():
                for x in (vals if isinstance(vals,list) else [vals]): out.append((f,f"{k}: {x}"))
        else:
            for piece in str(v).split("|"):
                for ln in piece.split("\n"): out.append((f,ln))
    return out
def match(seg):
    """Returns (scent, 'oil'|'amb'|None)."""
    t=seg.lower()
    if "stirling" not in t or SOAP_RE.search(t) or not OIL_RE.search(t): return None
    for s in SCENTS:
        m = PA[s].search(t)
        if m:
            after = t[m.end():]
            if re.search(r"\boil\b", after): return (s, "oil")
            if re.search(r"\bbalm\b", after): return None  # the balm product
            if re.search(r"preshave|pre[\s\-]shave|beard", after): return (s, "amb")
            return None
        m = PB[s].search(t)
        if m:
            after = t[m.end():]
            if re.search(r"\bbalm\b", after): return None
            return (s, "oil")
    return None
A={s:set() for s in SCENTS}; B={s:set() for s in SCENTS}
Aamb={s:set() for s in SCENTS}; Bamb={s:set() for s in SCENTS}
detail={}
for i,r in enumerate(rows):
    for f,seg in segs(r, ["preshave","other"]):
        m=match(seg)
        if m:
            s,kind=m
            (A if kind=="oil" else Aamb)[s].add(i)
            detail.setdefault((s,i),[]).append((f,seg.strip()))
    for f,seg in segs(r, ["notes"]):
        if len(seg.strip())>160: continue
        m=match(seg)
        if m:
            s,kind=m
            (B if kind=="oil" else Bamb)[s].add(i)
            detail.setdefault((s,i),[]).append((f,seg.strip()))
out={}
for s in SCENTS:
    ids=A[s]|B[s]; amb_ids=Aamb[s]|Bamb[s]
    au=collections.Counter(rows[i]["author"] for i in ids)
    dates=sorted(rows[i]["thread_date"] for i in ids)
    out[s]=dict(oil_n=len(ids), compA=len(A[s]), compB=len(B[s]),
        oil_authors=len(au), top=au.most_common(3),
        span=(dates[0],dates[-1]) if dates else None, amb_n=len(amb_ids),
        compA_amb=len(Aamb[s]), compB_amb=len(Bamb[s]))
    print(f"{s}: OIL {len(ids)} (A:{len(A[s])} B:{len(B[s])}) / {len(au)} authors span={out[s]['span']} | AMB {len(amb_ids)} (A:{len(Aamb[s])} B:{len(Bamb[s])})")
json.dump(out, open("/home/hatch/workspace/sotd/knowledge/work/c1190_stirling_oil_census_2026-12-28/c1190_results.json","w"), indent=1, default=str)
print("\nTOTAL oil rows:", sum(v["oil_n"] for v in out.values()))
print("TOTAL amb rows:", sum(v["amb_n"] for v in out.values()))
print("scents >=1 oil row:", sum(1 for v in out.values() if v["oil_n"]>0))
print("zero-oil scents:", [s for s,v in out.items() if v["oil_n"]==0])
print("\n===== Barbershop rows (all) =====")
for i in sorted(A["Barbershop"]|B["Barbershop"]|Aamb["Barbershop"]|Bamb["Barbershop"]):
    r=rows[i]
    print(f"  {r['author']} {r['thread_date']} | " + " ;; ".join(f"{f}: {sg[:120]}" for f,sg in detail[("Barbershop",i)]))
print("\n===== thin scents (<=3 oil rows) =====")
for s in SCENTS:
    if 0 < out[s]["oil_n"] <= 3:
        print(f"-- {s} ({out[s]['oil_n']} rows):")
        for i in sorted(A[s]|B[s]):
            r=rows[i]
            print(f"  {r['author']} {r['thread_date']} | " + " ;; ".join(f"{f}: {sg[:140]}" for f,sg in detail[(s,i)]))
