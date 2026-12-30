#!/usr/bin/env python3
"""Watch diff for learner run 2026-12-23 ~12:06 EST (c1042).
OLD = c1050 06:06 feeds; NEW = this run. Handles read off the feed, never guessed:
show() matches by title substring."""
import json, subprocess, hashlib, re, os

OLD = "/home/hatch/workspace/sotd/knowledge/work/c1067_wwbw_site_2026-12-23/watches/"
OLD8 = "/home/hatch/workspace/sotd/knowledge/work/c1067_wwbw_site_2026-12-23/watches/"
N = "/home/hatch/workspace/sotd/knowledge/work/c1069_wwbw_knots_2026-12-23/watches/"
os.makedirs(N, exist_ok=True)
TS = "2026-12-23_20"

def fetch(url, out):
    r = subprocess.run(["curl", "-s", "-L", "--max-time", "60", url, "-o", out],
                       capture_output=True, text=True)
    ok = r.returncode == 0 and os.path.exists(out) and os.path.getsize(out) > 0
    print(("OK  " if ok else "FAIL"), url, os.path.getsize(out) if os.path.exists(out) else 0)
    return ok

fetch("https://barristerandmann.com/products.json?limit=250", N + f"bm_products_{TS}.json")
fetch("https://chatillonlux.com/products.json?limit=250", N + f"cl_products_{TS}.json")
fetch("https://summerbreaksoaps.com/products.json?limit=250", N + f"sbs_products_{TS}.json")
for i in (1, 2, 3, 4):
    fetch(f"https://stirlingsoap.com/products.json?limit=250&page={i}", N + f"st_p{i}_products_{TS}.json")
fetch("https://gatsby.sg/product/facecare/shaving/", N + f"gatsby_shaving_{TS}.html")
fetch("https://stirlingsoap.com/pages/scent-descriptions", N + f"scent_desc_{TS}.html")
fetch("https://stonefieldshave.com/products.json?limit=250&page=1", N + f"stonefield_p1_{TS}.json")
fetch("https://stonefieldshave.com/products.json?limit=250&page=2", N + f"stonefield_p2_{TS}.json")
fetch("https://touqueandtoucan.com/wp-json/wc/store/v1/products?per_page=100", N + f"touque_wc_{TS}.json")
fetch("https://avsoapco.com/products.json?limit=250", N + f"av_products_{TS}.json")
for name, url in [
    ("tfs511_soap", "https://www.labarberiashop.com/es/jabones-afeitar/1785-jabon-de-afeitar-tfs-511-150-ml-8004214002715.html"),
    ("tfs511_as", "https://www.labarberiashop.com/en/pre-post-shave/1786-tfs-511-aftershave-lotion-100-ml-8004214002722.html"),
    ("tfs75_soap", "https://www.labarberiashop.com/en/home/1132-tfs-75th-anniversary-witch-hazel-oak-shaving-soap-150-mlr-8004214001916.html"),
    ("tfs75_as", "https://www.labarberiashop.com/en/pre-post-shave/1133-tfs-75-anniversary-aftershave-witch-hazel-oak-100ml-8004214001923.html"),
]:
    fetch(url, N + f"{name}_{TS}.html")

def load(p):
    d = json.load(open(p))
    return d["products"] if isinstance(d, dict) and "products" in d else d

def avail(p):
    vs = p.get("variants", [])
    if not vs: return None, None
    av = [bool(v.get("available")) for v in vs]
    return any(av), all(av)

def diff_feed(old_f, new_f, name):
    old = {p["id"]: p for p in load(old_f)}
    new = {p["id"]: p for p in load(new_f)}
    o_any = sum(1 for p in old.values() if avail(p)[0]); n_any = sum(1 for p in new.values() if avail(p)[0])
    o_all = sum(1 for p in old.values() if avail(p)[1]); n_all = sum(1 for p in new.values() if avail(p)[1])
    print(f"{name}: total {len(old)}->{len(new)} any-avail {o_any}->{n_any} all-avail {o_all}->{n_all}")
    for pid in sorted(set(old) | set(new)):
        if pid not in old: print(f"  NEW id={pid} title={new[pid].get('title')!r}")
        elif pid not in new: print(f"  GONE id={pid} title={old[pid].get('title')!r}")
        else:
            oa, ob = avail(old[pid]); na, nb = avail(new[pid])
            if (oa, ob) != (na, nb):
                print(f"  FLIP id={pid} {old[pid].get('title')!r}: any {oa}->{na} all {ob}->{nb}")
    return new

print()
bm = diff_feed(OLD + "bm_products_2026-12-23_18.json", N + f"bm_products_{TS}.json", "B&M")
cl = diff_feed(OLD + "cl_products_2026-12-23_18.json", N + f"cl_products_{TS}.json", "CL")
sbs = diff_feed(OLD + "sbs_products_2026-12-23_18.json", N + f"sbs_products_{TS}.json", "SBS")
st_new = {}
for i in (1, 2, 3, 4):
    st_new.update(diff_feed(OLD + f"st_p{i}_products_2026-12-23_18.json", N + f"st_p{i}_products_{TS}.json", f"Stirling p{i}"))
json.dump({"products": list(st_new.values())}, open(N + f"st_all_{TS}.json", "w"))

def show(prods, *subs):
    for p in prods:
        t = p.get("title", "")
        if all(s.lower() in t.lower() for s in subs):
            vs = p.get("variants", [])
            det = [(v.get("title"), bool(v.get("available")), v.get("price")) for v in vs]
            print(f"  {t!r} handle={p.get('handle')} variants={det}")

