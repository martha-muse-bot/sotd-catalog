#!/usr/bin/env python3
"""Part 4: same-normalizer Scent Descriptions diff; carmichael; refined batch
guard; gap-core live status; dataset census bonafide/oud-sigma/carmichael."""
import json, re, os, glob, html
from urllib.parse import urlparse
from collections import defaultdict, Counter

W = os.path.dirname(os.path.abspath(__file__))

def norm(html_text):
    t = re.sub(r"<script.*?</script>", " ", html_text, flags=re.S | re.I)
    t = re.sub(r"<style.*?</style>", " ", t, flags=re.S | re.I)
    t = re.sub(r"<[^>]+>", " ", t)
    t = html.unescape(t)
    return re.sub(r"\s+", " ", t).strip()

old_html = open(os.path.join(W, "c861_scent_descriptions_2026-12-17.html"), encoding="utf-8", errors="replace").read()
new_html = open(os.path.join(W, "c862_scent_descriptions_2026-12-18.html"), encoding="utf-8", errors="replace").read()
o, n = norm(old_html), norm(new_html)
print(f"== Scent Descriptions same-normalizer: old {len(o)} new {len(n)} identical={o==n}")
if o != n:
    import difflib
    sm = difflib.SequenceMatcher(None, o, n, autojunk=False)
    for tag, i1, i2, j1, j2 in sm.get_opcodes():
        if tag != "equal":
            print(f"  {tag}: ...{o[max(0,i1-100):i2+100]!r}")
            print(f"         ...{n[max(0,j1-100):j2+100]!r}")

st = {}
for f in sorted(glob.glob(os.path.join(W, "st?_products_2026-12-18_03.json"))):
    for p in json.load(open(f)).get("products", []):
        st[p["handle"]] = p

print("\n== Carmichael live records ==")
for h, p in sorted(st.items()):
    if h.startswith("carmichael"):
        print(f"  {h}: created {(p.get('created_at') or '')[:10]} published {(p.get('published_at') or '')[:10]} avail {any(v.get('available') for v in p.get('variants', []))} tags {[t for t in p.get('tags', []) if 'Release' in t or 'Fall' in t]}")
mig = json.load(open(os.path.join(W, "c860_migrations_2026-12-17.json")))
print("== Carmichael pairs in (860) ==")
for x in mig["candidates"]:
    if x["core"] == "carmichael":
        print("  ", x["format"], x["old"], "->", x["new"], "| last", x["old_last_seen"], "first", x["new_first_seen"], "| live", x["new_live"], "created", x["new_created"], "pub", x["new_published"], "|", x["verdict"])

print("\n== gap-core live status now (Dec 2026, in-season) ==")
gap_cores = ["autumn-glory","hot-apple-cider","deton-8","pumpkin-spice","evergreen-forest",
             "british-leather","carmichael","sweet-pecan","burgundy","agar","apple-waffle",
             "bourbon-pumpkin","bonafide","oud-sigma","d-503"]
for core in gap_cores:
    live = [h for h in st if h.startswith(core)]
    print(f"  {core}: {len(live)} live handles")

# refined batch guard
CAPS = [("2023-02-03","c841_sitemap_2023-02-03.xml"),("2023-03-19","c841_sitemap_2023-03-19.xml"),
        ("2023-06-28","c841_sitemap_2023-06-28.xml"),("2023-08-10","c841_sitemap_2023-08-10.xml"),
        ("2023-10-17","c841_sitemap_2023-10-17.xml"),("2023-11-10","c841_sitemap_2023-11-10.xml"),
        ("2023-12-12","c841_sitemap_2023-12-12.xml"),("2024-01-07","c841_sitemap_2024-01-07.xml"),
        ("2024-02-04","c841_sitemap_2024-02-04.xml"),("2024-03-30","c841_sitemap_2024-03-30.xml"),
        ("2024-04-01","c841_sitemap_2024-04-01.xml"),("2024-07-13","c841_sitemap_2024-07-13.xml"),
        ("2024-11-08","c855_sitemap_2024-11-08.xml"),("2025-03-19","c855_sitemap_2025-03-19.xml"),
        ("2025-04-06","c855_sitemap_2025-04-06.xml"),("2025-07-04","c841_sitemap_2025-07-04.xml"),
        ("2025-08-18","c855_sitemap_2025-08-18.xml"),("2025-10-22","c855_sitemap_2025-10-22.xml"),
        ("2025-12-06","c841_sitemap_2025-12-06.xml"),("2026-01-23","c841_sitemap_2026-01-23.xml"),
        ("2026-03-02","c841_sitemap_2026-03-02.xml")]
def handles(path):
    txt = open(path, encoding="utf-8", errors="replace").read()
    return set(urlparse(m.group(1)).path.rsplit("/products/",1)[-1]
               for m in re.finditer(r"<loc>([^<]+)</loc>", txt))
cap = {}
for d, fn in CAPS:
    p = os.path.join(W, fn)
    if os.path.exists(p): cap[d] = handles(p)
first_seen = {}
for d, _ in CAPS:
    for h in cap.get(d, set()):
        first_seen.setdefault(h, d)

def core_of(h):
    for f in ["-eau-de-toilette","-aftershave-splash","-aftershave-balm","-post-shave-balm",
              "-beard-pre-shave-oil","-beard-balm","-beard-oil","-bath-soap","-shampoo-bar",
              "-conditioner-bar","-witch-hazel-aloe","-shave-soap","-solid-cologne-jar",
              "-solid-cologne","-body-butter","-body-lotion","-hand-body-soap","-candle",
              "-wax-melt","-lip-balm","-deodorant"]:
        if f in h: return h.split(f)[0]
    return h
by_core_date = defaultdict(set)
for h, p in st.items():
    by_core_date[(core_of(h), (p.get("created_at") or "")[:10])].add(h)
print("\n== refined batch guard: CONFIRMED pair, new_created inside window, after old first sighting, cluster>=2 ==")
flagged = []
for x in mig["candidates"]:
    if "CONFIRMED" not in x["verdict"]: continue
    nc = x.get("new_created", "")[:10]
    if not nc or nc < "2023-02-03": continue
    fs = first_seen.get(x["old"], "")
    if not fs or nc <= fs: continue
    sibs = by_core_date.get((x["core"], nc), set())
    if len(sibs) >= 2:
        flagged.append((x["core"], x["format"], x["new"], nc, fs, len(sibs)))
for f in sorted(set(flagged)): print("  ", f)
print("  total flagged (distinct):", len(set(flagged)))
