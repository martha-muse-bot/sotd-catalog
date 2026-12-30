#!/usr/bin/env python3
"""(1196) v2 (fixes v1 composite bug: balm must precede oil in after-text) — Stirling Beard Balm line dataset census.
Method (mirrors c1190_census7, adapted for the balm/balm ambiguity):
- A: preshave/other fields. scent + 'balm' after it (bare or 'beard balm'),
  EXCLUDING segments carrying post-shave/aftershave markers ('post-shave',
  'post shave', 'aftershave', 'AS/' label, 'with menthol', 'glacial'),
  or other-product tokens ('oil','soap','shampoo','bath','butter','splash','edt').
  Explicit 'beard balm' in the aftershave field also counts (misplaced rows).
- B: notes lines <=160 chars. Requires 'beard balm' explicitly, or a 'Beard:'
  label + 'balm'. Bare 'Stirling X Balm' notes lines go to the AMB pool
  (post-shave balm and beard balm share the bare form; field is the only
  disambiguator there).
- AMB pool: notes-line bare balm mentions per scent (NOT counted as beard balm).
- PSB pool: segments excluded as post-shave balm (for the record).
"""
import json, glob, re, collections
SCENTS = ["Christmas Eve","British Leather","Bonafide","Carmichael","Alighieri",
"Oud Sigma","Autumn Glory","Sandalwood","Stirling Black","Oro Valley","Deton-8",
"Stirling Clubman","Friends to the End","I, Rich Moose","Duke","Cool Blue",
"Campania","Margaritas in the Arctic","Ramblin' Man","Stirling Spice",
"Deep Blue Sea","Haverford","Piacenza","Arkadia","Sandpiper","Unscented",
"Stirling Gentleman","Sharp Dressed Man","Ozark Mountain","Mountain Man",
"Executive Man","Coniferous","Bergamot Lavender","Bay Rum","Barbershop",
"Baker Street",
"Arlen","Light-ish Red","Mediterranean Man","Outdoor Man","Stirling Green",
"The Fresher","Triumph","West Indies Lime","Island Man",
# delisted-oil scents: were they ever balms? (candidates, expect 0)
"Ben Franklin","Hipster","Agar","Dunshire","Weekend in Malibu"]
FOLLOW = r"(?:$|[\s]*[|\-&/().,]|[\s]+(?:balm|beard|oil|preshave|pre[\s\-]shave|shave)\b)"
STIR = r"stirling(?:'s| soap co\.?| soap company)?[\s\-:]+"
def pat_a(s):
    if s.lower().startswith("stirling "):
        return re.compile(r"(" + re.escape(s.lower()) + r")" + FOLLOW, re.I)
    return re.compile(STIR + r"(" + re.escape(s.lower()) + r")" + FOLLOW, re.I)
WORDRUN = r"(?:(?:beard|balm|preshave|pre[\s\-]shave)[\s\-:]*)"
def pat_b(s):
    return re.compile(STIR + WORDRUN + r"+(" + re.escape(s.lower()) + r")(?:$|[\s]*[|\-&/().,])", re.I)
PA={s:pat_a(s) for s in SCENTS}; PB={s:pat_b(s) for s in SCENTS}
PSB_RE = re.compile(r"post[\s\-]shave|aftershave|after[\s\-]shave|^as/|as: balm|with menthol|glacial", re.I)
OTHER_RE = re.compile(r"\boil\b|preshave[\s\-]*soap|pre[\s\-]shave[\s\-]*soap|shampoo|\bbath\b|butter|\bsplash\b|\bedt\b|\bedp\b|solid cologne", re.I)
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
def match_field(seg):
    """preshave/other (and aftershave-field beard-explicit): returns scent or None; 'psb' if post-shave."""
    t=seg.lower()
    if "stirling" not in t or "balm" not in t: return None
    if PSB_RE.search(t): return "psb"
    if OTHER_RE.search(t): return "otherprod"
    for s in SCENTS:
        m = PA[s].search(t)
        if m:
            after = t[m.end(1):]
            bm = re.search(r"\bbalm\b", after); ol = re.search(r"\boil\b", after)
            if bm and (not ol or bm.start() < ol.start()): return s
            continue
        m = PB[s].search(t)
        if m: return s
    return None
