import json, glob
rows = []
for f in sorted(glob.glob("/home/hatch/workspace/sotd/sotd_20*_full.json")):
    rows.extend(json.load(open(f)))
sub = [r for r in rows if r.get("author") == "oswald_heist" and ("13272" in (r.get("brush") or "") or "13732" in (r.get("brush") or ""))]
print("oswald_heist 13272/13732 rows:", len(sub))
for r in sorted(sub, key=lambda r: str(r.get("thread_date"))):
    print(str(r.get("thread_date"))[:10], "|", (r.get("brush") or "").strip(), "| notes:", (r.get("notes") or "")[:120].replace("\n"," "))
