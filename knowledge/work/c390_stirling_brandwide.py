#!/usr/bin/env python3
"""(c4-narrow-390): is the Stirling oil-use collapse oil-specific or brand-wide?
Compare Stirling soap / aftershave / fragrance / any-field use 2024 vs 2025 vs 2026,
normalized per 1,000 rows, plus a B&M soap control and a monthly 2026 Stirling split.
Dataset: sotd_2016-2026_full.json only (matched_*.json excluded)."""
import json, glob, re, collections

files = sorted(glob.glob("/home/hatch/workspace/sotd/sotd_*_full.json"))
rows = []
for f in files:
    rows.extend(json.load(open(f)))
print("total rows:", len(rows))

def has(s, pat):
    return isinstance(s, str) and re.search(pat, s, re.I)

OIL = re.compile(r"stirling.*(beard oil|pre-shave oil|preshave oil|shave oil)|(beard oil|pre-shave oil|preshave oil|shave oil).*stirling", re.I)
by_year = collections.defaultdict(lambda: collections.Counter())
for r in rows:
    y = (r.get("thread_date") or "")[:4]
    if not y.isdigit():
        continue
    c = by_year[y]
    c["rows"] += 1
    if has(r.get("soap"), r"stirling"): c["soap"] += 1
    if has(r.get("aftershave"), r"stirling"): c["aftershave"] += 1
    if has(r.get("fragrance"), r"stirling"): c["fragrance"] += 1
    if has(r.get("preshave"), r"stirling"): c["preshave"] += 1
    # any-field stirling
    if any(has(r.get(k), r"stirling") for k in ("razor","blade","brush","soap","preshave","aftershave","fragrance","bowl","other")):
        c["anyfield"] += 1
    # strict oil: stirling oil product strings in any shaving field
    if any(has(r.get(k), r"stirling") and has(r.get(k), r"(beard oil|pre-shave oil|preshave oil|shave oil)") for k in ("soap","preshave","aftershave","fragrance","other")):
        c["oil_strict"] += 1
    # B&M soap control
    if has(r.get("soap"), r"barrister and mann|barrister & mann|\bb&m\b"): c["bm_soap"] += 1
    # Stirling soap distinct authors
    if has(r.get("soap"), r"stirling"): c["soap_authors_" + str(r.get("author"))] += 0  # placeholder, authors counted below

print(f"{'year':>5} {'rows':>6} {'soap':>5} {'/1k':>6} {'aftershave':>10} {'/1k':>6} {'frag':>5} {'/1k':>6} {'preshave':>8} {'/1k':>6} {'any':>6} {'/1k':>6} {'oil':>4} {'bmsoap':>6} {'/1k':>6}")
for y in sorted(by_year):
    c = by_year[y]
    n = c["rows"]
    def rate(k): return round(1000*c[k]/n, 2) if n else 0
    print(f"{y:>5} {n:>6} {c['soap']:>5} {rate('soap'):>6} {c['aftershave']:>10} {rate('aftershave'):>6} {c['fragrance']:>5} {rate('fragrance'):>6} {c['preshave']:>8} {rate('preshave'):>6} {c['anyfield']:>6} {rate('anyfield'):>6} {c['oil_strict']:>4} {c['bm_soap']:>6} {rate('bm_soap'):>6}")

# Stirling soap authors per year (2024/2025/2026)
for y in ("2024", "2025", "2026"):
    auth = collections.Counter(r["author"] for r in rows if (r.get("thread_date") or "")[:4] == y and has(r.get("soap"), r"stirling"))
    print(y, "stirling-soap authors:", len(auth), "top:", auth.most_common(5))

# Monthly 2026 Stirling soap / aftershave / oil
print("\n2026 monthly (rows, stirling soap, stirling aftershave, stirling oil-strict):")
for m in range(1, 13):
    mm = f"2026-{m:02d}"
    sub = [r for r in rows if (r.get("thread_date") or "")[:7] == mm]
    if not sub: continue
    s = sum(1 for r in sub if has(r.get("soap"), r"stirling"))
    a = sum(1 for r in sub if has(r.get("aftershave"), r"stirling"))
    o = sum(1 for r in sub if any(has(r.get(k), r"stirling") and has(r.get(k), r"(beard oil|pre-shave oil|preshave oil|shave oil)") for k in ("soap","preshave","aftershave","fragrance","other")))
    print(f"  {mm}: rows={len(sub)} soap={s} aftershave={a} oil={o}")

# Monthly 2025 Stirling oil for the 90-use baseline shape
print("\n2025 monthly Stirling oil-strict:")
for m in range(1, 13):
    mm = f"2025-{m:02d}"
    sub = [r for r in rows if (r.get("thread_date") or "")[:7] == mm]
    o = sum(1 for r in sub if any(has(r.get(k), r"stirling") and has(r.get(k), r"(beard oil|pre-shave oil|preshave oil|shave oil)") for k in ("soap","preshave","aftershave","fragrance","other")))
    print(f"  {mm}: oil={o} rows={len(sub)}")
