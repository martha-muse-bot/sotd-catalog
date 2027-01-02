#!/usr/bin/env python3
"""Find product titles in the June 2026 capture: card heading markup, JSON-LD, and title contexts per handle."""
import re
s = open("coll_ti_20260607.html", encoding="utf-8", errors="replace").read()
print("pagination markers:", {w: s.lower().count(w) for w in ["pagination", "page=2", "next page", "load more"]})
# card heading variants
for pat in [r'card__heading[^>]*>\s*([^<]{3,120})', r'card-information__text[^>]*>\s*([^<]{3,120})', r'full-unstyled-link[^>]*>\s*([^<]{3,120})']:
    hits = re.findall(pat, s)
    print(pat[:30], "->", len(hits), hits[:20])
# JSON-LD product names
print("JSON-LD names:", re.findall(r'"name"\s*:\s*"([^"]+)"', s)[:30])
# title contexts around each grid handle
handles = ["titanium-color-engraving-brush-handle-only-handle-1",
 "titanium-classic-narrow-version-shaving-brush-handle",
 "titanium-color-engraving-van-gogh-starry-night-brush-handle-only-handle-1",
 "titanium-color-engraving-van-gogh-starry-night-brush-handle-only-handle-2",
 "titanium-tomahawk"]
for h in handles:
    idx = s.find('/products/' + h)
    print(f"\n--- {h} ---")
    print(repr(s[max(0,idx-400):idx+200].replace("\n"," ")))
