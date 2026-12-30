import json
def load(f):
    return json.load(open(f))["products"]
def avail(p): return any(v.get("available") for v in p["variants"])
def allavail(p): return all(v.get("available") for v in p["variants"])
def diff(old,new,label):
    oh={p["handle"]:p for p in old}; nh={p["handle"]:p for p in new}
    print(f"== {label} == old {len(old)}/{sum(avail(p) for p in old)} any-avail / {sum(allavail(p) for p in old)} all-avail -> new {len(new)}/{sum(avail(p) for p in new)} any-avail / {sum(allavail(p) for p in new)} all-avail")
    gone=[h for h in oh if h not in nh]; added=[h for h in nh if h not in oh]
    flips=[(h,avail(oh[h]),avail(nh[h])) for h in nh if h in oh and avail(oh[h])!=avail(nh[h])]
    if gone: print("  GONE:", "; ".join(gone))
    if added:
        for h in added:
            p=nh[h]; print(f"  NEW: {h} | {p.get('title')} | created {p.get('created_at')} | avail {avail(p)} | ${min((v.get('price') for v in p['variants'] if v.get('price') is not None), default='?')}")
    if flips: print("  AVAIL FLIPS:", "; ".join(f"{h} {a}->{b}" for h,a,b in flips))
    pc=[]
    for h in nh:
        if h in oh:
            op=min((v.get("price") for v in oh[h]["variants"] if v.get("price") is not None),default=None)
            np_=min((v.get("price") for v in nh[h]["variants"] if v.get("price") is not None),default=None)
            if op!=np_: pc.append((h,op,np_))
    if pc: print("  PRICE CHANGES:", "; ".join(f"{h}: {a} -> {b}" for h,a,b in pc))
    tc=[(h,oh[h].get("title"),nh[h].get("title")) for h in nh if h in oh and oh[h].get("title")!=nh[h].get("title")]
    if tc: print("  TITLE CHANGES:", tc)
    if not (gone or added or flips or pc or tc): print("  NO CHANGE")
    return new
bm=diff(load("barristerandmann_products_2026-12-14_19.json"),load("barristerandmann_products_2026-12-14_21.json"),"B&M (478)")
# B&M specifics
for h in ("ubrique-aftershave-splash",):
    p=[x for x in bm if x["handle"]==h]
    if p: print("  Ubrique splash avail:", avail(p[0]), "price:", min(v.get("price") for v in p[0]["variants"]))
soaps=[p for p in bm if "shaving-soap" in p["handle"]]
print("  B&M shaving-soap listings:", len(soaps), "available:", [p["handle"] for p in soaps if avail(p)])
print("  B&M bulk updated_at:", max(p.get("updated_at","") for p in bm), "newest created:", max(p.get("created_at","") for p in bm))
st=diff(load("stirlingsoap_products_2026-12-14_19.json"),load("stirlingsoap_products_2026-12-14_21.json"),"Stirling (756)")
for h in ("goron-spice-bath-soap","goron-spice-eau-de-toilette"):
    p=[x for x in st if x["handle"]==h]
    if p: print(f"  {h} avail:", avail(p[0]), "price:", min(v.get("price") for v in p[0]["variants"]))
cl=diff(load("chatillonlux_products_2026-12-14_19.json"),load("chatillonlux_products_2026-12-14_21.json"),"CL (e)")
tbd=[p["title"] for p in cl if "To Be Discontinued" in p.get("title","")]
print("  CL TBD titles:", tbd, "| all TBD avail:", all(avail(p) for p in cl if "To Be Discontinued" in p.get("title","")))
