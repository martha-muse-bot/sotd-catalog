#!/usr/bin/env python3
"""(854) Death brackets for the 12 Mar-2024 'added' lines that died later,
plus (853) Stirling Black EdT + solid cologne.
Presence matrix over the 16 saved Wayback sitemap captures (Feb 2023-Mar 2026)
+ the live Dec 2026 feed. Method rules (852 correction): sitemap PRESENCE is
strong; sitemap ABSENCE is weak - brackets are FIRST-OBSERVED-ABSENCE brackets.
Per-product, never per-scent; exact product-URL handles.
"""
import re, json, os
from urllib.parse import urlparse

W = os.path.dirname(os.path.abspath(__file__))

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
    ("2025-07-04", "c841_sitemap_2025-07-04.xml"),
    ("2025-12-06", "c841_sitemap_2025-12-06.xml"),
    ("2026-01-23", "c841_sitemap_2026-01-23.xml"),
    ("2026-03-02", "c841_sitemap_2026-03-02.xml"),
]

def handles(path):
    with open(path, encoding="utf-8", errors="replace") as f:
        txt = f.read()
    urls = re.findall(r"<loc>(.*?)</loc>", txt)
    hs = set()
    for u in urls:
        if "/products/" in u:
            hs.add(urlparse(u).path.split("/products/")[-1].rstrip("/"))
    return hs

caps = []
for date, fname in CAPS:
    p = os.path.join(W, fname)
    if not os.path.exists(p):
        print("MISSING", fname); continue
    hs = handles(p)
    caps.append((date, hs))
    print(date, len(hs), "product URLs", flush=True)

# live feed Dec 17 2026 05:06
live = {}
for i in (1, 2, 3, 4):
    d = json.load(open(os.path.join(W, f"st{i}_products_2026-12-17_05.json")))
    for pr in d["products"]:
        live[pr["handle"]] = pr
print("live products:", len(live))

LINES = ["coconut-lime", "iced-pineapple", "glastonbury", "island-man",
         "satsuma", "scarn", "stirling-green", "the-fresher", "varen",
         "port-au-prince", "lime", "gin-tonic-on-the-rocks"]

d852 = json.load(open(os.path.join(W, "c852_q1_cull_diff_2026-12-17.json")))
added = d852["added"]

# (853) Stirling Black EdT + solid cologne: handles from the Mar 2026 sitemap
sb = sorted(h for h in handles(os.path.join(W, "c841_sitemap_2026-03-02.xml"))
            if h.startswith("stirling-black"))
print("stirling-black handles in Mar 2026 sitemap:", sb)

targets = []
for a in added:
    for l in LINES:
        if a.startswith(l):
            targets.append(a)
# (853) handles
for h in sb:
    if h not in targets:
        targets.append(h)
targets = sorted(set(targets))
print("targets:", len(targets))

# live scent+format check: which target SCENTS still have ANY live product
def live_scent_handles(prefix):
    return sorted(h for h in live if h.startswith(prefix))

matrix = {}
for h in targets:
    row = []
    for date, hs in caps:
        row.append("Y" if h in hs else ".")
    live_p = live.get(h)
    row.append("L" if live_p else ".")
    matrix[h] = row

dates = [d for d, _ in caps] + ["LIVE"]
print("\n" + " ".join(f"{d:>10}" for d in dates))
for h in targets:
    print(f"{h:45}" + " ".join(f"{c:>10}" for c in matrix[h]))

# bracket summary: last presence / first observed absence after Mar 30 2024
print("\n--- brackets (first-observed-absence; presence is strong, absence weak) ---")
for h in targets:
    row = matrix[h]
    # presence in the Mar 30 2024 capture?
    idx_mar30 = dates.index("2024-03-30")
    present_mar30 = row[idx_mar30] == "Y"
    last_pres = None; first_abs = None
    for i in range(idx_mar30, len(dates)):
        if row[i] == "Y" or row[i] == "L":
            last_pres = dates[i]
            first_abs = None
        else:
            if first_abs is None:
                first_abs = dates[i]
    lp = live.get(h)
    status = "LIVE" if lp else "DEAD"
    extra = ""
    if lp:
        extra = f" | published_at={lp.get('published_at')} created_at={lp.get('created_at')} avail={any(v.get('available') for v in lp.get('variants', []))}"
    print(f"{h:45} {status:5} mar30={'Y' if present_mar30 else '.'} last_pres={last_pres} first_abs={first_abs}{extra}")

print("\n--- live handles per (854) line (migration check) ---")
for l in LINES:
    print(f"{l:25} live: {live_scent_handles(l)}")
print(f"{'stirling-black':25} live: {live_scent_handles('stirling-black')}")

json.dump({"dates": dates, "matrix": matrix,
           "live_scent_handles": {l: live_scent_handles(l) for l in LINES + ["stirling-black"]}},
          open(os.path.join(W, "c854_matrix_2026-12-17.json"), "w"), indent=1)
print("\nsaved c854_matrix_2026-12-17.json")
