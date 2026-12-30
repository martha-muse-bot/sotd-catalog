#!/usr/bin/env python3
"""(1196) AMB-pool sampling: read full rows for bare-'Stirling X Balm' notes lines."""
import json, glob, re, collections, random
rows=[]
for f in sorted(glob.glob("/home/hatch/workspace/sotd/sotd_20*_full.json")):
    rows.extend(json.load(open(f)))
SCENTS = ["Christmas Eve","British Leather","Bonafide","Carmichael","Alighieri",
"Oud Sigma","Autumn Glory","Sandalwood","Stirling Black","Oro Valley","Deton-8",
"Stirling Clubman","Friends to the End","I, Rich Moose","Duke","Cool Blue",
"Campania","Margaritas in the Arctic","Ramblin' Man","Stirling Spice",
"Deep Blue Sea","Haverford","Piacenza","Arkadia","Sandpiper","Unscented",
"Stirling Gentleman","Sharp Dressed Man","Ozark Mountain","Mountain Man",
"Executive Man","Coniferous","Bergamot Lavender","Bay Rum","Barbershop",
"Baker Street","Arlen","Light-ish Red","Mediterranean Man","Outdoor Man","Stirling Green",
"The Fresher","Triumph","West Indies Lime","Island Man","Ben Franklin","Hipster","Agar","Dunshire","Weekend in Malibu"]
STIR = r"stirling(?:'s| soap co\.?| soap company)?[\s\-:]+"
def find_scent(t):
    for s in SCENTS:
        if re.search(STIR + re.escape(s.lower()) + r"(?:$|[\s]*[|\-&/().,]|[\s]+(?:balm|beard|oil|preshave|pre[\s\-]shave|shave)\b)", t):
            return s
        if s.lower().startswith("stirling ") and re.search(re.escape(s.lower()) + r"(?:$|[\s]*[|\-&/().,]|[\s]+(?:balm|beard|oil|preshave|pre[\s\-]shave|shave)\b)", t):
            return s
    return None
amb=[]
for i,r in enumerate(rows):
    v=r.get("notes")
    if not v: continue
    for piece in str(v).split("|"):
        for ln in piece.split("\n"):
            t=ln.strip()
            if len(t)>160 or "stirling" not in t.lower() or "balm" not in t.lower(): continue
            tl=t.lower()
            if "beard" in tl or "post-shave" in tl or "post shave" in tl or "aftershave" in tl or "after shave" in tl: continue
            if re.search(r"\boil\b|soap|shampoo|bath|butter|splash|\bedt\b|\bedp\b", tl): continue
            s=find_scent(tl)
            if s: amb.append((s,i,t))
print("AMB notes lines:", len(amb))
c=collections.Counter(s for s,_,_ in amb)
print(dict(c))
# author concentration for the big two
for s in ("Unscented","Executive Man","Sharp Dressed Man","Barbershop"):
    ids=[i for ss,i,_ in amb if ss==s]
    au=collections.Counter(rows[i]["author"] for i in ids)
    print(f"{s}: {len(ids)} rows, {len(au)} authors, top {au.most_common(3)}")
# print full rows for a random-ish sample of Unscented + Executive Man AMB
random.seed(1196)
for s in ("Unscented","Executive Man"):
    pool=[(i,t) for ss,i,t in amb if ss==s]
    print(f"\n===== {s} sample (10 of {len(pool)}) =====")
    for i,t in random.sample(pool, min(10,len(pool))):
        r=rows[i]
        print(f"-- {r['author']} {r['thread_date']} | notes-line: {t!r}")
        print(f"   preshave={str(r.get('preshave'))[:100]!r} aftershave={str(r.get('aftershave'))[:100]!r} other={str(r.get('other'))[:100]!r}")
# check: do AMB authors ALSO log beard balm explicitly elsewhere? (beard-balm authors set)
bb_authors={"pencilneckgeekster","Impressive_Donut114"}
amb_authors=set(rows[i]["author"] for _,i,_ in amb)
print("\nAMB authors who are also explicit beard-balm authors:", amb_authors & bb_authors)
print("explicit beard-balm authors:", bb_authors)
# who are the top AMB authors overall?
print("top AMB authors:", collections.Counter(rows[i]["author"] for _,i,_ in amb).most_common(10))
