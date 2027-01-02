#!/usr/bin/env python3
"""Live ARNO products.json: the 6 Titan.VIP handles + any other titanium handles live now."""
import urllib.request, json
UA = {"User-Agent": "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 Chrome/120.0 Safari/537.36"}
url = "https://arnoshavingbrush.com/products.json?limit=250"
req = urllib.request.Request(url, headers=UA)
with urllib.request.urlopen(req, timeout=60) as r:
    data = json.loads(r.read())
ps = data["products"]
print("live products total:", len(ps))
ti = [p for p in ps if "titanium" in p["handle"] or "Titan" in p.get("vendor","")]
for p in ti:
    vs = p.get("variants", [])
    print(f"  {p['handle']} || {p['title']} || vendor={p['vendor']} variants={len(vs)} avail={sum(1 for v in vs if v.get('available'))} prices={sorted({v.get('price') for v in vs})} created={p.get('created_at')}")
json.dump(ps, open("arno_products_live.json","w"), indent=1, ensure_ascii=False)
