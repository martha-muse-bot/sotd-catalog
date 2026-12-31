#!/usr/bin/env python3
"""Numbering-gap checks in the alt feed + ST-1 variant check."""
import json, glob, re
ps = []
for f in sorted(glob.glob("watches/oumo_alt_p*.json")):
    ps += json.load(open(f))["products"]
def hay(p):
    return " ".join([p.get("title",""), p.get("body_html","") or "", " ".join(p.get("tags",[]))])
for pat in ["E-3","E-4","Silk-1","Silk ","Epoch-1","Epoch ","A-1","A-2","T-7","M-6","T-12","M-11","E-8",
            "ST-1 EX","EX Density","X-1","X-3","Meri-","Lotus","Rorschach","Sparrow","Origin"]:
    hits = [p["title"] for p in ps if re.search(re.escape(pat), hay(p), re.I)]
    print(f"{pat!r}: {len(hits)} -> {hits[:6]}")
for p in ps:
    if p["title"].startswith("Super Fiber - ST-1"):
        print("ST-1 variants:", [v["title"] for v in p["variants"]])
    if p["title"].startswith("EX Density ST-1"):
        print("EX Density ST-1 variants:", [v["title"] for v in p["variants"]], "created", p["created_at"])
