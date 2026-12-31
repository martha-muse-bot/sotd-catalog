#!/usr/bin/env python3
"""Inspect TWOFACE products in the live Oumo alt feed."""
import json, glob, collections

ps = []
for f in sorted(glob.glob("/home/hatch/workspace/sotd/knowledge/work/c1331_twoface_2026-12-31/watches/oumo_alt_p*.json")):
    ps += json.load(open(f))["products"]
print("Oumo alt total:", len(ps))

tf = [p for p in ps if "twoface" in p["title"].lower() or "twoface" in p.get("handle","").lower()
      or any("twoface" in (t or "").lower() for t in p.get("tags", []))]
print("TWOFACE products:", len(tf))
print("vendors:", collections.Counter(p.get("vendor") for p in tf))
print("product_types:", collections.Counter(p.get("product_type") for p in tf))
print("tags sample:", collections.Counter(t for p in tf for t in p.get("tags", [])))
for p in tf:
    print("----", p["title"], "| handle:", p["handle"], "| created:", p.get("created_at"), "| published:", p.get("published_at"), "| price:", p["variants"][0]["price"] if p.get("variants") else None, "| avail:", [v.get("available") for v in p.get("variants", [])][:3])
    body = (p.get("body_html") or "")
    print("   body first 300 chars:", body[:300].replace("\n"," ")[:300])
