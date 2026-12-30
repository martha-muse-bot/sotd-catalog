#!/usr/bin/env python3
"""(c4-narrow-244) Census v2: count ONLY poster strings that literally say
'cream'/'crema' as a format word (not bare-name strings matched via a TTS
cream URL). For each of the 140 entries, also print its evidence URLs/shows
so the entry's own format (soap vs cream) can be judged."""
import json, re, glob, unicodedata, sqlite3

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

con = sqlite3.connect("/home/hatch/workspace/sotd/catalog/catalog.db")
hits = json.load(open("/home/hatch/workspace/sotd/knowledge/work/c244_soap_cream_aliases.json"))

# literal-cream alias forms -> entry ids
alias_to_entry = {}
entry_evidence = {}
for h in hits:
    row = con.execute("SELECT data FROM entries WHERE id=?", (h["id"],)).fetchone()
    d = json.loads(row[0])
    entry_evidence[h["id"]] = d.get("evidence", [])
    for a in d.get("aliases", []):
        if is_cream_alias(a) and alias_text_says_cream(a):
            alias_to_entry.setdefault(norm(a), []).append(h["id"])
print("literal-cream alias forms:", len(alias_to_entry))

files = sorted(glob.glob("/home/hatch/workspace/sotd/sotd_20*_full.json"))
counts = {}
examples = {}
total = 0
for f in files:
    rows = json.load(open(f))
    total += len(rows)
    for r in rows:
        s = norm(r.get("soap") or "")
        if s and s in alias_to_entry:
            for eid in alias_to_entry[s]:
                counts[eid] = counts.get(eid, 0) + 1
                examples.setdefault(eid, []).append((r.get("thread_date"), r.get("author"), r.get("soap")))
print("dataset rows:", total)
print("\n== entries with literal 'cream' poster strings ==")
out = {}
for eid, n in sorted(counts.items(), key=lambda kv: -kv[1]):
    ev = entry_evidence.get(eid, [])
    ev_txt = "; ".join((e.get("shows") or e.get("url") or "")[:90] for e in ev[:2])
    print(f"\n{n:5d}  {eid}\n      evidence: {ev_txt}")
    for ex in examples[eid][:3]:
        print("      ", ex)
    out[eid] = {"n": n, "evidence": ev, "examples": examples[eid][:8]}
print("\nentries with literal-cream matches:", len(counts), "of", len(hits))
json.dump(out, open("/home/hatch/workspace/sotd/knowledge/work/c244_census2.json", "w"), indent=1)
print("saved c244_census2.json")
