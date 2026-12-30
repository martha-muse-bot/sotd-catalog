import json, glob, re, collections
files = sorted(glob.glob("sotd_20*_full.json"))
rows = []
for f in files:
    rows.extend(json.load(open(f)))
pi = sorted([r for r in rows if r.get("author")=="pi-rho"], key=lambda r: r.get("thread_date",""))
print("pi-rho rows:", len(pi), "range:", pi[0].get("thread_date"), "->", pi[-1].get("thread_date"))

def fld(r, k):
    v = r.get(k)
    return v if isinstance(v, str) else ""

# 1) full notes for key dates
for d in ("2025-09-01","2025-09-02","2025-09-03","2025-11-10","2025-11-18","2025-11-19","2025-11-20","2025-11-21","2025-11-22"):
    for r in pi:
        if r.get("thread_date")==d:
            print(f"\n=== {d} ===")
            print("preshave:", fld(r,"preshave"), "| soap:", fld(r,"soap")[:80])
            print("NOTES:", r.get("notes","")[:1200].replace("\n"," "))
# 2) any Haverford mention (any field/notes) outside Sep-Nov 2025
print("\n--- Haverford mentions outside 2025-09..2025-11 ---")
for r in pi:
    d = r.get("thread_date","")
    if d[:7] in ("2025-09","2025-10","2025-11"): continue
    blob = json.dumps(r, ensure_ascii=False).lower()
    if "haverford" in blob:
        print(d, "| preshave:", fld(r,"preshave"), "| notes:", r.get("notes","")[:200].replace("\n"," "))
print("(done)")
# 3) his preshave field across 2025-2026 (top values by period)
def period(d):
    if d < "2025-09-01": return "before Sep 2025"
    if d <= "2025-11-20": return "burst Sep-Nov 2025"
    return "after Nov 2025"
for p in ("before Sep 2025","burst Sep-Nov 2025","after Nov 2025"):
    c = collections.Counter()
    n = 0
    for r in pi:
        if period(r.get("thread_date",""))==p:
            v = fld(r,"preshave")
            if v: c[v]+=1; n+=1
    print(f"\n--- preshave {p}: {n} rows with preshave ---")
    for s,ct in c.most_common(12): print(f"  {ct:3d}  {s}")
# 4) his notes mentioning oil/haverford in the burst window beyond the field rows
print("\n--- notes-field 'haverford'/'pre-shave oil' mentions, pi-rho, all years ---")
for r in pi:
    n = r.get("notes","") or ""
    if "haverford" in n.lower() or "pre-shave oil" in n.lower() or "preshave oil" in n.lower():
        print(r.get("thread_date"), "| preshave:", fld(r,"preshave"), "|", n[:260].replace("\n"," "))
