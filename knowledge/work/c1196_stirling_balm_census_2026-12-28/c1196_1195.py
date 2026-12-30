#!/usr/bin/env python3
"""(1196) side-check on open lead (1195): SoWasR3d/ohyeahyesmaam 'Stirling unscented pre shave' lines."""
import json, glob, re, collections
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
pool=[]
for i,r in enumerate(rows):
    if r["author"] not in ("SoWasR3d","ohyeahyesmaam"): continue
    for f,seg in segs(r, ["preshave","other","notes"]):
        t=seg.lower()
        if "stirling" in t and "unscented" in t and "pre" in t and "balm" not in t and "oil" not in t:
            pool.append((r["author"],r["thread_date"],f,seg.strip()))
print("pool rows:", len(pool))
c=collections.Counter((a,f) for a,_,f,_ in pool)
print(dict(c))
for a,d,f,s in pool[:12]:
    print(f"{a} {d} [{f}] {s[:160]!r}")
# distinct segment texts
print("\ndistinct texts:")
for txt,n in collections.Counter(s for _,_,_,s in pool).most_common(12):
    print(f"  {n:3d}  {txt[:140]!r}")
# does SoWasR3d ever log an explicit Stirling preshave SOAP or OIL in the same period?
print("\nSoWasR3d Stirling preshave-field tokens:")
tok=collections.Counter()
for i,r in enumerate(rows):
    if r["author"]!="SoWasR3d": continue
    for f,seg in segs(r, ["preshave"]):
        t=seg.lower()
        if "stirling" in t:
            tok[seg.strip()[:80]]+=1
for k,v in tok.most_common(15): print(f"  {v:3d}  {k!r}")
