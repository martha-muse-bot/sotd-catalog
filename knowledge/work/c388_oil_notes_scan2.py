# (c4-narrow-388) v2 — field-level scan.
# Q: do post-Jul-2026 notes narrate the Stirling oil formula change?
import json, re
change = re.compile(r"reformulat|new formula|new blend|new ingredient|argan|pumpkin|changed (the )?(oil|formula|blend|ingredients)|different (oil|formula|ingredients|blend)|old (oil|formula|blend)|previous (oil|formula|blend)|they (changed|reformulated)|formula change", re.I)
oil_prod = re.compile(r"stirling", re.I)
rows=json.load(open("sotd_2026_full.json"))
post=[r for r in rows if r.get("thread_date","")>="2026-07-08"]
print("rows >= 2026-07-08:", len(post))
# 1. field-level Stirling oil product uses (preshave/aftershave/fragrance)
prod=[]
for r in post:
    for f in ("preshave","aftershave","fragrance","other"):
        v=str(r.get(f) or "")
        if "stirling" in v.lower() and "oil" in v.lower():
            prod.append((r["thread_date"], r["author"], f, v))
print("field-level Stirling-oil product strings:", len(prod))
from collections import Counter
print(Counter((p[3]) for p in prod).most_common(25))
# 2. notes containing both stirling and oil (any distance), and change-language
note_hits=[]
for r in post:
    n=str(r.get("notes") or "")
    if "stirling" in n.lower() and "oil" in n.lower():
        note_hits.append((r["thread_date"], r["author"], n[:800]))
print("notes with stirling+oil:", len(note_hits))
for h in note_hits:
    print("NOTE-HIT:", h)
# 3. any note in post-Jul rows with change-language + stirling anywhere in row
chg=[]
for r in post:
    blob=" ".join(str(r.get(k) or "") for k in ("notes","other"))
    if "stirling" in blob.lower() and change.search(blob):
        chg.append((r["thread_date"], r["author"], blob[:800]))
print("notes stirling+change-language:", len(chg))
for h in chg:
    print("CHG:", h)
