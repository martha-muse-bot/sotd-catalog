#!/usr/bin/env python3
"""(1190) follow-up: Island Man oil — attested in dataset (1168 run) but NOT in the
live 36-oil store list. Full census + check for other Stirling scents whose oil
appears in the dataset but has no live oil listing."""
import json, glob, re, collections
rows=[]
for f in sorted(glob.glob("/home/hatch/workspace/sotd/sotd_20*_full.json")):
    rows.extend(json.load(open(f)))
FIELDS=["preshave","other","notes","soap","aftershave","fragrance"]
def ftext(r):
    parts=[]
    for f in FIELDS:
        v=r.get(f)
        if isinstance(v,dict): v=json.dumps(v)
        if v: parts.append(re.sub(r"\s+"," ",str(v)).strip())
    return " | ".join(parts)
OIL_RE=re.compile(r"\boil\b|preshave|pre[\s\-]shave|beard", re.I)
# every Stirling oil row: capture the preshave/other field string
oilrows=[]
for r in rows:
    t=ftext(r).lower()
    if "stirling" in t and OIL_RE.search(t):
        oilrows.append(r)
print("stirling+oil rows total:", len(oilrows))
# Island Man specifically
im=[r for r in oilrows if "island man" in ftext(r).lower()]
print("Island Man oil rows:", len(im))
for r in im:
    print("  ", r["author"], r["thread_date"], "|", re.sub(r"\s+"," ",str(r.get("preshave") or "")).strip()[:120], "|", re.sub(r"\s+"," ",str(r.get("other") or "")).strip()[:80])
# all distinct preshave-field strings mentioning stirling + oil token
strs=collections.Counter()
for r in oilrows:
    ps=str(r.get("preshave") or "")
    if ps and "stirling" in ps.lower():
        strs[re.sub(r"\s+"," ",ps).strip()] += 1
print("\ndistinct Stirling preshave-field oil strings:", len(strs))
for s,c in strs.most_common(60): print(f"  {c}x  {s[:130]}")
