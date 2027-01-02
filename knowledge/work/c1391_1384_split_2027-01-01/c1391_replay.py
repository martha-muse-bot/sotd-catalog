#!/usr/bin/env python3
"""Fetch Wayback replay of the 2025-05-18 titanium collection capture (id_ = raw)."""
import subprocess, time, os
UA = "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0 Safari/537.36"
URL = "https://web.archive.org/web/20250518094053id_/https://arnoshavingbrush.com/collections/titanium-shaving-brush"
OUT = "coll_ti_20250518.html"
for attempt in range(4):
    r = subprocess.run(["curl", "-s", "-m", "60", "-A", UA, "-o", OUT, "-w", "%{http_code} %{size_download}", URL],
                       capture_output=True, text=True)
    print(f"attempt {attempt+1}: {r.stdout.strip()} file={os.path.getsize(OUT) if os.path.exists(OUT) else 'MISSING'}", flush=True)
    if os.path.exists(OUT) and os.path.getsize(OUT) > 50000:
        print("OK", flush=True)
        break
    time.sleep(10)
else:
    print("ALL ATTEMPTS FAILED", flush=True)
