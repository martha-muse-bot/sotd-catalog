#!/usr/bin/env python3
"""(1190) spot checks: SDM 2016 row; Weekend in Malibu author; I Rich Moose AMB;
Unscented AMB top authors; Coniferous/Autumn Glory singletons; Dunshire rows."""
import json, glob, re, collections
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
                for x in (vals if isinstance(vals,list) else [vals]): out.append(f"{k}: {x}")
        else: out.extend(str(v).split("|"))
    return out
def show(scent, want_oil=True, limit=12):
    print(f"\n== {scent} ({'OIL' if want_oil else 'AMB'}):")
    n=0
    for r in rows:
        for seg in segments(r):
            t=seg.lower()
            if "stirling" not in t or SOAP_RE.search(t) or not OIL_RE.search(t): continue
            if not re.search(r"(?<!\w)"+re.escape(scent.lower())+r"(?!\w)", t): continue
            is_oil = bool(re.search(r"\boil\b", t))
            if is_oil==want_oil:
                print(f"  {r['author']} {r['thread_date']} | {seg.strip()[:130]}")
                n+=1
                if n>=limit: return
show("Sharp Dressed Man", True, 4)
show("Weekend in Malibu", True, 6)
show("I, Rich Moose", False, 8)
show("Coniferous", True, 3)
show("Autumn Glory", True, 3)
show("Dunshire", True, 12)
# Unscented AMB top authors
amb_au=collections.Counter()
for r in rows:
    for seg in segments(r):
        t=seg.lower()
        if "stirling" not in t or SOAP_RE.search(t) or not OIL_RE.search(t): continue
        if not re.search(r"(?<!\w)unscented(?!\w)", t): continue
        if not re.search(r"\boil\b", t): amb_au[r["author"]]+=1
print("\n== Unscented AMB top authors:", amb_au.most_common(8))
# Unscented AMB sample strings
seen=set()
for r in rows:
    for seg in segments(r):
        t=seg.lower()
        if "stirling" not in t or SOAP_RE.search(t) or not OIL_RE.search(t): continue
        if not re.search(r"(?<!\w)unscented(?!\w)", t): continue
        if re.search(r"\boil\b", t): continue
        s=seg.strip()
        if s not in seen:
            print("  AMB-unscented:", r["author"], r["thread_date"], "|", s[:120]); seen.add(s)
        if len(seen)>=10: break
    if len(seen)>=10: break
