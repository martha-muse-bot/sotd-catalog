#!/usr/bin/env python3
"""Tail watches for run 2026-12-22 ~20:06 EST (c1031): feeds already fetched by
c1031_watchdiff.py into watches/ (TS 20). Compare vs c1030 18:06 feeds."""
import json, re, hashlib, os
OLD = "/home/hatch/workspace/sotd/knowledge/work/c1030_dg_b14_pours_2026-12-22/watches/"
N = "/home/hatch/workspace/sotd/knowledge/work/c1031_wwbw_2026-12-22/watches/"
TS = "2026-12-22_20"
def sha(p):
    return hashlib.sha256(open(p,'rb').read()).hexdigest()[:12]
def norm_text(path):
    html = open(path, encoding='utf-8', errors='ignore').read()
    txt = re.sub(r'<script.*?</script>|<style.*?</style>', ' ', html, flags=re.S|re.I)
    txt = re.sub(r'<[^>]+>', ' ', txt)
    return re.sub(r'\s+', ' ', txt).strip()
o, n = norm_text(OLD+"scent_desc_2026-12-22_18.html"), norm_text(N+f"scent_desc_{TS}.html")
print(f"Scent Descriptions: {len(o)} vs {len(n)} chars, sha {sha(OLD+'scent_desc_2026-12-22_18.html')} vs {sha(N+f'scent_desc_{TS}.html')} -> {'NO CHANGE' if o==n else 'CHANGED'}")
def tfs_state(path):
    t = norm_text(path)
    return ('out of stock' in t.lower(), 'add to cart' in t.lower(), len(t))
for nm in ["tfs511_soap","tfs511_as","tfs75_soap","tfs75_as"]:
    o = tfs_state(OLD+f"{nm}_2026-12-22_18.html"); n = tfs_state(N+f"{nm}_{TS}.html")
    print(f"TFS {nm}: old {o} new {n} -> {'NO CHANGE' if o==n else 'CHANGED'}")
def load(p):
    d = json.load(open(p)); return d["products"] if isinstance(d, dict) and "products" in d else d
for tag, p1, p2 in [("StoneField", OLD+"stonefield_p1_2026-12-22_18.json", OLD+"stonefield_p2_2026-12-22_18.json")]:
    old = load(p1)+load(p2); new = load(N+"stonefield_p1_"+TS+".json")+load(N+"stonefield_p2_"+TS+".json")
    ot = {x["title"] for x in old}; nt = {x["title"] for x in new}
    print(f"{tag}: {len(old)}->{len(new)} products; Touque SKUs old {sum(1 for t in ot if 'Touque' in t)} new {sum(1 for t in nt if 'Touque' in t)}; added {sorted(nt-ot)[:5]} removed {sorted(ot-nt)[:5]}")
for f in [OLD+"touque_wc_2026-12-22_18.json", N+f"touque_wc_{TS}.json"]:
    d = json.load(open(f)); print("Touque WC:", f.split('/')[-1], len(d) if isinstance(d, list) else d.keys())
o = load(OLD+"av_products_2026-12-22_18.json"); n = load(N+"av_products_"+TS+".json")
oa = sum(1 for p in o if any(v.get("available") for v in p.get("variants", [])))
na = sum(1 for p in n if any(v.get("available") for v in p.get("variants", [])))
print(f"AVSC: {len(o)}->{len(n)} products, any-avail {oa}->{na}; titles added {sorted(set(p['title'] for p in n)-set(p['title'] for p in o))[:5]} removed {sorted(set(p['title'] for p in o)-set(p['title'] for p in n))[:5]}")
print("gatsby:", sha(OLD+"gatsby_shaving_2026-12-22_18.html"), "->", sha(N+f"gatsby_shaving_{TS}.html"))
