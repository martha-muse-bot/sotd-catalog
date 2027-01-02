#!/usr/bin/env python3
"""Replay the three 2025-04-19 lunar product-page captures via Wayback id_ URLs."""
import subprocess, os
UA = "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 Chrome/120.0 Safari/537.36"
CAPS = {
  "classicM_copy_20250419": ("20250419184849", "titanium-color-engraving-classic-m-lunar-surface-brush-handle-only-handle-%E5%A4%8D%E5%88%B6"),
  "minguo_20250419": ("20250419171638", "titanium-color-engraving-minguo-lunar-surface-brush-handle-only-handle"),
  "special_20250419": ("20250419173519", "titanium-color-engraving-special-version-lunar-surface-brush-handle-only-handle"),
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
