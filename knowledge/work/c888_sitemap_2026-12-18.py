#!/usr/bin/env python3
"""(888) old/new handle sitemap timelines for the 9 flagged scents' pairs."""
import json, os, re, glob
from urllib.parse import urlparse
W = os.path.dirname(os.path.abspath(__file__))
CAPS = []
for f in sorted(glob.glob(os.path.join(W, "c841_sitemap_*.xml")) + glob.glob(os.path.join(W, "c855_sitemap_*.xml"))):
    m = re.search(r"sitemap_(\d{4}-\d{2}-\d{2})\.xml$", f)
    if m: CAPS.append((m.group(1), f))
CAPS.sort()
def handles(path):
    txt = open(path, encoding="utf-8", errors="replace").read()
    return set(urlparse(m.group(1)).path.rsplit("/products/",1)[-1]
               for m in re.finditer(r"<loc>([^<]+)</loc>", txt))
cap = {d: handles(fn) for d, fn in CAPS}
print("captures:", [d for d,_ in CAPS])
mig = json.load(open(os.path.join(W, "c860_migrations_2026-12-17.json")))
nine = ('campania','candy-cane','christmas-eve','deep-blue-sea','evergreen-forest',
        'margaritas-in-the-arctic','oro-valley','sandalwood','sandpiper')
flag_dates = {'2020-09-04','2021-04-27','2021-04-28','2021-10-31','2021-12-08','2023-11-01','2023-11-08'}
for x in mig['candidates']:
    if x['core'] not in nine: continue
    nc = (x.get('new_created') or '')[:10]
    if nc not in flag_dates: continue
    old, new = x['old'], x['new']
    o_seen = [d for d in cap if old in cap[d]]
    n_seen = [d for d in cap if new in cap[d]]
    print(f"{x['core']} {x['format']}: new_created={nc}")
    print(f"   OLD {old}: first={o_seen[0] if o_seen else None} last={o_seen[-1] if o_seen else None} n={len(o_seen)}")
    print(f"   NEW {new}: first={n_seen[0] if n_seen else None} last={n_seen[-1] if n_seen else None} n={len(n_seen)}")