print("--- B&M watch items ---")
show(bm.values(), "spice", "aftershave", "splash")
show(bm.values(), "seville", "aftershave")
show(bm.values(), "ubrique", "aftershave", "splash")
show(bm.values(), "lavanille", "sample")
show(bm.values(), "dorco", "prime", "platinum")
print("--- CL TBD titles ---")
for sub in ["admiral", "envoi", "can't stand the rain", "sunrise on lasalle", "confluence", "la petite prairie"]:
    show(cl.values(), sub)
print("--- Stirling watch items ---")
for subs in [("goron spice",), ("liguria", "bath"), ("peffercorn",), ("rejuvenation", "bath"),
             ("sb-129",), ("eggnog",), ("northumbria",), ("lampasas",), ("christmas eve", "body butter")]:
    show(st_new.values(), *subs)
print("--- SBS ---")
print(f"SBS total {len(sbs)}")

print("--- gatsby ---")
for f in [OLD + "gatsby_shaving_2026-12-23_18.html", N + f"gatsby_shaving_{TS}.html"]:
    h = hashlib.sha256(open(f, 'rb').read()).hexdigest()[:16]
    print(f"  {f.split('/')[-1]} sha={h} bytes={os.path.getsize(f)}")

def norm_text(path):
    html = open(path, encoding='utf-8', errors='ignore').read()
    html = re.sub(r'<script.*?</script>', ' ', html, flags=re.S | re.I)
    html = re.sub(r'<style.*?</style>', ' ', html, flags=re.S | re.I)
    text = re.sub(r'<[^>]+>', ' ', html)
    text = re.sub(r'\s+', ' ', text).strip()
    return text

print("--- Scent Descriptions ---")
for f in [OLD8 + "scent_desc_2026-12-23_18.html", N + f"scent_desc_{TS}.html"]:
    t = norm_text(f)
    print(f"  {f.split('/')[-1]} chars={len(t)} sha={hashlib.sha256(t.encode()).hexdigest()[:16]}")

def tfs_state(path):
    h = open(path, encoding='utf-8', errors='ignore').read()
    avail_m = re.search(r'(InStock|OutOfStock|in stock|out of stock|Agotado|Disponible)', h)
    price = re.findall(r'€\s*[\d.,]+', h)
    return (avail_m.group(1) if avail_m else '?', sorted(set(price))[:3])

print("--- TFS La Barberia ---")
for nm in ["tfs511_soap", "tfs511_as", "tfs75_soap", "tfs75_as"]:
    o = tfs_state(OLD8 + nm + "_2026-12-23_18.html")
    n = tfs_state(N + f"{nm}_{TS}.html")
    print(f"  {nm}: old={o} new={n} {'SAME' if o == n else '** CHANGE **'}")

print("--- Stone Field ---")
def sf_count(p):
    d = json.load(open(p)); ps = d["products"] if isinstance(d, dict) else d
    tq = [x for x in ps if 'touque' in (x.get('title','') + x.get('vendor','')).lower()]
    return len(ps), len(tq), sorted({x.get('title') for x in tq})
for tag, p1, p2 in [("16:06", OLD8 + "stonefield_p1_2026-12-23_18.json", OLD8 + "stonefield_p2_2026-12-23_18.json"),
                    ("18:06", N + f"stonefield_p1_{TS}.json", N + f"stonefield_p2_{TS}.json")]:
    c1 = sf_count(p1); c2 = sf_count(p2)
    print(f"  {tag}: total {c1[0]+c2[0]} touque SKUs {c1[1]+c2[1]} titles={sorted(set(c1[2]) | set(c2[2]))}")

print("--- Touque maker site ---")
for f in [OLD8 + "touque_wc_2026-12-23_18.json", N + f"touque_wc_{TS}.json"]:
    d = json.load(open(f))
    ps = d if isinstance(d, list) else d.get("products", d)
    print(f"  {f.split('/')[-1]}: {len(ps)} products; " +
          ", ".join(f"{p.get('name')}={'in' if p.get('is_purchasable') else 'OUT'}" for p in ps if isinstance(p, dict))[:400])

print("--- AVSC ---")
av = load(N + f"av_products_{TS}.json")
print(f"  AVSC total {len(av)} any-avail {sum(1 for p in av if avail(p)[0])}")
for p in av:
    if not avail(p)[0]:
        print(f"    OUT: {p.get('title')!r}")

print("--- WWBW own site ---")
fetch("https://wildwestbrushworks.com/products.json?limit=250", N + f"wwbw_products_{TS}.json")
ww_old = load(OLD8 + "wwbw_products_2026-12-23_18.json") if os.path.exists(OLD8 + "wwbw_products_2026-12-23_18.json") else None
ww_new = load(N + f"wwbw_products_{TS}.json")
print(f"  WWBW total {len(ww_new)} any-avail {sum(1 for p in ww_new if avail(p)[0])}")
if ww_old is not None:
    o = {p["id"]: p for p in ww_old}; n = {p["id"]: p for p in ww_new}
    for pid in sorted(set(o) | set(n)):
        if pid not in o: print(f"  NEW id={pid} title={n[pid].get('title')!r}")
        elif pid not in n: print(f"  GONE id={pid} title={o[pid].get('title')!r}")
        else:
            oa, ob = avail(o[pid]); na, nb = avail(n[pid])
            if (oa, ob) != (na, nb):
                print(f"  FLIP id={pid} {o[pid].get('title')!r}: any {oa}->{na} all {ob}->{nb}")
    for p in ww_new:
        if avail(p)[0]: print(f"  AVAIL: {p.get('title')!r} ${p['variants'][0].get('price')}")
else:
    print("  (no 18:06 WWBW feed to diff against — first WWBW watch)")
    for p in ww_new:
        if avail(p)[0]: print(f"  AVAIL: {p.get('title')!r} ${p['variants'][0].get('price')}")
