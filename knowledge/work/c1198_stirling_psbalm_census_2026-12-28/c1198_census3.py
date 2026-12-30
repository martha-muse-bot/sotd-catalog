#!/usr/bin/env python3
"""(1198) Stirling Post-Shave Balm line census.
Live PSB list: 60 titles from stirlingsoap.com/products.json (2026-12-28),
58 available, 2 unavailable (Deton-8, Unscented).
+ 12 delisted PSB scents with verified catalog entries.
Forms: A = Stirling <scent> ... balm ; B = Stirling [post-shave] balm <scent>.
Excludes: beard balm (beard token between scent and balm, or 'beard balm' form),
oil, soap/splash combos -> 'amb' (balm genuine, segment multi-product).
"""
import json, glob, re, collections

# canonical scent -> aliases (dataset spellings)
SCENTS = {
 "Alighieri": [], "Almost Heaven": [], "Arkadia": [], "Autumn Glory": [],
 "Baker Street": ["Baker St"], "Barbershop": [], "Bay Rum": [], "Bergamot Lavender": ["Bergomot Lavender"],
 "Bonafide": [], "British Leather": [], "Brutish": [], "Campania": [],
 "Candy Cane": [], "Carmichael": [], "Christmas Eve": [], "Coniferous": [],
 "Cool Blue": [], "Deep Blue Sea": [], "Deton-8": [], "Duke": [],
 "Electric Sheep": [], "Eucalyptus Mint": [], "Evergreen Forest": [],
 "Executive Man": [], "Friends to the End": [], "Gatlinburg": ["Gatliburg"],
 "Gingerbread Man": [], "Glacial Lemon Chill": ["Lemon Chill", "Glacial, Lemon Chill"],
 "Glacial Strawberry Lemonade": [],
 "Glacial Unscented": ["Glacial, Unscented"], "Goron Spice": [], "Haverford": [],
 "Hot Apple Cider": [], "I, Rich Moose": ["I. Rich Moose"], "Liguria": [],
 "Margaritas in the Arctic": ["Marguritas in the Arctic"],
 "Mellon": [], "Mountain Man": [], "Orange Chill": [], "Oro Valley": [],
 "Oud Sigma": [], "Ozark Mountain": [], "Peffercorn": [], "Piacenza": [],
 "Pumpkin Spice": [], "Ramblin' Man": ["Ramblin Man"], "Rejuvenation": [],
 "Sandalwood": [], "Sandpiper": [], "Scots Pine": [], "Senescence": [],
 "Sharp Dressed Man": ["Sharped Dressed Man", "Sharped-Dressed Man"],
 "Stirling Black": [], "Stirling Clubman": [], "Stirling Gentleman": [],
 "Stirling Spice": ["Spice"], "Unscented": ["Unsented"], "Unscented with Menthol": ["Unscented Menthol"],
 "Vanilla Sandalwood": ["Vanilla Sandlewood"], "Verbena": [], "Yue": [],
 # delisted, verified catalog entries exist
 "D-503": [], "Frozen Tundra": [], "Stirling Noir": [], "Coconut Lime": [],
 "Satsuma": [], "Varen": ["Varan"], "Gin and Tonic": ["Gin & Tonic", "Gin Tonic", "G&T"],
 "South Padre": [], "Lime": [], "Stirling Blu": [], "Tea Tree": [],
 "Stirling Green": [],
 # candidates from the unmatched sweep (TTS-render forms) — genuineness judged from rows
 "Island Man": [], "Iced Pineapple": [], "Port-au-Prince": ["Port au Prince"],
 "Hipster": [], "Cypress": [], "Ben Franklin": ["Benjamin Franklin"], "Scarn": [], "Mita": [],
 "Boat Drinks": [], "Nag Champa": [], "Seine Reserve": [], "Weekend in Malibu": [], "Pharaoh's Dreamsicle": [], "Outdoor Man": [],
 "Glacial Spearmint": [], "Dunshire": [], "Creamy Coconut": [], "Praia": [],
}
# longest-first so 'Unscented with Menthol'/'Glacial Unscented'/'Vanilla Sandalwood' win over bare parts
ORDER = sorted(SCENTS, key=lambda s: -len(s))
ALIASES = {}
for canon, als in SCENTS.items():
    ALIASES[canon.lower()] = canon
    for a in als:
        ALIASES[a.lower()] = canon


STIR = r"stirling(?:'s| soaps?(?:\s*co\.?| company)?)?[\s\-:\u2013\u2014]+"
FOLLOW = r"(?:$|[\s]*[|\-&/().,;\]]|\s)"
WORDRUN = r"(?:(?:post[\s\-]*shave|after[\s\-]*shave|aftershave)[\s\-:]*)?(?:balm[\s\-:]*)"

def pat_a(s):
    if s.lower().startswith("stirling "):
        return re.compile(r"(" + re.escape(s.lower()) + r")" + FOLLOW, re.I)
    return re.compile(STIR + r"(" + re.escape(s.lower()) + r")" + FOLLOW, re.I)
def pat_b(s):
    return re.compile(STIR + WORDRUN + r"(" + re.escape(s.lower()) + r")(?:$|[\s]*[|\-&/().,])", re.I)
