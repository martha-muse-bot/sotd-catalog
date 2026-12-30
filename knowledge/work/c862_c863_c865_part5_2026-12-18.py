#!/usr/bin/env python3
"""Part 5: refined batch guard (min-created test); deton8 live check;
other watches (840/844/849/858); dataset census bonafide/oud-sigma/carmichael."""
import json, re, os, glob
from collections import defaultdict, Counter

W = os.path.dirname(os.path.abspath(__file__))
mig = json.load(open(os.path.join(W, "c860_migrations_2026-12-17.json")))
st = {}
for f in sorted(glob.glob(os.path.join(W, "st?_products_2026-12-18_03.json"))):
    for p in json.load(open(f)).get("products", []):
        st[p["handle"]] = p

def core_of(h):
    for f in ["-eau-de-toilette","-aftershave-splash","-aftershave-balm","-post-shave-balm",
              "-beard-pre-shave-oil","-beard-balm","-beard-oil","-bath-soap","-shampoo-bar",
              "-conditioner-bar","-witch-hazel-aloe","-shave-soap","-solid-cologne-jar",
              "-solid-cologne","-body-butter","-body-lotion","-hand-body-soap","-candle",
              "-wax-melt","-lip-balm","-deodorant"]:
        if f in h: return h.split(f)[0]
    return h
by_core_date = defaultdict(set)
min_created = {}
for h, p in st.items():
    c = core_of(h)
    by_core_date[(c, (p.get("created_at") or "")[:10])].add(h)
    cd = (p.get("created_at") or "")[:10]
    if cd:
        min_created[c] = min(min_created.get(c, "9999"), cd)
print("== refined guard: CONFIRMED pair, new_created >=18mo after scent min-created, cluster>=2 ==")
flagged = set()
for x in mig["candidates"]:
    if "CONFIRMED" not in x["verdict"]: continue
    nc = x.get("new_created", "")[:10]
    if not nc: continue
    mc = min_created.get(x["core"], "")
    if not mc: continue
    from datetime import date
    def d(s): y, m, dd = map(int, s.split("-")); return date(y, m, dd)
    if (d(nc) - d(mc)).days < 540: continue
    sibs = by_core_date.get((x["core"], nc), set())
    if len(sibs) >= 2:
        flagged.add((x["core"], x["format"], x["new"], nc, mc, len(sibs)))
for f in sorted(flagged): print("  ", f)
print("  total flagged (distinct):", len(flagged))

print("\n== deton8 live handles ==", sorted(h for h in st if h.startswith("deton8")))
d8 = [p for h, p in st.items() if h.startswith("deton8")]
for p in sorted(d8, key=lambda x: x["handle"])[:6]:
    print(f"  {p['handle']}: created {(p.get('created_at') or '')[:10]} published {(p.get('published_at') or '')[:10]}")

print("\n== other watches ==")
print("  (840) northumbria/lampasas live:", [h for h in st if h.startswith("northumbria") or h.startswith("lampasas")])
eg = [(h, any(v.get("available") for v in p.get("variants", []))) for h, p in st.items() if h.startswith("eggnog")]
print("  (844) eggnog live:", eg)
tags = Counter()
for p in st.values():
    for t in p.get("tags", []):
        if "Discontinued" in t: tags[t] += 1
print("  (844) '2026 Discontinued Products' tag count:", dict(tags))
print("  (858) fresher solid cologne:", [(h, (p.get("created_at") or "")[:10], (p.get("published_at") or "")[:10], any(v.get("available") for v in p.get("variants", []))) for h, p in st.items() if "fresher" in h])
print("  (849) sb-129 live:", [(h, (p.get("created_at") or "")[:10], (p.get("published_at") or "")[:10]) for h, p in st.items() if h.startswith("sb-129")])
print("  carmichael copy:", re.sub(r"<[^>]+>", " ", (st.get("carmichael-aftershave-splash", {}).get("body_html") or "")).strip()[:300])
