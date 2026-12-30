#!/usr/bin/env python3
"""(1196) discovery: every segment mentioning beard balm; extract scent tokens."""
import json, glob, re, collections
rows=[]
for f in sorted(glob.glob("/home/hatch/workspace/sotd/sotd_20*_full.json")):
    rows.extend(json.load(open(f)))
print("rows:", len(rows))
def segs(r, fields):
    out=[]
    for f in fields:
        v=r.get(f)
        if v is None: continue
        if isinstance(v,dict):
            for k,vals in v.items():
                for x in (vals if isinstance(vals,list) else [vals]): out.append((f,f"{k}: {x}"))
        else:
            for piece in str(v).split("|"):
                for ln in piece.split("\n"): out.append((f,ln))
    return out
hits=[]
for i,r in enumerate(rows):
    for f,seg in segs(r, ["preshave","other"]):
        if "balm" in seg.lower():
            hits.append((i,f,seg.strip()))
    for f,seg in segs(r, ["notes"]):
        if len(seg.strip())>160: continue
        if "balm" in seg.lower():
            hits.append((i,f,seg.strip()))
print("balm segments (preshave/other/notes<=160):", len(hits))
stir = [h for h in hits if "stirling" in h[2].lower()]
print("stirling balm segments:", len(stir))
# classify: beard balm vs post-shave/aftershave balm vs other-brand balm
def kind(seg):
    t=seg.lower()
    if "beard balm" in t: return "beard"
    if "post-shave" in t or "post shave" in t or "aftershave balm" in t or "after shave balm" in t: return "psb"
    return "bare-balm"
c=collections.Counter(kind(h[2]) for h in stir)
print("stirling balm kinds:", dict(c))
# non-stirling balm segments: which brands?
nonstir=[h for h in hits if "stirling" not in h[2].lower()]
print("non-stirling balm segments:", len(nonstir))
print("non-stirling kinds:", dict(collections.Counter(kind(h[2]) for h in nonstir)))
# dump stirling beard-balm segments for scent-token eyeballing
with open("c1196_discover_beard.txt","w") as fh:
    for i,f,seg in stir:
        if kind(seg)=="beard":
            r=rows[i]
            fh.write(f"{r['author']} {r['thread_date']} [{f}] {seg}\n")
print("wrote c1196_discover_beard.txt")
# unique scent-ish tokens: text between 'stirling' and 'beard balm' or after 'beard balm'
toks=collections.Counter()
for i,f,seg in stir:
    if kind(seg)!="beard": continue
    t=seg.lower()
    m=re.search(r"stirling(?:'s| soap co\.?| soap company)?[\s\-:]+(.{0,40}?)\s*(?:beard\s*balm|balm)", t)
    if m: toks[m.group(1).strip()]+=1
    m2=re.search(r"beard\s*balm[\s\-:]+(.{0,40})", t)
    if m2: toks["AFTER:"+m2.group(1).strip()]+=1
print("top middle tokens:")
for k,v in toks.most_common(40): print(f"  {v:4d}  {k!r}")
