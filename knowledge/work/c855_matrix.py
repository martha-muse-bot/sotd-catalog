#!/usr/bin/env python3
"""(855) Grid-fill matrix: 16 saved captures + 6 new grid-fill captures
(2024-11-08, 2025-03-19, 2025-04-06, 2025-08-18, 2025-09-25, 2025-10-22)
+ live Dec 17 2026 07:06 feed. Same target set as (854): the 12 Mar-2024
'added' lines + Stirling Black handles. Goal: tighten the Jul 2024 -> Jul
2025 gap brackets from (854). Method rules (852 correction): sitemap
PRESENCE is strong; ABSENCE is weak - brackets are FIRST-OBSERVED-ABSENCE.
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
    ("2024-11-08", "c855_sitemap_2024-11-08.xml"),
    ("2025-03-19", "c855_sitemap_2025-03-19.xml"),
    ("2025-04-06", "c855_sitemap_2025-04-06.xml"),
    ("2025-07-04", "c841_sitemap_2025-07-04.xml"),
    ("2025-08-18", "c855_sitemap_2025-08-18.xml"),
    ("2025-09-25", "c855_sitemap_2025-09-25.xml"),
    ("2025-10-22", "c855_sitemap_2025-10-22.xml"),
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

live = {}
for i in (1, 2, 3, 4):
    d = json.load(open(os.path.join(W, f"st{i}_products_2026-12-17_07.json")))
    for pr in d["products"]:
        live[pr["handle"]] = pr
print("live products:", len(live))

LINES = ["coconut-lime", "iced-pineapple", "glastonbury", "island-man",
         "satsuma", "scarn", "stirling-green", "the-fresher", "varen",
         "port-au-prince", "lime", "gin-tonic-on-the-rocks"]

d852 = json.load(open(os.path.join(W, "c852_q1_cull_diff_2026-12-17.json")))
added = d852["added"]

sb = sorted(h for h in handles(os.path.join(W, "c841_sitemap_2026-03-02.xml"))
            if h.startswith("stirling-black"))

targets = []
for a in added:
    for l in LINES:
        if a.startswith(l):
            targets.append(a)
for h in sb:
    if h not in targets:
        targets.append(h)
targets = sorted(set(targets))
print("targets:", len(targets))

dates = [d for d, _ in caps] + ["LIVE"]
matrix = {}
for h in targets:
    row = []
    for date, hs in caps:
        row.append("Y" if h in hs else ".")
    row.append("L" if h in live else ".")
    matrix[h] = row

print("\n" + " ".join(f"{d:>10}" for d in dates))
for h in targets:
    print(f"{h:45}" + " ".join(f"{c:>10}" for c in matrix[h]))

# bracket summary: last presence / first observed absence, from Mar 30 2024
print("\n--- brackets (first-observed-absence) ---")
out = {}
for h in targets:
    row = matrix[h]
    idx_mar30 = dates.index("2024-03-30")
    last_pres = None; first_abs = None
    for i in range(idx_mar30, len(dates)):
        if row[i] in ("Y", "L"):
            last_pres = dates[i]; first_abs = None
        else:
            if first_abs is None:
                first_abs = dates[i]
    status = "LIVE" if h in live else "DEAD"
    out[h] = {"status": status, "last_present": last_pres, "first_absent": first_abs}
    print(f"{h:45} {status:4} last-present {last_pres} first-absent {first_abs}")

json.dump({"dates": dates, "matrix": matrix, "brackets": out},
          open(os.path.join(W, "c855_matrix_2026-12-17.json"), "w"), indent=1)
print("\nsaved c855_matrix_2026-12-17.json")
