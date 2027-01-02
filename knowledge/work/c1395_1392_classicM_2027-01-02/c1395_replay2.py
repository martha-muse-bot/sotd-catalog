#!/usr/bin/env python3
"""Replay 3 more captures: Classic-M craters + Palace lunar (Oct 2025), Special plain (Mar 2025)."""
import subprocess, os
UA = "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 Chrome/120.0 Safari/537.36"
CAPS = {
  "classicM_craters_20251008": ("20251008095624", "titanium-color-engraving-classic-m-colored-craters-brush-handle-only-handle"),
  "palace_lunar_20251008": ("20251008104900", "titanium-color-engraving-palace-lunar-surface-brush-handle-only-handle"),
  "special_plain_20250326": ("20250326050714", "titanium-special-version-shaving-brush-handle"),
}
for name, (ts, h) in CAPS.items():
    url = f"https://web.archive.org/web/{ts}id_/https://arnoshavingbrush.com/products/{h}"
    out = f"{name}.html"
    for attempt in (1, 2, 3):
        r = subprocess.run(["curl", "-s", "-m", "90", "-A", UA, "-o", out, "-w", "%{http_code} %{size_download}", url],
                           capture_output=True, text=True)
        sz = os.path.getsize(out) if os.path.exists(out) else 0
        print(name, "attempt", attempt, r.stdout.strip(), "size", sz, flush=True)
        if sz > 50000:
            break
