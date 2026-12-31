#!/usr/bin/env python3
"""Run 2026-12-31 ~07:06 — fetch standing-watch Shopify feeds via curl + live alt-domain Oumo feed."""
import subprocess, os, json

W = "/home/hatch/workspace/sotd/knowledge/work/c1322_ming_exceed_2026-12-31/watches"
os.makedirs(W, exist_ok=True)
UA = "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0 Safari/537.36"

TARGETS = {
    "bm_products.json": "https://barristerandmann.com/products.json?limit=250",
    "cl_products.json": "https://chatillonlux.com/products.json?limit=250",
    "wwbw_products.json": "https://wildwestbrushworks.com/products.json?limit=250",
    "urkunet_products.json": "https://urkunetrazor.com/products.json?limit=250",
    "arno_products.json": "https://arnoshavingbrush.com/products.json?limit=250",
}
for i in (1, 2, 3, 4):
    TARGETS[f"st_p{i}.json"] = f"https://stirlingsoap.com/products.json?limit=250&page={i}"
for i in (1, 2, 3):
    TARGETS[f"oumo_alt_p{i}.json"] = f"https://oumoshavingbrush.com/products.json?limit=250&page={i}"

for fn, url in TARGETS.items():
    out = os.path.join(W, fn)
    r = subprocess.run(["curl", "-s", "-m", "40", "-A", UA, "-o", out, "-w", "%{http_code} %{size_download}", url],
                       capture_output=True, text=True)
    code_size = r.stdout.strip()
    try:
        d = json.load(open(out))
        prods = d.get("products", [])
        print(f"{fn}: HTTP {code_size} products={len(prods)}")
    except Exception as e:
        print(f"{fn}: HTTP {code_size} NOT-JSON ({e}) head={open(out, 'rb').read(120)!r}")
