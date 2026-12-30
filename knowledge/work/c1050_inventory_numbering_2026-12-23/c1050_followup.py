#!/usr/bin/env python3
"""(1050) follow-up: proper TFS 75th/80th aftershave checks + oddball
leading-digit brush strings, with authors and notes for context."""
import json, glob, re, collections

rows = []
for f in sorted(glob.glob("/home/hatch/workspace/sotd/sotd_20*_full.json")):
    rows.extend(json.load(open(f)))

def show(title, filt, fields=("brush", "aftershave", "notes")):
    hits = [r for r in rows if filt(r)]
    print(f"\n--- {title}: {len(hits)} rows ---")
    for r in sorted(hits, key=lambda x: x.get("thread_date") or ""):
        print(f"  {r.get('thread_date')} {r.get('author')}")
        for k in fields:
            v = r.get(k)
            if v:
                print(f"    {k}: {str(v)[:300]!r}")

# Proper TFS checks: aftershave field must name TFS and the anniversary
show("TFS 80th aftershave (TFS + 80th/80 anniversario/80 aniversario)",
     lambda r: re.search(r"tfs", r.get("aftershave") or "", re.I)
     and re.search(r"80(th| anniversario| aniversario)?", r.get("aftershave") or "", re.I)
     and re.search(r"80", r.get("aftershave") or ""))
show("TFS 75th aftershave (TFS + 75th/75 anniversario)",
     lambda r: re.search(r"tfs", r.get("aftershave") or "", re.I)
     and re.search(r"75(th| anniversario| aniversario)?", r.get("aftershave") or "", re.I)
     and re.search(r"75", r.get("aftershave") or ""))

show("4Tune Woodworks brush strings",
     lambda r: re.search(r"4tune", r.get("brush") or "", re.I))
show("'1 | Semogue 620'",
     lambda r: "1 | Semogue" in (r.get("brush") or ""))
show("'2nd Batch Broosh Doglaration'",
     lambda r: "Doglaration" in (r.get("brush") or ""))
show("'1st release vie long epsilon'",
     lambda r: "1st release" in (r.get("brush") or "").lower())
show("'Envy Shave Broom'",
     lambda r: "Envy Shave Broom" in (r.get("brush") or ""))
show("'2XL Satin Butterscotch - Paladin'",
     lambda r: "2XL" in (r.get("brush") or ""))
show("'011842 Premium'",
     lambda r: "011842" in (r.get("brush") or ""))
show("'15 Year Old Hands'",
     lambda r: "15 Year Old Hands" in (r.get("brush") or ""))
show("'24 Maggard Timberwolf'",
     lambda r: "24 Maggard" in (r.get("brush") or ""))
show("'30mmTuxedo Synth'",
     lambda r: "30mmTuxedo" in (r.get("brush") or ""))
show("'28ish mm Envy'",
     lambda r: "28ish" in (r.get("brush") or ""))
show("'10065 omega boar'",
     lambda r: "10065" in (r.get("brush") or ""))
