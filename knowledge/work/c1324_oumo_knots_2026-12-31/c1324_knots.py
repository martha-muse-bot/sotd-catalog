#!/usr/bin/env python3
"""Mine Oumo alt feed for knot listings: title/body/tag matches for every Update-Log knot."""
import json, glob, re

prods = []
for f in sorted(glob.glob("watches/oumo_alt_p*.json")):
    prods += json.load(open(f))["products"]
print("total alt products:", len(prods))

KNOTS = ["T-11","T-10","T-9","T-8","M-10","M-9","M-8","M-7","E-7","E-6","E-5",
         "Elixir-2","Elixir","X-2","Silk-3","Silk-2","Vintage Badger","ST-3 SHD","ST-3",
         "ST-1 EX","ST-1","Pigsy-2","Pigsy","Epoch","Kirin","ACE A-2","TWOFACE","The Unsullied",
         "Tyrant","Manchuria","Emperor"]
def hay(p):
    return " ".join([p.get("title",""), p.get("body_html","") or "", " ".join(p.get("tags",[]))])

# standalone knot SKUs: title contains "knot" and a knot name
print("\n== standalone knot listings (title has 'knot') ==")
for p in prods:
    t = p.get("title","")
    if "knot" in t.lower():
        vs = p.get("variants", [])
        avail = sum(1 for v in vs if v.get("available"))
        print(f"- {t!r} | created {p.get('created_at')} | published {p.get('published_at')} | price {vs[0].get('price') if vs else '?'} | variants {len(vs)} avail {avail} | tags {p.get('tags')}")

print("\n== knot-name mentions anywhere (title/body/tags) ==")
for k in KNOTS:
    hits = [p for p in prods if re.search(re.escape(k), hay(p), re.I)]
    titles = [p["title"] for p in hits]
    print(f"{k}: {len(hits)} products")
    for t in titles[:12]:
        print(f"    {t}")
