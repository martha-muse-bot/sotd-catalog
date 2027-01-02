#!/usr/bin/env python3
"""(1375)+(1370) Wayback replay reads via curl, 10s spacing."""
import subprocess, os, time, re
UA = "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0 Safari/537.36"
JOBS = [
    ("coll_ti_20241013.html", "20241013125547", "https://arnoshavingbrush.com/collections/titanium-shaving-brush"),
    ("coll_ti_20250118.html", "20250118130850", "https://arnoshavingbrush.com/collections/titanium-shaving-brush"),
    ("bonfire_20250118.html", "20250118124907", "https://arnoshavingbrush.com/products/smoking-monster-tallow-base-shaving-soap-bonfire-leather"),
    ("bonfire_20250419.html", "20250419170128", "https://arnoshavingbrush.com/products/smoking-monster-tallow-base-shaving-soap-bonfire-leather"),
    ("bonfire_20250718.html", "20250718160641", "https://arnoshavingbrush.com/products/smoking-monster-tallow-base-shaving-soap-bonfire-leather"),
    ("bonfire_20251008.html", "20251008092025", "https://arnoshavingbrush.com/products/smoking-monster-tallow-base-shaving-soap-bonfire-leather"),
    ("bonfire_20260607.html", "20260607102046", "https://arnoshavingbrush.com/products/smoking-monster-tallow-base-shaving-soap-bonfire-leather"),
]
for fn, ts, url in JOBS:
    wurl = f"https://web.archive.org/web/{ts}id_/{url}"
    for attempt in range(3):
        r = subprocess.run(["curl", "-s", "-m", "60", "-A", UA, "-o", fn, "-w", "%{http_code} %{size_download}", wurl],
                           capture_output=True, text=True)
        try:
            sz = os.path.getsize(fn)
        except OSError:
            sz = 0
        print(f"{fn}: HTTP {r.stdout.strip()} size={sz}", flush=True)
        if sz > 5000:
            break
        print(f"  retry in 10s (attempt {attempt+1})", flush=True)
        time.sleep(10)
    time.sleep(10)