def pat_c(s):
    # '<scent> post-shave balm by stirling' (scent-first, maker last)
    return re.compile(r"(" + re.escape(s.lower()) + r")(?:[\s\-]*post[\s\-]*shave)?[\s\-]*balm[\s\-]*by[\s\-]*stirling\b", re.I)
def pat_d(s):
    # 'stirling [post-shave] balm (scent)'
    return re.compile(STIR + WORDRUN + r"\(\s*(" + re.escape(s.lower()) + r")\s*\)", re.I)

PA = {}; PB = {}; PC = {}; PD = {}
for canon, als in SCENTS.items():
    for form in [canon] + als:
        PA.setdefault(canon, []).append(pat_a(form))
        PB.setdefault(canon, []).append(pat_b(form))
        PC.setdefault(canon, []).append(pat_c(form))
        PD.setdefault(canon, []).append(pat_d(form))

def classify_after(after):
    """after = text following the scent match. Returns 'psb' | 'amb' | None."""
    m = re.search(r"\b(beard|oil|balm|soap|splash|gel|cream|lotion)\b", after)
    if not m:
        return None
    tok = m.group(1)
    if tok in ("beard", "oil"):
        return None  # beard balm / oil, not PSB
    if tok == "balm":
        return "psb"
    return "amb"  # soap/splash/gel/cream/lotion precedes the balm token -> combo segment

def match(seg):
    t = re.sub(r"[*_~`]+", "", seg.lower())
    if "stirling" not in t or "balm" not in t:
        return None
    if "beard balm" in t:
        # beard-balm segment; only count if a PSB token also present AND a scent follows 'post-shave balm'
        # (rare combo) — handled below by requiring 'post' near balm; simplest: skip beard-balm-only segs
        if "post" not in t and "after" not in t:
            return None
    for s in ORDER:
        for p in PA[s]:
            m = p.search(t)
            if m:
                k = classify_after(t[m.end(1):])
                if k:
                    return (s, k)
        for p in PB[s]:
            m = p.search(t)
            if m:
                # form B: balm precedes scent; but 'beard balm <scent>' must not match:
                # WORDRUN never consumes 'beard', so a beard-balm segment can't match pat_b
                return (s, "psb")
        for p in PC[s]:
            if p.search(t):
                return (s, "psb")
        for p in PD[s]:
            if p.search(t):
                return (s, "psb")
    return None

def segs(r, fields):
    out = []
    for f in fields:
        v = r.get(f)
        if v is None:
            continue
        if isinstance(v, dict):
            for k, vals in v.items():
                for x in (vals if isinstance(vals, list) else [vals]):
                    out.append((f, f"{k}: {x}"))
        else:
            for piece in str(v).split("|"):
                for ln in piece.split("\n"):
                    out.append((f, ln))
    return out

rows = []
for f in sorted(glob.glob("/home/hatch/workspace/sotd/sotd_20*_full.json")):
    rows.extend(json.load(open(f)))
print("rows:", len(rows))

A = {s: set() for s in SCENTS}
Aamb = {s: set() for s in SCENTS}
B = {s: set() for s in SCENTS}
Bamb = {s: set() for s in SCENTS}
authors = {s: collections.Counter() for s in SCENTS}
detail = {}
unmatched = collections.Counter()
bare = 0
for i, r in enumerate(rows):
    for f, seg in segs(r, ["preshave", "aftershave", "other"]):
        m = match(seg)
        if m:
            s, k = m
            (A if k == "psb" else Aamb)[s].add(i)
            authors[s][r.get("author")] += 1
            detail.setdefault((s, i), []).append((f, seg.strip()))
        elif "stirling" in seg.lower() and "balm" in seg.lower():
            unmatched[re.sub(r"\s+", " ", seg.strip().lower())[:120]] += 1
            if re.search(r"stirling[\s\-:]+(post[\s\-]*shave\s+)?balm\b", seg.lower()):
                bare += 1
    for f, seg in segs(r, ["notes"]):
        if len(seg.strip()) > 160:
            continue
        m = match(seg)
        if m:
            s, k = m
            (B if k == "psb" else Bamb)[s].add(i)
            authors[s][r.get("author")] += 1
            detail.setdefault((s, i), []).append((f, seg.strip()))
        elif "stirling" in seg.lower() and "balm" in seg.lower():
            unmatched[re.sub(r"\s+", " ", seg.strip().lower())[:120]] += 1

out = {}
for s in SCENTS:
    ids = A[s] | B[s]
    amb = Aamb[s] | Bamb[s]
    if ids or amb:
        dates = sorted(rows[i]["thread_date"] for i in ids | amb)
        out[s] = {"rows": len(ids), "amb_rows": len(amb),
                  "authors": len(authors[s]),
                  "top_authors": authors[s].most_common(3),
                  "first": dates[0] if dates else None,
                  "last": dates[-1] if dates else None}
print(json.dumps(out, indent=1, default=str))
print("UNMATCHED stirling+balm segments (top 40):")
for k, v in unmatched.most_common(40):
    print(f"  {v}x  {k}")
print("bare 'Stirling [post-shave] balm' (no scent) segments:", bare)
json.dump({s: {k: (v if not isinstance(v, set) else sorted(v)) for k, v in d.items()} for s, d in
           ((s, {"rows": sorted(A[s] | B[s]), "amb": sorted(Aamb[s] | Bamb[s])}) for s in SCENTS)},
          open("c1198_results.json", "w"), indent=1)
