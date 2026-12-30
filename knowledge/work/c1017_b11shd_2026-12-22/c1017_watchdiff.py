import json, importlib.util, hashlib
_spec = importlib.util.spec_from_file_location("wd", "/home/hatch/workspace/sotd/knowledge/work/c910_watchdiff_2026-12-18.py")
wd = importlib.util.module_from_spec(_spec); _spec.loader.exec_module(wd)
diff, avail = wd.diff, wd.avail

W = "/home/hatch/workspace/sotd/knowledge/work/c1016_gp_2026-12-22/watches/"
N = "/home/hatch/workspace/sotd/knowledge/work/c1017_b11shd_2026-12-22/watches/"
diff(W + "bm_products_2026-12-22_04.json", N + "bm_products_2026-12-22_06.json", "B&M")
diff(W + "cl_products_2026-12-22_04.json", N + "cl_products_2026-12-22_06.json", "CL")
diff(W + "sbs_products_2026-12-22.json", N + "sbs_products_2026-12-22_06.json", "SBS")

def concat(pages):
    out = {"products": []}
    for p in pages:
        out["products"] += json.load(open(p))["products"]
    return out
old = concat([W + f"st_p{i}_products_2026-12-22_04.json" for i in (1,2,3,4)])
new = concat([N + f"st_p{i}_products_2026-12-22_06.json" for i in (1,2,3,4)])
json.dump(old, open(N + "st_all_2026-12-22_04.json", "w"))
json.dump(new, open(N + "st_all_2026-12-22_06.json", "w"))
diff(N + "st_all_2026-12-22_04.json", N + "st_all_2026-12-22_06.json", "Stirling")

def show(path, handles):
    d = avail(path)
    for h in handles:
        print("  ", h, "->", d.get(h, "ABSENT"))

print("== B&M standing lines (06:06 feed)")
show(N + "bm_products_2026-12-22_06.json",
     ["barristers-reserve-spice-aftershave-splash",
      "barristers-reserve-seville-aftershave-splash",
      "ubrique-aftershave-splash", "lavanille-shaving-soap-sample"])
print("== Stirling Goron Spice / BF2026 batch (06:06 feed)")
show(N + "st_all_2026-12-22_06.json",
     ["goron-spice-shave-soap-3oz", "goron-spice-aftershave-splash-2oz",
      "goron-spice-eau-de-toilette-cologne", "goron-spice-bath-soap",
      "goron-spice-post-shave-balm",
      "liguria-shave-soap-3oz", "liguria-aftershave-splash-2oz",
      "liguria-eau-de-toilette-cologne", "liguria-bath-soap",
      "liguria-post-shave-balm",
      "peffercorn-shave-soap-3oz", "peffercorn-aftershave-splash-2oz",
      "peffercorn-eau-de-toilette-cologne", "peffercorn-bath-soap",
      "peffercorn-post-shave-balm",
      "rejuvenation-shave-soap-3oz", "rejuvenation-bath-soap",
      "sb-129-eau-de-toilette-cologne"])
print("== CL TBD titles (06:06 feed)")
show(N + "cl_products_2026-12-22_06.json",
     ["admiral", "envoi", "can-t-stand-the-rain", "sunrise-on-lasalle"])
print("== SBS brush collection (06:06 feed)")
d = avail(N + "sbs_products_2026-12-22_06.json")
print("   total products:", len(d), "avail:", sum(1 for v in d.values() if v[1]))
print("   gatsby.sg shaving page bytes:", len(open(N + "gatsby_shaving_2026-12-22_06.html","rb").read()),
      "sha:", hashlib.sha256(open(N + "gatsby_shaving_2026-12-22_06.html","rb").read()).hexdigest()[:12])
import re
html = open(N + "gatsby_shaving_2026-12-22_06.html", encoding="utf-8", errors="replace").read()
m = re.search(r"185g|205g", html)
print("   gel weight string found:", m.group(0) if m else "NONE")
