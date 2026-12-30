#!/usr/bin/env python3
"""(c4-narrow-251) — verify the 246 '50' against the exact 246 method,
then split TTS-label vs plain poster-typed 'soap' forms.
Reproduces c246_audit.py's norm/is_soap_alias/alias_to_entry exactly,
including its duplicate-list behaviour, to explain the 46.
"""
import json, re, glob, unicodedata, sqlite3
from collections import Counter, defaultdict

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
TARGETS = ["soap/moon-soaps-amaretto-speciale-shaving-cream-6oz",
           "soap/moon-soaps-tobacco-flower-shaving-cream-6oz"]
entries = {}
for eid in TARGETS:
    row = con.execute("SELECT data FROM entries WHERE id=?", (eid,)).fetchone()
    entries[eid] = json.loads(row[0])

alias_to_entry = {}
alias_form_raw = defaultdict(list)  # normalized key -> raw alias strings
for eid in TARGETS:
    for a in entries[eid].get("aliases", []):
        if is_soap_alias(a) and alias_text_says_soap(a):
            alias_to_entry.setdefault(norm(a), []).append(eid)
            alias_form_raw[norm(a)].append(a)

print("normalized literal-'soap' keys (with duplicate-list lengths):")
for k, v in alias_to_entry.items():
    print(f"  {k!r} -> {v}   raw aliases: {alias_form_raw[k]}")

rows = []
for f in sorted(glob.glob("/home/hatch/workspace/sotd/sotd_20*_full.json")):
    rows.extend(json.load(open(f)))
print("rows:", len(rows))

# exact 246 counting (with the duplicate-list bug)
bug_counts = Counter()
true_counts = Counter()
examples = defaultdict(list)
for r in rows:
    s = norm(r.get("soap") or "")
    if s and s in alias_to_entry:
        for eid in alias_to_entry[s]:
            bug_counts[eid] += 1
        true_counts[alias_to_entry[s][0]] += 1
        examples[alias_to_entry[s][0]].append((r.get("thread_date"), r.get("author"), r.get("soap")))
print("\n246-method counts (buggy, double-counts duplicated keys):", dict(bug_counts))
print("CORRECTED counts (one per row):", dict(true_counts))

# Split TTS vs plain on the RAW string: TTS = bracketed markdown link to trythatsoap
def is_tts_raw(s):
    return s.strip().startswith('[') and 'trythatsoap.com' in s

for eid in TARGETS:
    ex = examples[eid]
    tts = [e for e in ex if is_tts_raw(e[2])]
    plain = [e for e in ex if not is_tts_raw(e[2])]
    print(f"\n=== {eid} ===")
    print(f"  total literal-'soap' rows: {len(ex)}  (TTS {len(tts)} / plain {len(plain)})")
    print("  TTS rows by string:")
    for s, c in Counter(e[2] for e in tts).most_common():
        print(f"    {c}x {s!r}")
    print("  PLAIN rows by string:")
    for s, c in Counter(e[2] for e in plain).most_common():
        print(f"    {c}x {s!r}")
    print("  TTS authors:", dict(Counter(e[1] for e in tts)))
    print("  PLAIN authors:", dict(Counter(e[1] for e in plain)))
    print("  TTS years:", dict(sorted(Counter((e[0] or '')[:4] for e in tts).items())))
    print("  PLAIN years:", dict(sorted(Counter((e[0] or '')[:4] for e in plain).items())))
    # exact duplicate rows (same date+author+raw string)
    dup = [k for k, c in Counter((e[0], e[1], e[2]) for e in ex).items() if c > 1]
    print("  exact-duplicate (date,author,string) groups:", dup)

# Any other plain 'soap' strings for these scents NOT matching an alias?
print("\n=== Plain poster-typed 'soap' strings for these scents NOT on the entries ===")
for scent_keys in (['amaretto'], ['tobacco flower']):
    for r in rows:
        s = r.get('soap') or ''
        n = norm(s)
        if 'moon' in n and any(k in n for k in scent_keys) and 'soap' in n.split() \
           and n not in alias_to_entry:
            print(f"  {scent_keys}: {s!r} ({r.get('thread_date')}, {r.get('author')})")
