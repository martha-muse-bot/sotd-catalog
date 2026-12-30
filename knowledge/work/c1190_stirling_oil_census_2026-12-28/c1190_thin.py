#!/usr/bin/env python3
"""(1190) print FULL matched segments for thin scents."""
import json, glob, re
rows=[]
for f in sorted(glob.glob("/home/hatch/workspace/sotd/sotd_20*_full.json")):
    rows.extend(json.load(open(f)))
FIELDS=["preshave","other","notes","soap","aftershave","fragrance"]
SOAP_RE = re.compile(r"preshave[\s\-]*soap|pre[\s\-]shave[\s\-]*soap|soap[\s\-]*bar|\bbar\b|shampoo|\bbath\b|butter|\bcube\b", re.I)
OIL_RE = re.compile(r"\boil\b|preshave|pre[\s\-]shave|beard", re.I)
def segments(r):
    out=[]
    for f in FIELDS:
        v=r.get(f)
        if v is None: continue
        if isinstance(v,dict):
            for k,vals in v.items():
                for x in (vals if isinstance(vals,list) else [vals]): out.append((f,f"{k}: {x}"))
        else:
            for piece in str(v).split("|"):
                for ln in piece.split("\n"): out.append((f,ln))
    return out
for scent in ["Christmas Eve","Sandalwood","Coniferous","Cool Blue","Stirling Black","Campania","Autumn Glory"]:
    print(f"\n===== {scent} =====")
    for r in rows:
        for f,seg in segments(r):
            t=seg.lower()
            if "stirling" not in t or SOAP_RE.search(t) or not OIL_RE.search(t): continue
            if not re.search(r"(?<!\w)"+re.escape(scent.lower())+r"(?!\w)", t): continue
            if not re.search(r"\boil\b", t): continue
            print(f"[{f}] {r['author']} {r['thread_date']}: {seg.strip()}")
