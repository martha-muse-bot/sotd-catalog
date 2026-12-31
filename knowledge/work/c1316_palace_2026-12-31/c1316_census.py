import json, glob, re, collections
rows = []
for f in sorted(glob.glob("/home/hatch/workspace/sotd/sotd_*.json")) + sorted(glob.glob("/home/hatch/workspace/sotd/matched_*.json")):
    try:
        d = json.load(open(f))
    except Exception as e:
        print("skip", f, e); continue
    items = d if isinstance(d, list) else d.get("data", d.get("rows", []))
    for r in items:
        rows.append(r)
print("rows:", len(rows))
pat = re.compile(r"palace", re.I)
hits = []
for r in rows:
    s = json.dumps(r)
    if pat.search(s):
        hits.append(r)
print("rows mentioning palace:", len(hits))
# brush-field only
def brush_text(r):
    for k in ("brush","brushes"):
        v = r.get(k)
        if isinstance(v, str): return v
        if isinstance(v, dict): return json.dumps(v)
    return ""
cnt = collections.Counter()
examples = []
for r in hits:
    b = brush_text(r)
    if re.search(r"palace", b, re.I):
        cnt["brush-field"] += 1
        examples.append((r.get("thread_date") or r.get("date") or "", r.get("author") or r.get("user") or "", b[:160]))
    else:
        cnt["other-field-only"] += 1
print(cnt)
for e in sorted(examples)[:40]:
    print(e)
