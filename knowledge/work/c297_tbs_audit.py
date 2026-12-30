#!/usr/bin/env python3
"""(c4-narrow-297) The Black Stuff audit: full line map vs catalog + dataset census.
Run 2026-11-21 ~15:06 CST."""
import json, glob, re, collections

D = "/home/hatch/workspace/sotd/"
tbs = json.load(open("/tmp/tbs_products.json"))["products"]
print("== TBS store: %d products ==" % len(tbs))

def avail(p):
    return any(v.get("available") for v in p.get("variants", []))

cats = collections.Counter()
for p in tbs:
    cats[p.get("product_type") or "(none)"] += 1
print("product_type counts:", dict(cats))

# Classify by title/handle keywords
def classify(p):
    t = (p["title"] + " " + p["handle"]).lower()
    if "franken" in t: return "FrankenSoap"
    if "shaving soap" in t or "shave soap" in t: return "shaving soap"
    if "aftershave" in t or "recovery splash" in t: return "aftershave splash"
    if "shaving cream" in t: return "shaving cream"
    if "cologne" in t or "eau de" in t or "edp" in t or "parfum" in t: return "cologne/EdP"
    if "deodorant" in t: return "deodorant"
    if "beard oil" in t or "beard balm" in t: return "beard care"
    if "shaving brush" in t or "shaving bowl" in t or "razor" in t: return "hardware"
    if "soap" in t or "bar" in t: return "bar soap / body"
    if "shampoo" in t or "conditioner" in t: return "hair care"
    if "reed diffuser" in t or "candle" in t: return "home fragrance"
    return "other"

by = collections.defaultdict(list)
for p in tbs:
    by[classify(p)].append(p)
for k in sorted(by):
    ps = by[k]
    print("\n== %s: %d (avail %d) ==" % (k, len(ps), sum(avail(p) for p in ps)))
    for p in sorted(ps, key=lambda x: x["title"]):
        print("  %-70s %-45s avail=%s created=%s $%s" % (
            p["title"][:70], p["handle"][:45], avail(p),
            p["created_at"][:10], sorted({str(v.get("price")) for v in p["variants"]})))

# Scent inventory: shaving-relevant titles
print("\n== shaving-format scent set ==")
scents = collections.Counter()
for k in ("shaving soap", "aftershave splash", "shaving cream", "cologne/EdP"):
    for p in by[k]:
        scents[p["title"]] += 1
for t, c in sorted(scents.items()):
    print("  %s (x%d)" % (t, c))

# Dataset census: any field containing 'black stuff'
print("\n== dataset census: 'black stuff' field strings ==")
rows = 0
hits = collections.Counter()
authors = collections.defaultdict(set)
years = collections.Counter()
examples = []
for fn in sorted(glob.glob(D + "sotd_20*_full.json")):
    data = json.load(open(fn))
    for r in data:
        for f in ("soap", "aftershave", "razor", "blade", "brush", "fragrance", "other"):
            v = r.get(f)
            if v and "black stuff" in str(v).lower():
                rows += 1
                hits[(f, str(v))] += 1
                authors[str(v)].add(r.get("author", "?"))
                years[r.get("thread_date", "")[:4]] += 1
                if len(examples) < 40:
                    examples.append((r.get("thread_date"), r.get("author"), f, str(v)))
print("total field hits:", rows, "| by year:", dict(sorted(years.items())))
for (f, v), c in hits.most_common():
    print("  [%s] %r x%d authors=%d" % (f, v, c, len(authors[v])))
print("\nexamples:")
for e in examples:
    print(" ", e)

# Catalog check
print("\n== catalog shards: TBS entries ==")
for fn in sorted(glob.glob(D + "catalog/catalog_merged/*.json")):
    data = json.load(open(fn))
    entries = data.get("entries", data) if isinstance(data, dict) else data
    if isinstance(entries, dict):
        entries = entries.values()
    for e in entries:
        if not isinstance(e, dict):
            continue
        if "the-black-stuff" in e.get("id", ""):
            print("  %s | %s | %s" % (e["id"], e.get("status"), e.get("brand")))
