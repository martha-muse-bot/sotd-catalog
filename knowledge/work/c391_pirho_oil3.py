import json, glob, collections
files = sorted(glob.glob("sotd_20*_full.json"))
rows = []
for f in files:
    rows.extend(json.load(open(f)))
pi = sorted([r for r in rows if r.get("author")=="pi-rho"], key=lambda r: r.get("thread_date",""))
def fld(r, k):
    v = r.get(k)
    return v if isinstance(v, str) else ""
def notes(r):
    return r.get("notes") or ""
# 2) where does 'haverford' appear in the March 2025 rows?
print("--- March 2025 Haverford rows, field-level ---")
for r in pi:
    d = r.get("thread_date","")
    if d[:7] != "2025-03": continue
    for k in ("preshave","aftershave","soap","razor","blade","fragrance","brush"):
        v = fld(r,k)
        if "haverford" in v.lower(): print(d, k, "=>", v)
    o = r.get("other")
    if isinstance(o, dict):
        for kk,vv in o.items():
            if isinstance(vv,str) and "haverford" in vv.lower(): print(d, "other:"+kk, "=>", vv)
    if "haverford" in notes(r).lower(): print(d, "NOTES =>", notes(r)[:200].replace("\n"," "))
# 3) preshave census by period
def period(d):
    if d < "2025-09-01": return "before Sep 2025"
    if d <= "2025-11-20": return "burst Sep-Nov 2025"
    return "after Nov 2025"
for p in ("before Sep 2025","burst Sep-Nov 2025","after Nov 2025"):
    c = collections.Counter(); n=0; tot=0
    for r in pi:
        if period(r.get("thread_date",""))==p:
            tot+=1
            v = fld(r,"preshave")
            if v: c[v]+=1; n+=1
    print(f"\n--- preshave {p}: {tot} rows, {n} with preshave ---")
    for s,ct in c.most_common(12): print(f"  {ct:3d}  {s}")
# 4) notes mentions of haverford / pre-shave oil, all years
print("\n--- notes-field haverford/preshave-oil mentions, all years ---")
for r in pi:
    n = notes(r).lower()
    if "haverford" in n or "pre-shave oil" in n or "preshave oil" in n or "shave oil" in n:
        print(r.get("thread_date"), "| preshave:", fld(r,"preshave"), "|", notes(r)[:240].replace("\n"," "))
# 5) posting frequency: rows per month 2025
print("\n--- pi-rho rows per month ---")
print(dict(sorted(collections.Counter(r.get("thread_date","")[:7] for r in pi).items())))
# 6) Aug 2025 notes: any purchase/oil narration?
print("\n--- Aug 2025 notes mentioning oil/buy/order/maggard ---")
for r in pi:
    if r.get("thread_date","")[:7]=="2025-08":
        n = notes(r).lower()
        if any(w in n for w in ("oil","haverford","maggard","order","bought","new bottle","arrived")):
            print(r.get("thread_date"), "|", notes(r)[:240].replace("\n"," "))
