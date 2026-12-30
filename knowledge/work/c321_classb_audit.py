#!/usr/bin/env python3
"""(c4-narrow-321) Re-audit the 244 Class B remainder per maker.
For each remaining Class B entry: count literal-'cream' poster strings
(deduped alias counting per the 251 method note), list authors/years/
sample strings, and also catch raw soap-field strings naming the
brand/scent + 'cream' that match NO alias (to catch the WSP Olympus 27
discrepancy: census2 says 0, the 244 audit note says 27)."""
import json, re, glob, unicodedata, sqlite3
from collections import Counter

def norm(s):
    s = unicodedata.normalize("NFKD", s or "")
    s = "".join(c for c in s if not unicodedata.combining(c))
    s = s.lower()
    s = re.sub(r"\[([^\]]*)\]\(https?://[^)]*\)", r"\1", s)
    s = re.sub(r"https?://\S+", "", s)
    s = re.sub(r"[^a-z0-9]+", " ", s)
    return re.sub(r"\s+", " ", s).strip()

def is_cream_alias(a):
    if re.search(r"product_type=cream\b", a):
        return True
    t = re.sub(r"\[|\]|\(https?://[^)]*\)", "", a).strip()
    if re.search(r"\b(shaving|shave)\s+cream\b", t, re.I):
        return True
    if re.search(r"-\s*cream\s*$", t, re.I):
        return True
    if re.search(r"\bcrema da barba\b", t, re.I):
        return True
    return False

def alias_text_says_cream(a):
    t = norm(a)
    return ("cream" in t.split()) or ("crema" in t.split())

TARGETS = {
    "soap/palmolive-classic-shaving-stick": ["palmolive", "classic"],
    "soap/maurer-and-wirtz-tabac-original": ["tabac", "original"],
    "soap/sir-irisch-moos-sir-irisch-moos": ["irisch", "moos"],
    "soap/nivea-sensitive-post-shave-balm": ["nivea", "sensitive"],
    "soap/barbasol-1919-after-shave-balm": ["barbasol", "1919"],
    "soap/the-art-of-shaving-lavender-after-shave-balm": ["art", "shaving", "lavender"],
    "soap/wet-shaving-products-olympus": ["olympus"],
    "soap/proraso-shaving-soap-in-a-bowl-sensitive-skin-5-2-oz-150-ml": ["proraso", "sensitive"],
    "soap/musgo-real-classic-scent": ["musgo", "real"],
    "soap/crabtree-evelyn-west-indian-lime": ["crabtree", "west", "indian", "lime"],
    "soap/lider-classic-aftershave-lotion": ["lider", "classic"],
}
SIBLINGS = ["soap/palmolive-classic", "soap/nivea-men-sensitive-cream",
            "soap/barbasol-1919-classic-shaving-cream"]

con = sqlite3.connect("/home/hatch/workspace/sotd/catalog/catalog.db")

def entry_data(eid):
    row = con.execute("SELECT data FROM entries WHERE id=?", (eid,)).fetchone()
    if not row:
        return None
    return json.loads(row[0])

# Build deduped alias map for target entries only
alias_to_entry = {}
for eid in TARGETS:
    d = entry_data(eid)
    if not d:
        print("MISSING ENTRY:", eid)
        continue
    for a in d.get("aliases", []):
        if is_cream_alias(a) and alias_text_says_cream(a):
            alias_to_entry.setdefault(norm(a), set()).add(eid)

print("literal-cream alias forms for targets:", len(alias_to_entry))

files = sorted(glob.glob("/home/hatch/workspace/sotd/sotd_20*_full.json"))
rows_total = 0
matched = {eid: [] for eid in TARGETS}   # exact alias matches
rawcream = {eid: [] for eid in TARGETS}  # brand+scent tokens + 'cream', no alias match
for f in files:
    rows = json.load(open(f))
    rows_total += len(rows)
    for r in rows:
        s = norm(r.get("soap") or "")
        if not s:
            continue
        if s in alias_to_entry:
            for eid in alias_to_entry[s]:
                matched[eid].append((r.get("thread_date"), r.get("author"), r.get("soap")))
        elif "cream" in s.split() or "crema" in s.split():
            toks = set(s.split())
            for eid, keys in TARGETS.items():
                if all(k in toks for k in keys):
                    rawcream[eid].append((r.get("thread_date"), r.get("author"), r.get("soap")))

print("dataset rows:", rows_total)
out = {}
for eid in TARGETS:
    m = matched[eid]
    rc = rawcream[eid]
    authors = Counter(a for _, a, _ in m)
    years = Counter((d or "")[:4] for d, _, _ in m)
    print(f"\n== {eid} ==")
    print(f"  alias-matched literal-cream rows: {len(m)}  authors: {len(authors)}  years: {dict(sorted(years.items()))}")
    for ex in m[:6]:
        print("   ", ex)
    if rc:
        print(f"  raw brand+cream strings NOT alias-matched: {len(rc)}")
        for ex in rc[:10]:
            print("    RAW", ex)
    d = entry_data(eid)
    ev = (d or {}).get("evidence", [])
    print("  evidence:", "; ".join((e.get("shows") or e.get("url") or "")[:110] for e in ev[:3]))
    out[eid] = {"matched": m, "rawcream": rc}

print("\n== sibling entries (do they exist, what is their evidence?) ==")
for eid in SIBLINGS:
    d = entry_data(eid)
    if not d:
        print(" ", eid, "-> MISSING")
        continue
    print(" ", eid, "status:", d.get("status"), "brand:", d.get("brand"), "product:", d.get("product"))
    for e in d.get("evidence", [])[:3]:
        print("    ev:", (e.get("type") or ""), (e.get("shows") or e.get("url") or "")[:150])

json.dump({k: {"matched": v["matched"], "rawcream": v["rawcream"]} for k, v in out.items()},
          open("/home/hatch/workspace/sotd/knowledge/work/c321_classb_audit_out.json", "w"), indent=1)
print("\nsaved c321_classb_audit_out.json")
