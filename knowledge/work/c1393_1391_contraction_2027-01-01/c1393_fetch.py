#!/usr/bin/env python3
"""Run 2027-01-01 ~23:06 — fetch live feeds via curl, 8s spacing."""
import subprocess, os, json, time
W = "/home/hatch/workspace/sotd/knowledge/work/c1393_1391_contraction_2027-01-01/watches"
os.makedirs(W, exist_ok=True)
UA = "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0 Safari/537.36"
TARGETS = {
    "bm_products.json": "https://barristerandmann.com/products.json?limit=250",
    "cl_products.json": "https://chatillonlux.com/products.json?limit=250",
    "wwbw_products.json": "https://wildwestbrushworks.com/products.json?limit=250",
    "urkunet_products.json": "https://urkunetrazor.com/products.json?limit=250",
    "arno_products.json": "https://arnoshavingbrush.com/products.json?limit=250",
    "trc_twoface.json": "https://www.therazorcompany.com/collections/twoface-brothers/products.json?limit=250",
    "trc_sm.json": "https://www.therazorcompany.com/collections/smoking-monster/products.json?limit=250",
}
for i in (1, 2, 3, 4):
    TARGETS[f"st_p{i}.json"] = f"https://stirlingsoap.com/products.json?limit=250&page={i}"
for i in (1, 2, 3):
    TARGETS[f"oumo_alt_p{i}.json"] = f"https://oumoshavingbrush.com/products.json?limit=250&page={i}"
for fn, url in TARGETS.items():
    out = os.path.join(W, fn)
    tmp = out + ".tmp"
    for attempt in range(3):
        r = subprocess.run(["curl", "-s", "-m", "40", "-A", UA, "-o", tmp, "-w", "%{http_code} %{size_download}", url],
                           capture_output=True, text=True)
        code_size = r.stdout.strip()
        try:
            d = json.load(open(tmp))
            prods = d.get("products", [])
            os.replace(tmp, out)
            print(f"{fn}: HTTP {code_size} products={len(prods)}", flush=True)
            break
        except Exception as e:
            print(f"{fn}: attempt {attempt+1} HTTP {code_size} NOT-JSON ({e}) head={open(tmp,'rb').read(80)!r}", flush=True)
            time.sleep(8)
    else:
        print(f"{fn}: ALL ATTEMPTS FAILED — baseline file left untouched", flush=True)
    time.sleep(8)
