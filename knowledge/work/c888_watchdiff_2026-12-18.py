#!/usr/bin/env python3
"""(888) run — standing watches: B&M (478), Stirling (756), CL (e), Scent Descriptions (846)."""
import json, glob, re, html
def load(pat):
    out={}
    for f in sorted(glob.glob(pat)):
        for p in json.load(open(f)).get("products", []):
            out[p["handle"]]=p
    return out
def avail(p):
    return any((v.get("available") for v in p.get("variants", [])))
for name, old_pat, new_pat in [
  ("B&M","bm_products_2026-12-18_03.json","bm_products_2026-12-18_05.json"),
  ("CL","cl_products_2026-12-18_03.json","cl_products_2026-12-18_05.json"),
  ("Stirling","st?_products_2026-12-18_03.json","st?_products_2026-12-18_05.json")]:
    o=load(old_pat); n=load(new_pat)
    flips=[h for h in o if h in n and avail(o[h])!=avail(n[h])]
    added=[h for h in n if h not in o]; gone=[h for h in o if h not in n]
    print(f"{name}: old={len(o)} new={len(n)} any-avail old={sum(avail(p) for p in o.values())} new={sum(avail(p) for p in n.values())} flips={flips} added={added} gone={gone}")
# Scent Descriptions normalized-text diff vs the 03:06 extraction
def norm_text(path):
    t=open(path, encoding="utf-8", errors="replace").read()
    t=re.sub(r"<script.*?</script>|<style.*?</style>", " ", t, flags=re.S)
    t=re.sub(r"<[^>]+>", "\n", t)
    t=html.unescape(t)
    t="\n".join(ln.strip() for ln in t.splitlines() if ln.strip())
    return t
old=norm_text("c862_scent_descriptions_2026-12-18.html")
new=norm_text("c888_scent_descriptions_2026-12-18.html")
print(f"Scent Descriptions: old={len(old)} chars new={len(new)} chars identical={old==new}")
if old!=new:
    import difflib
    for ln in list(difflib.unified_diff(old.splitlines(), new.splitlines(), lineterm=""))[:40]:
        print(ln)
# CL TBD titles still listed?
cl=load("cl_products_2026-12-18_05.json")
tbd=[h for h in cl if "to-be-discontinued" in h.lower() or "discontinued" in cl[h].get("title","").lower()]
print("CL products:", sorted((h, cl[h].get("title")) for h in cl))
print("CL TBD-titled:", tbd)
