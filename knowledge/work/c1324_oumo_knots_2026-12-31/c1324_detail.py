#!/usr/bin/env python3
"""Detail: body copy of new knots; alt-feed diff vs 07:06 baseline; Dec-29 full-feed check for Elixir-2/ST-1 EX."""
import json, glob, re, html

def load(pat):
    ps = []
    for f in sorted(glob.glob(pat)):
        ps += json.load(open(f))["products"]
    return ps

new = load("watches/oumo_alt_p*.json")
base = load("/home/hatch/workspace/sotd/knowledge/work/c1322_ming_exceed_2026-12-31/watches/oumo_alt_p*.json")
print("new alt:", len(new), "baseline 07:06:", len(base))
base_handles = {p["handle"] for p in base}
added = [p for p in new if p["handle"] not in base_handles]
removed = [p for p in base if p["handle"] not in {p["handle"] for p in new}]
print(f"ADDED {len(added)}:")
for p in added:
    print(f"  + {p['title']!r} | created {p['created_at']} | published {p['published_at']} | handle {p['handle']}")
print(f"REMOVED {len(removed)}:")
for p in removed:
    print(f"  - {p['title']!r}")

def strip(h):
    return re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", h or ""))).strip()

for target in ["Tyrant T-11", "Manchuria M-10", "Emperor E-7", "Silk-3", "Vintage Badger",
               "Golden Tip (X-2)", "Super Fiber ST-3", "Elixir-1", "Pigsy - 2"]:
    for p in new:
        if target.lower() in p["title"].lower():
            print(f"\n### {p['title']} | created {p['created_at']} | price from {p['variants'][0]['price']} | variants: {[v['title'] for v in p['variants']]}")
            print("BODY:", strip(p.get("body_html"))[:1200])

# Dec-29 full feed (oumo.com, 591) for Elixir-2 / ST-1 EX / X-2
old = load("/home/hatch/workspace/sotd/knowledge/work/c1229_oumo_handles_2026-12-29/oumo_products_p*.json")
print("\nDec-29 full feed:", len(old))
for pat in ["Elixir-2", "Elixir - 2", "ST-1 EX", "X-2"]:
    hits = [p for p in old if re.search(re.escape(pat), " ".join([p.get("title",""), p.get("body_html","") or "", " ".join(p.get("tags",[]))]), re.I)]
    print(f"{pat!r} in Dec-29 feed: {len(hits)} -> {[p['title'] for p in hits]}")
# also: any knot listing in old feed not in new alt feed
new_handles = {p["handle"] for p in new}
missing = [p for p in old if "knot" in p["title"].lower() and p["handle"] not in new_handles]
print("knot listings in Dec-29 feed absent from alt feed:", [p["title"] for p in missing])
