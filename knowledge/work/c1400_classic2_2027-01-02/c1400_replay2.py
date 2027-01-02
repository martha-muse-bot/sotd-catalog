#!/usr/bin/env python3
"""Replay-read the generic engraving product page, 2025-03-26 (5 days pre-split)."""
import subprocess
UA = "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0 Safari/537.36"
fn = "generic_engraving_20250326.html"
url = "https://web.archive.org/web/20250326050714id_/https://arnoshavingbrush.com/products/titanium-special-version-shaving-brush-handle"
for attempt in range(3):
    r = subprocess.run(["curl", "-s", "-m", "60", "-A", UA, "-o", fn, "-w", "%{http_code} %{size_download}", url],
                       capture_output=True, text=True)
    print(fn, "attempt", attempt+1, r.stdout.strip(), flush=True)
    try:
        t = open(fn, encoding="utf-8", errors="replace").read()
        if "Height" in t or "Size:" in t:
            print("   has dimension text, bytes", len(t)); break
    except Exception as e:
        print("   read fail", e)
