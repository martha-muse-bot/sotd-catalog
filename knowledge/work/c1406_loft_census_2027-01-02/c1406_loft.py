#!/usr/bin/env python3
"""Run 2027-01-02 ~11:06 — (1405) census the 'Loft recommends' line
across every ARNO feed body. Questions: which letters occur (A-4/A-5/
other?), do letters vary by handle shape, what do they encode, does the
named-knot list vary with the letter?
"""
import json, re, html
from collections import Counter, defaultdict

W = "/home/hatch/workspace/sotd/knowledge/work/c1406_loft_census_2027-01-02/watches/"
prods = json.load(open(W + "arno_products.json"))["products"]
print(f"ARNO products: {len(prods)}")

def text(p):
    b = p.get("body_html") or ""
    b = re.sub(r"<[^>]+>", "\n", b)
    b = html.unescape(b)
    b = re.sub(r"[ \t]+", " ", b)
    b = re.sub(r"\n\s*\n+", "\n", b)
    return b.strip()

loft_re = re.compile(r"([A-Z]-\d+)\s*Loft recommends", re.I)
# knots named in the loft block: capture the ~4 lines after the letter
rows = []
no_loft = []
for p in prods:
    t = text(p)
    m = loft_re.search(t)
    if not m:
        no_loft.append(p)
        continue
    letter = m.group(1).upper()
    # context: from the letter to the next '---' separator or 300 chars
    seg = t[m.start():m.start()+400]
    seg = seg.split("------")[0]
    seg = seg.split("Size")[0]
    seg_lines = [ln.strip() for ln in seg.split("\n") if ln.strip()]
    knots = [ln for ln in seg_lines[1:] if ln and not ln.lower().startswith("size")]
    rows.append((p["title"], p.get("handle"), p.get("created_at"),
                 letter, knots, p.get("product_type")))

print(f"\nwith a Loft-recommends line: {len(rows)} | without: {len(no_loft)}")
print("letter counts:", Counter(r[3] for r in rows))
print("\n--- letter x named-knot-list ---")
by_letter = defaultdict(Counter)
for title, handle, created, letter, knots, ptype in rows:
    by_letter[letter][tuple(knots)] += 1
for letter, c in sorted(by_letter.items()):
    for knots, n in c.most_common():
        print(f"  {letter} x{n}: knots={list(knots)}")

print("\n--- per-product table (letter, knots, created) ---")
for title, handle, created, letter, knots, ptype in sorted(rows, key=lambda r: (r[3], r[0])):
    print(f"  [{letter}] {title!r} created={created[:10] if created else None} knots={knots}")

print("\n--- products WITHOUT a Loft line (sample by type) ---")
print("  no-loft count by product_type:", Counter(p.get("product_type") for p in no_loft))
for p in no_loft[:25]:
    print(f"  - {p['title']!r} type={p.get('product_type')} created={str(p.get('created_at'))[:10]}")
# is the loft line present only on handle listings? check variant titles
def is_handle_only(p):
    vs = p.get("variants", [])
    titles = " ".join(v.get("title","") for v in vs)
    return "Only Handle" in titles or all("mm" in v.get("title","") for v in vs)
print("\n  loft-line products that are handle-only (variant-title test):",
      sum(1 for r in rows if is_handle_only(next(p for p in prods if p['handle']==r[1]))))
print("  no-loft products that are handle-only:",
      sum(1 for p in no_loft if is_handle_only(p)))
# any other letter-like patterns in bodies, e.g. 'B-3 Loft'?
other = Counter()
for p in prods:
    t = text(p)
    for m in re.finditer(r"([A-Z]-\d+)\s*Loft", t, re.I):
        other[m.group(1).upper()] += 1
print("\n  all 'X-N Loft' matches:", dict(other))
# does the letter correlate with handle shape? group by shape word in title
shape_re = re.compile(r"(Classic-2|Classic L|Classic-M|Classic-Narrow|Palace|Special|Ming|Chubby|Scarab|Titan|Tomahawk|Halberd|Forbidden|Fangcun|Flame Mountain|Lighthouse|Shark|Silvery|Glaze)", re.I)
by_shape = defaultdict(Counter)
for title, handle, created, letter, knots, ptype in rows:
    sm = shape_re.search(title)
    by_shape[(sm.group(1) if sm else "OTHER")][letter] += 1
print("\n--- letter by shape word ---")
for shape, c in sorted(by_shape.items()):
    print(f"  {shape}: {dict(c)}")
