import json, importlib.util, hashlib, re
_spec = importlib.util.spec_from_file_location("wd", "/home/hatch/workspace/sotd/knowledge/work/c910_watchdiff_2026-12-18.py")
wd = importlib.util.module_from_spec(_spec); _spec.loader.exec_module(wd)
diff, avail = wd.diff, wd.avail

W = "/home/hatch/workspace/sotd/knowledge/work/c1017_b11shd_2026-12-22/watches/"
N = "/home/hatch/workspace/sotd/knowledge/work/c1018_dg_batches_2026-12-22/watches/"
diff(W + "bm_products_2026-12-22_06.json", N + "bm_products_2026-12-22_08.json", "B&M")
diff(W + "cl_products_2026-12-22_06.json", N + "cl_products_2026-12-22_08.json", "CL")
diff(W + "sbs_products_2026-12-22_06.json", N + "sbs_products_2026-12-22_08.json", "SBS")

def concat(pages):
    out = {"products": []}
    for p in pages:
        out["products"] += json.load(open(p))["products"]
    return out
old = concat([W + f"st_p{i}_products_2026-12-22_06.json" for i in (1,2,3,4)])
new = concat([N + f"st_p{i}_products_2026-12-22_08.json" for i in (1,2,3,4)])
json.dump(old, open(N + "st_all_2026-12-22_06.json", "w"))
json.dump(new, open(N + "st_all_2026-12-22_08.json", "w"))
diff(N + "st_all_2026-12-22_06.json", N + "st_all_2026-12-22_08.json", "Stirling")

def show(path, handles):
    d = avail(path)
    for h in handles:
        print("  ", h, "->", d.get(h, "ABSENT"))

print("== B&M standing lines (08:06 feed)")
show(N + "bm_products_2026-12-22_08.json",
     ["barristers-reserve-spice-aftershave-splash",
      "seville-aftershave",
      "ubrique-aftershave-splash", "lavanille-shaving-soap-sample"])
print("== Stirling Goron Spice / BF2026 batch (08:06 feed)")
show(N + "st_all_2026-12-22_08.json",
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
print("== CL TBD titles (08:06 feed)")
show(N + "cl_products_2026-12-22_08.json",
     ["admiral-eau-de-toilette", "envoi-eau-de-toilette", "can-t-stand-the-rain-eau-de-toilette", "sunrise-on-lasalle-eau-de-toilette"])
print("== SBS (08:06 feed)")
d = avail(N + "sbs_products_2026-12-22_08.json")
print("   total products:", len(d), "avail:", sum(1 for v in d.values() if v[1]))
print("== Gatsby (08:06 feed)")
h = open(N + "gatsby_shaving_2026-12-22_08.html","rb").read()
print("   bytes:", len(h), "sha:", hashlib.sha256(h).hexdigest()[:12])
m = re.search(rb"185g|205g", h)
print("   gel weight string found:", m.group(0).decode() if m else "NONE")
