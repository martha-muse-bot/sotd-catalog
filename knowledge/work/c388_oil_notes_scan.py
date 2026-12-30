# (c4-narrow-388): do any post-Jul-2026 SOTD notes narrate the Stirling oil
# formula change (buyer-side confirmation of the Jul 8, 2026 changeover)?
# Scan notes in rows with thread_date >= 2026-07-08 for Stirling-oil mentions
# combined with formula-change language, plus a broad Stirling-oil census.
import json, glob, re
pat_change = re.compile(r"reformulat|new formula|new blend|new ingredient|argan|pumpkin seed|changed the (oil|formula|blend|ingredients)|different (oil|formula|ingredients)|old (oil|formula)|previous (oil|formula)", re.I)
pat_oil = re.compile(r"stirling.*\b(oil|beard oil|pre-shave oil|preshave oil)\b|\b(oil|beard oil)\b.*stirling", re.I)
hits_change=[]; hits_oil=[]; n_post_jul=0
for f in sorted(glob.glob("sotd_2026_full.json")):
    for r in json.load(open(f)):
        td=r.get("thread_date","")
        if td < "2026-07-08": continue
        n_post_jul+=1
        note=(r.get("notes") or "")+" "+(r.get("note") or "")
        # also scan all string fields for oil mentions
        blob=json.dumps(r)
        if pat_oil.search(blob):
            hits_oil.append((td, r.get("author",""), r.get("comment_id",""), note[:400]))
        if pat_oil.search(blob) and pat_change.search(blob):
            hits_change.append((td, r.get("author",""), r.get("comment_id",""), note[:600]))
print("rows >= 2026-07-08:", n_post_jul)
print("stirling-oil rows:", len(hits_oil))
print("stirling-oil + change-language rows:", len(hits_change))
for h in hits_change:
    print("CHANGE-HIT:", h)
print("--- oil rows (first 40) ---")
for h in hits_oil[:40]:
    print(h)
