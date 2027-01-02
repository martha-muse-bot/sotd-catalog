#!/usr/bin/env python3
"""Replay-read the generic engraving handle product page (2024-10-16) + Special lunar 2026-06-07."""
import subprocess, re
UA = "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0 Safari/537.36"
jobs = {
  "generic_engraving_20241016.html": "https://web.archive.org/web/20241016080159id_/https://arnoshavingbrush.com/products/titanium-special-version-shaving-brush-handle",
  "special_lunar_20260607.html": "https://web.archive.org/web/20260607105337id_/https://arnoshavingbrush.com/products/titanium-color-engraving-special-version-lunar-surface-brush-handle-only-handle",
}
for fn, url in jobs.items():
    for attempt in range(3):
        r = subprocess.run(["curl", "-s", "-m", "60", "-A", UA, "-o", fn, "-w", "%{http_code} %{size_download}", url],
                           capture_output=True, text=True)
        print(fn, "attempt", attempt+1, r.stdout.strip(), flush=True)
        try:
            t = open(fn, encoding="utf-8", errors="replace").read()
            if "Size:" in t or "size" in t.lower():
                print("   has Size text, bytes", len(t)); break
            print("   no Size text; head:", t[:120].replace("\n", " "))
        except Exception as e:
            print("   read fail", e)
