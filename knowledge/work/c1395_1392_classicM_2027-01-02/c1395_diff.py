#!/usr/bin/env python3
"""Full-description diff of the three lunar product pages + variant-id extraction."""
import re, html, difflib, json
descs = {}
for name in ("classicM_copy_20250419", "minguo_20250419", "special_20250419"):
    h = open(f"{name}.html", encoding="utf-8", errors="replace").read()
    dm = re.search(r'class="product__description[^"]*"[^>]*>(.*?)</div>', h, re.S)
    txt = html.unescape(re.sub(r"<[^>]+>", "\n", dm.group(1))) if dm else ""
    lines = [l.strip() for l in txt.splitlines() if l.strip()]
    descs[name] = lines
    print("=" * 80)
    print(name, "desc lines:", len(lines))
    for i, l in enumerate(lines):
        print(f"  {i:02d} {l}")
    # variant ids: search for variants JSON block
    vm = re.search(r'"variants":\s*\[(.*?)\]\s*,\s*"', h, re.S)
    if vm:
        ids = re.findall(r'"id":\s*(\d+)', vm.group(1))
        titles = re.findall(r'"title":\s*"([^"]+)"', vm.group(1))
        print("  VARIANTS:", list(zip(ids, titles)))
    else:
        # fallback: look for product JSON with id/title pairs near "For23"
        print("  variants block not found via regex; raw For23 contexts:")
        for m in re.finditer(r'.{120}For23/24 kont.{80}', h):
            print("   ...", m.group(0).replace("\n", " ")[:220])
json.dump(descs, open("c1395_descs.json", "w"), indent=1, ensure_ascii=False)
print()
print("DIFF classicM_copy vs minguo:")
for l in difflib.unified_diff(descs["classicM_copy_20250419"], descs["minguo_20250419"], lineterm=""):
    print(" ", l)
print("DIFF classicM_copy vs special:")
for l in difflib.unified_diff(descs["classicM_copy_20250419"], descs["special_20250419"], lineterm=""):
    print(" ", l)
