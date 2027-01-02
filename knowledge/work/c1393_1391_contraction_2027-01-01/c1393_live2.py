#!/usr/bin/env python3
"""Live ARNO products.json via curl with retries (429-tolerant)."""
import subprocess, time, os, json
UA = "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0 Safari/537.36"
URL = "https://arnoshavingbrush.com/products.json?limit=250"
OUT = "arno_products_live.json"
for attempt in range(5):
    r = subprocess.run(["curl", "-s", "-m", "60", "-A", UA, "-o", OUT, "-w", "%{http_code} %{size_download}", URL],
                       capture_output=True, text=True)
    print(f"attempt {attempt+1}: {r.stdout.strip()}", flush=True)
    if os.path.exists(OUT) and os.path.getsize(OUT) > 50000:
        break
    time.sleep(15)
data = json.load(open(OUT))
ps = data["products"]
print("live products total:", len(ps))
for p in ps:
    if "titanium" in p["handle"] or "Titan" in p.get("vendor", ""):
        vs = p.get("variants", [])
        print(f"  {p['handle']} || {p['title']} || vendor={p['vendor']} variants={len(vs)} avail={sum(1 for v in vs if v.get('available'))} prices={sorted({v.get('price') for v in vs})} created={p.get('created_at')}")
