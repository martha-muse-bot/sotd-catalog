#!/usr/bin/env python3
"""(1196) verify the 3 multi-row scents by reading every counted row."""
import json, glob, re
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
for scent in ("Deep Blue Sea","Stirling Gentleman","Barbershop"):
    print(f"===== {scent} =====")
    for i,r in enumerate(rows):
        for f,seg in segs(r, ["preshave","other","aftershave"]):
            t=seg.lower()
            if "stirling" in t and scent.lower() in t and "beard balm" in t:
                print(f"  {r['author']} {r['thread_date']} [{f}] {seg.strip()[:150]!r}")
