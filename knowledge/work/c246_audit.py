#!/usr/bin/env python3
"""(c4-narrow-246) Reverse-direction census, mirror of 244 census v2.
For each of the 7 (+Nera) cream-form entries carrying soap-format TTS
aliases, count ONLY poster strings that literally say 'soap' as a format
word and exactly match one of the entry's soap aliases (normalized).
Also: sibling check — does a soap-form sibling entry exist per scent key?
And (c4-narrow-247): TOBS soap/puck/refill strings routing to cream entries.
And (c4-narrow-248): TFS YOLO strings (all fields) for Tondere's 5."""
import json, re, glob, unicodedata, sqlite3, collections

def norm(s):
    s = unicodedata.normalize("NFKD", s or "")
    s = "".join(c for c in s if not unicodedata.combining(c))
    s = s.lower()
    s = re.sub(r"\[([^\]]*)\]\(https?://[^)]*\)", r"\1", s)
    s = re.sub(r"https?://\S+", "", s)
    s = re.sub(r"[^a-z0-9]+", " ", s)
    return re.sub(r"\s+", " ", s).strip()

def is_soap_alias(a):
    if re.search(r"product_type=soap\b", a):
        return True
    t = re.sub(r"\[|\]|\(https?://[^)]*\)", "", a).strip()
    if re.search(r"\b(shaving|shave)\s+soap\b", t, re.I):
        return True
    if re.search(r"-\s*soap\s*$", t, re.I):
        return True
    return False

def alias_text_says_soap(a):
    return "soap" in norm(a).split()

con = sqlite3.connect("/home/hatch/workspace/sotd/catalog/catalog.db")
TARGETS = [
    "unverified/soap/speick-men",
    "soap/catie-s-bubbles-revolution-luxury-cream",
    "soap/moon-soaps-amaretto-speciale-shaving-cream-6oz",
    "soap/moon-soaps-tobacco-flower-shaving-cream-6oz",
    "soap/london-oatcake-almond-cream",
    "soap/nuavia-pannacrema-verde",
    "soap/nuavia-pannacrema-rossa",
    "soap/nuavia-pannacrema-nera",
]
entries = {}
for eid in TARGETS:
    row = con.execute("SELECT data FROM entries WHERE id=?", (eid,)).fetchone()
    entries[eid] = json.loads(row[0]) if row else None

# sibling check: all soap-category entries sharing brand_group + scent key
FORMAT_WORDS = ["shaving soap","shave soap","soap","shaving cream","shave cream",
                "cream","crema da barba","crema","stick","puck","croap"]
def scent_key(product):
    if not product: return None
    s = product.lower().replace("&"," and ")
    for w in sorted(FORMAT_WORDS, key=len, reverse=True):
        s = s.replace(w, " ")
    s = re.sub(r"[^a-z0-9]+"," ",s)
    return re.sub(r"\s+"," ",s).strip() or None

allsoap = [json.loads(d) for _, d in con.execute("SELECT id, data FROM entries WHERE category='soap'").fetchall()]
print("== sibling check ==")
for eid in TARGETS:
    e = entries[eid]
    if not e: print(eid, "MISSING"); continue
    k = scent_key(e.get("product"))
    sibs = [(x["id"], x["status"], x.get("product")) for x in allsoap
            if (x.get("brand_group") or "") == (e.get("brand_group") or "") and scent_key(x.get("product")) == k]
    print(f"\n{eid} | {e.get('status')} | {e.get('product')} | scent_key={k!r}")
    print("   siblings:", sibs)
    sa = [a for a in e.get("aliases",[]) if is_soap_alias(a)]
    print("   soap aliases (%d):" % len(sa))
    for a in sa: print("     ", a[:150])

# literal-soap alias forms -> entry ids
alias_to_entry = {}
for eid in TARGETS:
    e = entries[eid]
    if not e: continue
    for a in e.get("aliases", []):
        if is_soap_alias(a) and alias_text_says_soap(a):
            alias_to_entry.setdefault(norm(a), []).append(eid)
print("\nliteral-soap alias forms:", len(alias_to_entry))
for k, v in alias_to_entry.items(): print("   ", repr(k), "->", v)

# TOBS entries (247): all verified/corroborated TOBS soap entries
tobs = [x for x in allsoap if (x.get("brand_group") or "").lower() in ("taylor of old bond street",) or (x.get("brand") or "").lower().startswith("taylor of old bond")]
print("\n== TOBS soap entries (%d) ==" % len(tobs))
for x in sorted(tobs, key=lambda x: x["id"]):
    print("  ", x["id"], "|", x["status"], "|", x.get("product"), "| aliases:", len(x.get("aliases",[])))

files = sorted(glob.glob("/home/hatch/workspace/sotd/sotd_20*_full.json"))
counts = collections.Counter()
examples = collections.defaultdict(list)
tobs_soap = collections.Counter()
tobs_examples = collections.defaultdict(list)
yolo = []
total = 0
for f in files:
    rows = json.load(open(f))
    total += len(rows)
    for r in rows:
        s = norm(r.get("soap") or "")
        if s and s in alias_to_entry:
            for eid in alias_to_entry[s]:
                counts[eid] += 1
                examples[eid].append((r.get("thread_date"), r.get("author"), r.get("soap")))
        # 247: TOBS soap/puck/refill strings in the soap field
        if s and ("taylor" in s or s.startswith("tobs")) and any(w in s.split() for w in ("soap","puck","refill")):
            tobs_soap[s] += 1
            tobs_examples[s].append((r.get("thread_date"), r.get("author"), r.get("soap")))
        # 248: YOLO strings anywhere in soap field
        if s and "yolo" in s.split():
            yolo.append((r.get("thread_date"), r.get("author"), r.get("soap"), r.get("aftershave") or ""))
print("\ndataset rows:", total)
print("\n== 246: entries with literal-'soap' poster strings ==")
out246 = {}
for eid, n in sorted(counts.items(), key=lambda kv: -kv[1]):
    print(f"\n{n:5d}  {eid}")
    for ex in examples[eid][:6]: print("      ", ex)
    out246[eid] = {"n": n, "examples": examples[eid][:10]}
for eid in TARGETS:
    if eid not in counts: print(f"\n    0  {eid}  (no literal-soap strings)")
print("\nentries with literal-soap matches:", len(counts), "of", len(TARGETS))

print("\n== 247: TOBS soap/puck/refill strings ==")
print("distinct strings:", len(tobs_soap), " total rows:", sum(tobs_soap.values()))
for s, n in sorted(tobs_soap.items(), key=lambda kv: -kv[1])[:30]:
    print(f"  {n:4d}  {s!r}  e.g. {tobs_examples[s][0]}")

print("\n== 248: YOLO soap-field strings ==")
print("rows:", len(yolo))
for y in yolo: print("  ", y)
json.dump({"246": out246,
           "247": {s: {"n": n, "examples": tobs_examples[s][:5]} for s, n in tobs_soap.items()},
           "248": yolo},
          open("/home/hatch/workspace/sotd/knowledge/work/c246_census.json","w"), indent=1)
print("\nsaved c246_census.json")
