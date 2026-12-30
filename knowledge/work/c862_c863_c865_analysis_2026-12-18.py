#!/usr/bin/env python3
"""Run 2026-12-18 ~03:06 CST — (862) Bonafide/Oud Sigma per-format calls,
(863) WEAK-pair support (sitemap lastmod check), (865) D-503 per-format
re-derivation from sitemap handles, + standing watches.
"""
import json, re, os, glob
from urllib.parse import urlparse

W = os.path.dirname(os.path.abspath(__file__))

def load_feed(pattern):
    prods = []
    for f in sorted(glob.glob(os.path.join(W, pattern))):
        d = json.load(open(f))
        prods.extend(d.get("products", []))
    return prods

def avail(p):
    return any(v.get("available") for v in p.get("variants", []))

# ---------- 1. WATCHDIFF vs 01:06 feeds ----------
def diff(old_pat, new_pat, label):
    old = {p["handle"]: p for p in load_feed(old_pat)}
    new = {p["handle"]: p for p in load_feed(new_pat)}
    flips, added, removed = [], [], []
    for h, p in new.items():
        if h not in old:
            added.append(h)
        elif avail(p) != avail(old[h]):
            flips.append((h, avail(old[h]), avail(p)))
    for h in old:
        if h not in new:
            removed.append(h)
    print(f"== {label}: old {len(old)} new {len(new)} ==")
    print("  added:", added)
    print("  removed:", removed)
    print("  flips (handle, old_avail, new_avail):", flips)
    return old, new

bm_old, bm_new = diff("bm_products_2026-12-18_01.json", "bm_products_2026-12-18_03.json", "B&M (478)")
cl_old, cl_new = diff("cl_products_2026-12-18_03.json", "cl_products_2026-12-18_03.json", "CL (e) [self-diff sanity]")
# CL: compare against the 01:06 file actually
cl_old2 = {p["handle"]: p for p in load_feed("cl_products_2026-12-18_01.json")}
print("  CL 01:06 count:", len(cl_old2), "03:06 count:", len(cl_new))
for h, p in cl_new.items():
    if h in cl_old2 and avail(p) != avail(cl_old2[h]):
        print("  CL FLIP:", h, avail(cl_old2[h]), "->", avail(p))
st_old = {p["handle"]: p for p in load_feed("st?_products_2026-12-18_01.json")}
st_new = {p["handle"]: p for p in load_feed("st?_products_2026-12-18_03.json")}
print(f"== Stirling (756): old {len(st_old)} new {len(st_new)} ==")
st_flips = [(h, avail(st_old[h]), avail(p)) for h, p in st_new.items()
            if h in st_old and avail(p) != avail(st_old[h])]
print("  flips:", st_flips)
print("  added:", [h for h in st_new if h not in st_old])
print("  removed:", [h for h in st_old if h not in st_new])
print("  any-avail old:", sum(avail(p) for p in st_old.values()),
      "new:", sum(avail(p) for p in st_new.values()))

# ---------- 2. (862) Bonafide / Oud Sigma live records ----------
print("\n== (862) Bonafide / Oud Sigma live records ==")
for core in ("bonafide", "oud-sigma"):
    print(f"-- {core} --")
    for p in sorted(st_new.values(), key=lambda x: x["handle"]):
        if p["handle"].startswith(core):
            print(f"  {p['handle']}: created {p.get('created_at','')[:10]} "
                  f"published {p.get('published_at','')[:10]} avail {avail(p)} "
                  f"tags {p.get('tags')}")
            body = re.sub(r"<[^>]+>", " ", p.get("body_html") or "").strip()
            body = re.sub(r"\s+", " ", body)
            print(f"     body: {body[:400]}")

