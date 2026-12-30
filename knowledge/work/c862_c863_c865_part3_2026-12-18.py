#!/usr/bin/env python3
"""Part 3: capture-completeness test; Scent Descriptions diff; ben-franklin
chain; batch-creation guard over (860) CONFIRMED pairs."""
import json, re, os, glob
from urllib.parse import urlparse
from collections import Counter, defaultdict

W = os.path.dirname(os.path.abspath(__file__))
CAPS = [
    ("2023-02-03","c841_sitemap_2023-02-03.xml"),("2023-03-19","c841_sitemap_2023-03-19.xml"),
    ("2023-06-28","c841_sitemap_2023-06-28.xml"),("2023-08-10","c841_sitemap_2023-08-10.xml"),
    ("2023-10-17","c841_sitemap_2023-10-17.xml"),("2023-11-10","c841_sitemap_2023-11-10.xml"),
    ("2023-12-12","c841_sitemap_2023-12-12.xml"),("2024-01-07","c841_sitemap_2024-01-07.xml"),
    ("2024-02-04","c841_sitemap_2024-02-04.xml"),("2024-03-30","c841_sitemap_2024-03-30.xml"),
    ("2024-04-01","c841_sitemap_2024-04-01.xml"),("2024-07-13","c841_sitemap_2024-07-13.xml"),
    ("2024-11-08","c855_sitemap_2024-11-08.xml"),("2025-03-19","c855_sitemap_2025-03-19.xml"),
    ("2025-04-06","c855_sitemap_2025-04-06.xml"),("2025-07-04","c841_sitemap_2025-07-04.xml"),
    ("2025-08-18","c855_sitemap_2025-08-18.xml"),("2025-10-22","c855_sitemap_2025-10-22.xml"),
    ("2025-12-06","c841_sitemap_2025-12-06.xml"),("2026-01-23","c841_sitemap_2026-01-23.xml"),
    ("2026-03-02","c841_sitemap_2026-03-02.xml"),
]
def handles(path):
    txt = open(path, encoding="utf-8", errors="replace").read()
    return set(urlparse(m.group(1)).path.rsplit("/products/",1)[-1]
               for m in re.finditer(r"<loc>([^<]+)</loc>", txt))
cap = {}
for d, fn in CAPS:
    p = os.path.join(W, fn)
    if os.path.exists(p): cap[d] = handles(p)
print("== capture handle counts (completeness test) ==")
for d, _ in CAPS:
    print(f"  {d}: {len(cap[d]) if d in cap else 'MISSING'} handles")

print("\n== ben-franklin handle presence ==")
for h in sorted({h for d in cap for h in cap[d] if h.startswith("ben-franklin")}):
    pres = [d for d, _ in CAPS if d in cap and h in cap[d]]
    print(f"  {h}: {pres[0] if pres else '-'} -> {pres[-1] if pres else '-'} n={len(pres)} {','.join(pres)}")

print("\n== Scent Descriptions normalized diff (old c861 vs new c862) ==")
old = open(os.path.join(W,"c861_scent_desc_text.txt"), encoding="utf-8", errors="replace").read()
new = open(os.path.join(W,"c862_scent_desc_text.txt"), encoding="utf-8", errors="replace").read()
import difflib
sm = difflib.SequenceMatcher(None, old, new, autojunk=False)
for tag, i1, i2, j1, j2 in sm.get_opcodes():
    if tag != "equal":
        print(f"  {tag}: old[{i1}:{i2}]={old[max(0,i1-80):i2+80]!r}")
        print(f"         new[{j1}:{j2}]={new[max(0,j1-80):j2+80]!r}")

print("\n== batch-creation guard over (860) CONFIRMED pairs ==")
mig = json.load(open(os.path.join(W,"c860_migrations_2026-12-17.json")))
cands = mig["candidates"]
st = {}
for f in sorted(glob.glob(os.path.join(W, "st?_products_2026-12-18_03.json"))):
    for p in json.load(open(f)).get("products", []):
        st[p["handle"]] = p
# group live products by (core stem, created_at date)
def core_of(h):
    # strip known format + size suffixes crudely: take text before first format token
    for f in ["-eau-de-toilette","-aftershave-splash","-aftershave-balm","-post-shave-balm",
              "-beard-pre-shave-oil","-beard-balm","-beard-oil","-bath-soap","-shampoo-bar",
              "-conditioner-bar","-witch-hazel-aloe","-shave-soap","-solid-cologne-jar",
              "-solid-cologne","-body-butter","-body-lotion","-hand-body-soap","-candle",
              "-wax-melt","-lip-balm","-deodorant"]:
        if f in h:
            return h.split(f)[0]
    return h
by_core_date = defaultdict(set)
for h, p in st.items():
    c = core_of(h)
    by_core_date[(c, (p.get("created_at") or "")[:10])].add(h)
suspect = []
for x in cands:
    if "CONFIRMED" not in x["verdict"]: continue
    nc = x.get("new_created","")[:10]
    if not nc: continue
    core = x["core"]
    sibs = by_core_date.get((core, nc), set())
    if len(sibs) >= 3:
        suspect.append((x["core"], x["format"], x["new"], nc, len(sibs), sorted(sibs)))
print(f"  CONFIRMED pairs whose new_created clusters with >=3 same-core live handles: {len(suspect)}")
for s in suspect: print("   ", s)
