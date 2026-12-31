import json, glob, re, collections
pat = re.compile(r"palace", re.I)
fieldcnt = collections.Counter()
brush_hits = []
for f in sorted(glob.glob("/home/hatch/workspace/sotd/sotd_*.json")) + sorted(glob.glob("/home/hatch/workspace/sotd/matched_*.json")):
    try:
        d = json.load(open(f))
    except Exception as e:
        print("skip", f, e); continue
    items = d if isinstance(d, list) else d.get("data", d.get("rows", []))
    for r in items:
        if not isinstance(r, dict):
            continue
        for k, v in r.items():
            if isinstance(v, str) and pat.search(v):
                fieldcnt[k] += 1
                if k == "brush":
                    brush_hits.append((r.get("thread_date"), r.get("author"), v[:200]))
print("field counts:", dict(fieldcnt))
print("brush-field palace hits:", len(brush_hits))
for h in sorted(brush_hits)[:40]:
    print(h)
# show a sample of non-brush hits to identify what 'palace' is
for f in sorted(glob.glob("/home/hatch/workspace/sotd/sotd_*.json")):
    d = json.load(open(f))
    items = d if isinstance(d, list) else d.get("data", d.get("rows", []))
    n = 0
    for r in items:
        if isinstance(r, dict):
            for k in ("soap","notes","other","fragrance"):
                v = r.get(k)
                if isinstance(v, str) and pat.search(v):
                    print(f, k, "|", r.get("thread_date"), r.get("author"), "|", v[:140].replace("\n"," / "))
                    n += 1
                    break
        if n >= 8: break
    if n >= 8: break
