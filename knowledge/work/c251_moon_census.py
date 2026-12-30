#!/usr/bin/env python3
"""(c4-narrow-251) Moon Soaps cream-string census.
Question: of the 50 'soap' strings routing to the two verified Moon Soaps
cream entries (Amaretto Speciale 46 + Tobacco Flower 4, per the 246 census),
how many are plain-text poster-typed 'soap' forms vs TTS-label forms
('[Moon Soaps - Amaretto Speciale - Soap]')?
Method: full-corpus soap-field census; classify each distinct string as
TTS (bracketed '[... - Soap]' collection-title form) or PLAIN (poster-typed).
Normalize with NFKD accent-strip + lowercase, never on json.dumps output.
"""
import json, glob, re, unicodedata
from collections import Counter, defaultdict

def norm(s):
    s = unicodedata.normalize('NFKD', s or '')
    s = ''.join(c for c in s if not unicodedata.combining(c))
    return s.lower().strip()

rows = []
for f in sorted(glob.glob('/home/hatch/workspace/sotd/sotd_*_full.json')):
    rows.extend(json.load(open(f)))
print("rows:", len(rows), "max thread_date:",
      max(r.get('thread_date') or '' for r in rows))

def is_tts(s):
    # TTS collection-title form: bracketed, hyphen-separated, ends with ' - Soap]'
    return s.strip().startswith('[') and 'soap]' in s.lower()

for scent, keys in [('Amaretto Speciale', ['amaretto']),
                    ('Tobacco Flower', ['tobacco flower', 'tobaccoflower'])]:
    hits = []  # (raw, author, date, field)
    for r in rows:
        soap = r.get('soap') or ''
        n = norm(soap)
        if 'moon' not in n:
            continue
        if not any(k in n for k in keys):
            continue
        hits.append((soap, r.get('author'), r.get('thread_date')))
    print(f"\n=== {scent}: {len(hits)} soap-field rows mentioning Moon + {scent} ===")
    by_str = Counter(h[0] for h in hits)
    tts_rows = plain_rows = 0
    tts_strs, plain_strs = Counter(), Counter()
    authors_tts, authors_plain = Counter(), Counter()
    years_tts, years_plain = Counter(), Counter()
    for s, cnt in by_str.items():
        # representative author/date for the string
        reps = [h for h in hits if h[0] == s]
        if is_tts(s):
            tts_rows += cnt; tts_strs[s] = cnt
            for _, a, d in reps: authors_tts[a] += 1; years_tts[(d or '')[:4]] += 1
        else:
            plain_rows += cnt; plain_strs[s] = cnt
            for _, a, d in reps: authors_plain[a] += 1; years_plain[(d or '')[:4]] += 1
    print(f"TTS-label 'soap' strings: {len(tts_strs)} distinct, {tts_rows} rows")
    for s, c in tts_strs.most_common():
        print(f"  {c}x {s!r}")
    print(f"PLAIN poster-typed strings (any form): {len(plain_strs)} distinct, {plain_rows} rows")
    for s, c in plain_strs.most_common():
        print(f"  {c}x {s!r}")
    # plain strings that actually contain the word 'soap'
    plain_soap = {s: c for s, c in plain_strs.items() if 'soap' in norm(s)}
    print(f"PLAIN strings containing 'soap': {len(plain_soap)} distinct, "
          f"{sum(plain_soap.values())} rows")
    for s, c in Counter(plain_soap).most_common():
        print(f"  {c}x {s!r}")
    print("  TTS authors:", dict(authors_tts))
    print("  PLAIN-'soap' authors:",
          dict(Counter(a for s, a, d in hits
                       if not is_tts(s) and 'soap' in norm(s) for _ in [0])))
    print("  TTS years:", dict(sorted(years_tts.items())))
    print("  PLAIN-'soap' years:",
          dict(sorted(Counter((d or '')[:4] for s, a, d in hits
                              if not is_tts(s) and 'soap' in norm(s)).items())))

# Also: all Moon Soaps soap-field rows with 'soap' in the string, any scent,
# to catch plain 'soap' forms that don't name the scent (e.g. 'moon soap')
print("\n=== All Moon soap-field rows containing 'soap' (any scent) ===")
allhits = []
for r in rows:
    soap = r.get('soap') or ''
    n = norm(soap)
    if 'moon' in n and 'soap' in n:
        allhits.append((soap, r.get('author'), r.get('thread_date')))
print("rows:", len(allhits))
by_str = Counter(h[0] for h in allhits)
for s, c in by_str.most_common():
    print(f"  {c}x {s!r}")
