#!/usr/bin/env python3
"""(1192) follow-up: second-author crossover for the Beard & Pre-Shave Oil retitle.
- earliest 'beard & pre-shave oil' row per author (top 5 authors by date)
- latest 'stirling ... preshave oil' (no 'beard') row
- earliest 'beard oil' rows with actual Stirling-oil preshave-field strings"""
import json, glob, re, collections
rows=[]
for f in sorted(glob.glob("/home/hatch/workspace/sotd/sotd_20*_full.json")):
    rows.extend(json.load(open(f)))
def ftext(r):
    parts=[]
    for f in ["preshave","other","notes","soap","aftershave","fragrance"]:
        v=r.get(f)
        if isinstance(v,dict): v=json.dumps(v)
        if v: parts.append(re.sub(r"\s+"," ",str(v)).strip())
    return " | ".join(parts)

bpo=[]; pso=[]; bo=[]
for r in rows:
    t=ftext(r).lower()
    if "stirling" not in t: continue
    ps = str(r.get("preshave") or "").lower()
    if "beard & pre-shave oil" in t or "beard and pre-shave oil" in t:
        bpo.append((r["thread_date"], r["author"], re.sub(r"\s+"," ",str(r.get("preshave") or "")).strip()[:100]))
    if "preshave oil" in ps and "beard" not in ps:
        pso.append((r["thread_date"], r["author"], re.sub(r"\s+"," ",str(r.get("preshave") or "")).strip()[:100]))
bpo.sort(); pso.sort()
print("== 'Beard & Pre-Shave Oil' rows:", len(bpo))
seen=set()
for d,a,s in bpo:
    if a not in seen:
        print("  FIRST for", a, d, "|", s); seen.add(a)
    if len(seen)>=6: break
print("== latest 'Preshave Oil' (no beard) preshave-field rows:")
for d,a,s in pso[-8:]: print("  ", d, a, "|", s)
print("== count of 'Preshave Oil' rows by year:", dict(sorted(collections.Counter(d[:4] for d,_,_ in pso).items())))
print("== count of 'Beard & Pre-Shave Oil' rows by year:", dict(sorted(collections.Counter(d[:4] for d,_,_ in bpo).items())))