def match_notes(seg):
    """notes lines: requires beard token; bare balm -> 'amb'."""
    t=seg.lower()
    if "stirling" not in t or "balm" not in t: return None
    if PSB_RE.search(t): return "psb"
    if OTHER_RE.search(t): return "otherprod"
    for s in SCENTS:
        m = PA[s].search(t)
        if m:
            after = t[m.end(1):]
            bm = re.search(r"\bbalm\b", after); ol = re.search(r"\boil\b", after)
            if bm and (not ol or bm.start() < ol.start()):
                if re.search(r"\bbeard\b", t): return s
                return "amb:" + s
            continue
        m = PB[s].search(t)
        if m:
            if re.search(r"\bbeard\b", t): return s
            return "amb:" + s
    return None
A={s:set() for s in SCENTS}; B={s:set() for s in SCENTS}
AMB={s:set() for s in SCENTS}
psb_n=0; otherprod_n=0
detail={}
for i,r in enumerate(rows):
    for f,seg in segs(r, ["preshave","other"]):
        m=match_field(seg)
        if m=="psb": psb_n+=1
        elif m=="otherprod": otherprod_n+=1
        elif m:
            A[m].add(i); detail.setdefault((m,i),[]).append((f,seg.strip()))
    for f,seg in segs(r, ["aftershave"]):
        if "beard balm" in seg.lower():
            m=match_field(seg)
            if m and m not in ("psb","otherprod"):
                A[m].add(i); detail.setdefault((m,i),[]).append((f,seg.strip()))
    for f,seg in segs(r, ["notes"]):
        if len(seg.strip())>160: continue
        m=match_notes(seg)
        if m=="psb": psb_n+=1
        elif m=="otherprod": otherprod_n+=1
        elif m and m.startswith("amb:"):
            AMB[m[4:]].add(i)
        elif m:
            B[m].add(i); detail.setdefault((m,i),[]).append((f,seg.strip()))
out={}
for s in SCENTS:
    ids=A[s]|B[s]
    au=collections.Counter(rows[i]["author"] for i in ids)
    dates=sorted(rows[i]["thread_date"] for i in ids)
    out[s]=dict(balm_n=len(ids), compA=len(A[s]), compB=len(B[s]),
        balm_authors=len(au), top=au.most_common(3),
        span=(dates[0],dates[-1]) if dates else None, amb_n=len(AMB[s]))
    print(f"{s}: BALM {len(ids)} (A:{len(A[s])} B:{len(B[s])}) / {len(au)} authors span={out[s]['span']} | AMB-notes {len(AMB[s])}")
json.dump(out, open("c1196_results_v2.json","w"), indent=1, default=str)
print("\nTOTAL beard-balm rows:", sum(v["balm_n"] for v in out.values()))
print("TOTAL AMB-notes rows:", sum(v["amb_n"] for v in out.values()))
print("psb-excluded segments:", psb_n, "| otherprod-excluded:", otherprod_n)
print("scents >=1 balm row:", sum(1 for v in out.values() if v["balm_n"]>0))
print("zero-balm scents:", [s for s,v in out.items() if v["balm_n"]==0])
print("\n===== thin scents (<=3 balm rows) =====")
for s in SCENTS:
    if 0 < out[s]["balm_n"] <= 3:
        print(f"-- {s} ({out[s]['balm_n']} rows):")
        for i in sorted(A[s]|B[s]):
            r=rows[i]
            print(f"  {r['author']} {r['thread_date']} | " + " ;; ".join(f"{f}: {sg[:140]}" for f,sg in detail[(s,i)]))