# ---------- 3. (865) D-503 per-format presence across sitemap captures ----------
CAPS = [
    ("2023-02-03", "c841_sitemap_2023-02-03.xml"),
    ("2023-03-19", "c841_sitemap_2023-03-19.xml"),
    ("2023-06-28", "c841_sitemap_2023-06-28.xml"),
    ("2023-08-10", "c841_sitemap_2023-08-10.xml"),
    ("2023-10-17", "c841_sitemap_2023-10-17.xml"),
    ("2023-11-10", "c841_sitemap_2023-11-10.xml"),
    ("2023-12-12", "c841_sitemap_2023-12-12.xml"),
    ("2024-01-07", "c841_sitemap_2024-01-07.xml"),
    ("2024-02-04", "c841_sitemap_2024-02-04.xml"),
    ("2024-03-30", "c841_sitemap_2024-03-30.xml"),
    ("2024-04-01", "c841_sitemap_2024-04-01.xml"),
    ("2024-07-13", "c841_sitemap_2024-07-13.xml"),
    ("2024-11-08", "c855_sitemap_2024-11-08.xml"),
    ("2025-03-19", "c855_sitemap_2025-03-19.xml"),
    ("2025-04-06", "c855_sitemap_2025-04-06.xml"),
    ("2025-07-04", "c841_sitemap_2025-07-04.xml"),
    ("2025-08-18", "c855_sitemap_2025-08-18.xml"),
    # 2025-09-25 capture MISSING (859) — no file
    ("2025-10-22", "c855_sitemap_2025-10-22.xml"),
    ("2025-12-06", "c841_sitemap_2025-12-06.xml"),
    ("2026-01-23", "c841_sitemap_2026-01-23.xml"),
    ("2026-03-02", "c841_sitemap_2026-03-02.xml"),
]

def handles_with_lastmod(path):
    txt = open(path, encoding="utf-8", errors="replace").read()
    out = {}
    for m in re.finditer(r"<loc>([^<]+)</loc>\s*<lastmod>([^<]+)</lastmod>", txt):
        h = urlparse(m.group(1)).path.rsplit("/products/", 1)[-1]
        out[h] = m.group(2)[:10]
    for m in re.finditer(r"<loc>([^<]+)</loc>(?!\s*<lastmod>)", txt):
        h = urlparse(m.group(1)).path.rsplit("/products/", 1)[-1]
        out.setdefault(h, "")
    return out

print("\n== (865) D-503 handle presence per capture ==")
d503 = {}
for date, fn in CAPS:
    p = os.path.join(W, fn)
    if not os.path.exists(p):
        print(f"  {date}: MISSING FILE {fn}")
        continue
    hs = handles_with_lastmod(p)
    for h, lm in hs.items():
        if h.startswith("d-503") or h.startswith("d503"):
            d503.setdefault(h, {})[date] = lm
for h in sorted(d503):
    pres = [d for d, _ in CAPS if d in d503[h]]
    print(f"  {h}: first {pres[0] if pres else '-'} last {pres[-1] if pres else '-'} "
          f"n={len(pres)} lastmod@first={d503[h].get(pres[0],'') if pres else ''} "
          f"lastmod@last={d503[h].get(pres[-1],'') if pres else ''}")
    print(f"     present: {','.join(pres)}")

# ---------- 4. (863) WEAK-pair lastmod support ----------
print("\n== (863) WEAK bare-handle first-appearance lastmod ==")
weak_bare = [
    "arance-mandarini-aftershave-splash", "banana-taffy-bath-soap",
    "ben-franklin-witch-hazel-aloe-1oz", "coconut-lime-aftershave-splash",
    "dunshire-aftershave-splash", "glacial-wintergreen-aftershave-splash",
    "hipster-aftershave-splash", "island-man-aftershave-splash",
    "lime-aftershave-splash", "outdoor-man-aftershave-splash",
    "outdoor-man-shave-soap", "saguaro-blossom-aftershave-splash",
    "sb-129-aftershave-splash", "scarn-aftershave-splash",
]
cap_handles = {}
for date, fn in CAPS:
    p = os.path.join(W, fn)
    if os.path.exists(p):
        cap_handles[date] = handles_with_lastmod(p)
for h in weak_bare:
    first = None
    for date, _ in CAPS:
        if date in cap_handles and h in cap_handles[date]:
            first = (date, cap_handles[date][h])
            break
    print(f"  {h}: first seen {first}")
