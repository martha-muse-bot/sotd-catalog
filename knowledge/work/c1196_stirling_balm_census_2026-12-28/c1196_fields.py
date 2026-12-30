#!/usr/bin/env python3
"""(1196) field check: where do 'Stirling <scent> Balm' strings live?"""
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
# aftershave-field balm segments with Stirling
cnt=collections.Counter()
samples=collections.defaultdict(list)
for i,r in enumerate(rows):
    for f,seg in segs(r, ["aftershave"]):
        t=seg.lower()
        if "stirling" in t and "balm" in t:
            if "post-shave" in t or "post shave" in t: k="psb-explicit"
            elif "beard balm" in t: k="beard-explicit"
            else: k="bare"
            cnt[k]+=1
            if len(samples[k])<8: samples[k].append((r['author'],r['thread_date'],seg.strip()[:130]))
print("aftershave-field Stirling balm:", dict(cnt))
for k,v in samples.items():
    print(f"-- {k}:")
    for a,d,s in v: print(f"   {a} {d} | {s}")
# preshave/other-field bare balm sample
cnt2=collections.Counter(); samples2=collections.defaultdict(list)
for i,r in enumerate(rows):
    for f,seg in segs(r, ["preshave","other"]):
        t=seg.lower()
        if "stirling" in t and "balm" in t:
            if "post-shave" in t or "post shave" in t: k="psb-explicit"
            elif "beard balm" in t: k="beard-explicit"
            else: k="bare"
            cnt2[(f,k)]+=1
            if len(samples2[(f,k)])<6: samples2[(f,k)].append((r['author'],r['thread_date'],seg.strip()[:130]))
print("\npreshave/other-field Stirling balm:", dict(cnt2))
for k,v in samples2.items():
    print(f"-- {k}:")
    for a,d,s in v: print(f"   {a} {d} | {s}")
