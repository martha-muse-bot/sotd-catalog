#!/usr/bin/env python3
"""Run 2027-01-01 ~13:06 — (1378) retry the two failed Bonfire Leather Wayback replays (exact timestamps from c1377)."""
import subprocess, os, time
UA = "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0 Safari/537.36"
JOBS = [
    ("bonfire_20250419.html", "20250419170128", "https://arnoshavingbrush.com/products/smoking-monster-tallow-base-shaving-soap-bonfire-leather"),
    ("bonfire_20250718.html", "20250718160641", "https://arnoshavingbrush.com/products/smoking-monster-tallow-base-shaving-soap-bonfire-leather"),
]
for fn, ts, url in JOBS:
    wurl = f"https://web.archive.org/web/{ts}id_/{url}"
    for attempt in range(4):
        r = subprocess.run(["curl","-s","-m","60","-A",UA,"-o",fn,"-w","%{http_code} %{size_download}",wurl], capture_output=True, text=True)
        try: sz = os.path.getsize(fn)
        except OSError: sz = 0
        print(f"{fn}: attempt {attempt+1} HTTP {r.stdout.strip()} size={sz}", flush=True)
        if sz > 5000:
            break
        time.sleep(10)
    time.sleep(10)
