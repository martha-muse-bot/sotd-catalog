#!/usr/bin/env python3
"""Part 2: Bonafide/Oud Sigma full sitemap presence; WEAK-scent sibling
live records; D-503 live-feed absence check; Scent Descriptions diff."""
import json, re, os, glob
from urllib.parse import urlparse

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

print("== Bonafide / Oud Sigma handle presence ==")
for core in ("bonafide", "oud-sigma"):
    hs = set()
    for d in cap:
        hs |= {h for h in cap[d] if h.startswith(core)}
    for h in sorted(hs):
        pres = [d for d, _ in CAPS if d in cap and h in cap[d]]
        print(f"  {h}: {pres[0] if pres else '-'} -> {pres[-1] if pres else '-'} n={len(pres)}")
        print(f"     {','.join(pres)}")

# live feed
st = {}
for f in sorted(glob.glob(os.path.join(W, "st?_products_2026-12-18_03.json"))):
    for p in json.load(open(f)).get("products", []):
        st[p["handle"]] = p
print("\n== D-503 in live feed? ==", [h for h in st if h.startswith("d-503") or h.startswith("d503")])
print("== SB-129 in live feed? ==", [(h, p.get("created_at","")[:10], p.get("published_at","")[:10]) for h,p in st.items() if h.startswith("sb-129")])

print("\n== WEAK-scent sibling live records (created/published) ==")
weak_cores = ["arance-mandarini","banana-taffy","ben-franklin","coconut-lime","dunshire",
              "glacial-wintergreen","hipster","island-man","lime","outdoor-man",
              "saguaro-blossom","scarn"]
for core in weak_cores:
    rows = [(h, p.get("created_at","")[:10], p.get("published_at","")[:10],
             any(v.get("available") for v in p.get("variants",[])))
            for h, p in sorted(st.items()) if h.startswith(core)]
    print(f"  {core}: {len(rows)} live")
    for r in rows: print(f"     {r}")

# Scent Descriptions: Bonafide / Oud Sigma placement + copy; normalized diff vs c861 text
def norm_text(html):
    txt = re.sub(r"<script.*?</script>", " ", html, flags=re.S|re.I)
    txt = re.sub(r"<style.*?</style>", " ", txt, flags=re.S|re.I)
    txt = re.sub(r"<[^>]+>", " ", txt)
    txt = re.sub(r"\s+", " ", txt).strip()
    return txt
new = norm_text(open(os.path.join(W,"c862_scent_descriptions_2026-12-18.html"), encoding="utf-8", errors="replace").read())
old = open(os.path.join(W,"c861_scent_desc_text.txt"), encoding="utf-8", errors="replace").read()
oldn = re.sub(r"\s+"," ",old).strip()
print(f"\n== Scent Descriptions: new norm {len(new)} chars, old norm {len(oldn)} chars, identical={new==oldn}")
for scent in ("Bonafide","Oud Sigma","Cool Blue","D-503","SB-129"):
    i = new.find(scent)
    print(f"  {scent}: {'present at '+str(i) if i>=0 else 'ABSENT'}")
    if i>=0:
        print(f"     ...{new[max(0,i-60):i+300]}...")
open(os.path.join(W,"c862_scent_desc_text.txt"),"w",encoding="utf-8").write(new)
print("saved c862_scent_desc_text.txt")
