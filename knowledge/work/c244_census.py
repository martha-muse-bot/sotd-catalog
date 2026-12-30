#!/usr/bin/env python3
"""(c4-narrow-244) Dataset census: do the cream aliases on soap-form entries
actually match real poster strings in the soap field? If yes, those cream
strings currently route to the soap entry (WK pattern); if zero, the alias
is inert TTS-label noise."""
import json, re, glob, unicodedata

def norm(s):
    s = unicodedata.normalize("NFKD", s or "")
    s = "".join(c for c in s if not unicodedata.combining(c))
    s = s.lower()
    s = re.sub(r"\[([^\]]*)\]\(https?://[^)]*\)", r"\1", s)  # markdown links -> text
    s = re.sub(r"https?://\S+", "", s)
    s = re.sub(r"[^a-z0-9]+", " ", s)
    return re.sub(r"\s+", " ", s).strip()

hits = json.load(open("/home/hatch/workspace/sotd/knowledge/work/c244_soap_cream_aliases.json"))

# Build normalized alias -> entry map (only the cream aliases themselves)
alias_to_entry = {}
for h in hits:
    for a in h["aliases"]:
        alias_to_entry.setdefault(norm(a), []).append(h["id"])
# Also include ALL cream aliases per entry (not just first 4 saved) — reload from DB
import sqlite3
con = sqlite3.connect("/home/hatch/workspace/sotd/catalog/catalog.db")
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
for h in hits:
    row = con.execute("SELECT data FROM entries WHERE id=?", (h["id"],)).fetchone()
    d = json.loads(row[0])
    for a in d.get("aliases", []):
        if is_cream_alias(a):
            alias_to_entry.setdefault(norm(a), []).append(h["id"])

print("distinct normalized cream-alias forms:", len(alias_to_entry))

# Load dataset soap fields
files = sorted(glob.glob("/home/hatch/workspace/sotd/sotd_20*_full.json"))
print("dataset files:", len(files))
counts = {}
examples = {}
total = 0
for f in files:
    rows = json.load(open(f))
    total += len(rows)
    for r in rows:
        s = norm(r.get("soap") or "")
        if not s:
            continue
        if s in alias_to_entry:
            for eid in alias_to_entry[s]:
                counts[eid] = counts.get(eid, 0) + 1
                examples.setdefault(eid, []).append((r.get("thread_date"), r.get("author"), r.get("soap")))
print("dataset rows:", total)
print("\n== soap-form entries whose cream aliases match REAL poster soap-field strings ==")
for eid, n in sorted(counts.items(), key=lambda kv: -kv[1]):
    print("\n%s | %d matching strings" % (eid, n))
    for ex in examples[eid][:4]:
        print("   ", ex)
print("\nentries with >=1 match:", len(counts), "of", len(hits))
json.dump({eid: {"n": n, "examples": examples[eid][:8]} for eid, n in counts.items()},
          open("/home/hatch/workspace/sotd/knowledge/work/c244_census.json", "w"), indent=1)
print("saved c244_census.json")
