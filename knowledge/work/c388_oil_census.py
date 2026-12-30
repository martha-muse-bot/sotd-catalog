# (388) follow-up: genuine Stirling beard/pre-shave oil product strings, all years.
import json, glob, re
from collections import Counter
oil = re.compile(r"beard oil|pre-shave oil|preshave oil|shave oil", re.I)
tot=Counter(); byyear=Counter(); examples=[]
for f in sorted(glob.glob("sotd_20*_full.json")):
    yr=f[5:9]
    for r in json.load(open(f)):
        for fld in ("preshave","aftershave","fragrance","soap","other"):
            v=str(r.get(fld) or "")
            if "stirling" in v.lower() and oil.search(v):
                tot[v]+=1; byyear[yr]+=1
                if len(examples)<15: examples.append((r.get("thread_date"), r.get("author"), fld, v))
print("genuine Stirling beard/pre-shave oil product strings (all years):", sum(tot.values()))
print("by year:", dict(sorted(byyear.items())))
for t,v in tot.most_common(20): print(v, "|", t)
print("--- examples ---")
for e in examples: print(e)
