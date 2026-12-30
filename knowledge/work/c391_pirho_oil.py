import json, glob, re, collections
files = sorted(glob.glob("sotd_20*_full.json"))
rows = []
for f in files:
    rows.extend(json.load(open(f)))
print("total rows:", len(rows))

def is_oil_str(s):
    if not isinstance(s, str): return False
    s2 = s.lower()
    return ("oil" in s2) and ("stirling" in s2)

def row_oil_fields(r):
    hits = []
    for k in ("preshave","aftershave","soap","razor","blade","fragrance","brush"):
        v = r.get(k)
        if isinstance(v, str) and is_oil_str(v): hits.append((k, v))
    o = r.get("other")
    if isinstance(o, dict):
        for kk, vv in o.items():
            if isinstance(vv, str) and is_oil_str(vv): hits.append(("other:"+kk, vv))
    return hits

pi = [r for r in rows if r.get("author")=="pi-rho"]
print("pi-rho rows:", len(pi))
pi_oil = []
for r in pi:
    h = row_oil_fields(r)
    if h: pi_oil.append((r.get("thread_date"), h, r.get("notes","")[:300]))
pi_oil.sort()
print("pi-rho Stirling-oil rows:", len(pi_oil))
bymonth = collections.Counter(d[:7] for d,_,_ in pi_oil)
print("by month:", dict(sorted(bymonth.items())))
print("date range:", pi_oil[0][0], "->", pi_oil[-1][0])
# scent distribution in the burst
scents = collections.Counter()
for d,h,_ in pi_oil:
    for k,v in h: scents[v] += 1
for s,c in scents.most_common(30): print(f"  {c:3d}  {s}")
# notes keywords in burst rows
kw = ["3017","project","challenge","finish","pan","kill","use it up","use-it-up","empty","bottle","every day","daily","month","streak","goal","quest","rotation","only","exclusively","winter","fall","autumn","september","october","november"]
print("\n--- notes keyword hits in pi-rho oil rows ---")
for d,h,n in pi_oil:
    low = n.lower()
    hits = [k for k in kw if k in low]
    if hits:
        print(d, hits, "|", n.replace("\n"," ")[:220])
