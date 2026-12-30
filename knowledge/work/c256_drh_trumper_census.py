#!/usr/bin/env python3
"""(c4-narrow-256) '- Soap' suffix as an author-scoped loose-usage pattern.
Question: do posters type 'soap' for D.R. Harris / Geo. F. Trumper creams,
and is it author-scoped (a few repeat authors) or scattered? The lead calls
DRH/Trumper 'cream-only makers' -- the catalog shows that premise is wrong
(both sell parallel soap+cream for most scents), so the census is per-scent:
for scents where the catalog has a cream entry and NO soap entry, count
literal-'soap' poster strings; for scents where both exist, count the
soap-worded vs cream-worded split. Row-level counts only (no alias-list
double-count; cf. the 244/246 correction).
Method: full-corpus soap-field census; norm() = c244 (URL-strip, non-alnum
-> space, lowercase); token-level 'soap'/'cream' checks (never substring).
"""
import json, glob, re, unicodedata
from collections import Counter, defaultdict

def norm(s):
    s = unicodedata.normalize("NFKD", s or "")
    s = "".join(c for c in s if not unicodedata.combining(c))
    s = s.lower()
    s = re.sub(r"\[([^\]]*)\]\(https?://[^)]*\)", r"\1", s)
    s = re.sub(r"https?://\S+", "", s)
    s = re.sub(r"[^a-z0-9]+", " ", s)
    return re.sub(r"\s+", " ", s).strip()

rows = []
for f in sorted(glob.glob('/home/hatch/workspace/sotd/sotd_*_full.json')):
    rows.extend(json.load(open(f)))
print("rows:", len(rows), "max thread_date:",
      max(r.get('thread_date') or '' for r in rows))

def is_tts(s):
    return s.strip().startswith('[')

SCENTS = {
    # maker, scent, catalog soap entry?, catalog cream entry?
    'DRH Almond':      ('harris', 'almond', True, False),   # cream only as TTS alias on soap entry
    'DRH Arlington':   ('harris', 'arlington', True, False), # cream aliases folded on soap entry
    'DRH Lavender':    ('harris', 'lavender', True, True),  # separate entries
    'DRH Marlborough': ('harris', 'marlborough', True, False),
    'DRH Rose':        ('harris', 'rose', False, True),     # cream entry only
    'DRH Sandalwood':  ('harris', 'sandalwood', True, False),
    'DRH Twenty Nine': ('harris', 'twenty nine', True, False), # one entry, both aliases
    'DRH Windsor':     ('harris', 'windsor', True, False),
    'GFT Coconut':     ('trumper', 'coconut', False, True), # cream entry only
    'GFT Eucris':      ('trumper', 'eucris', True, True),   # separate entries
    'GFT Limes':       ('trumper', 'limes', False, True),   # cream entry only
    'GFT Rose':        ('trumper', 'rose', True, True),     # separate entries
    'GFT Sandalwood':  ('trumper', 'sandalwood', False, True), # cream entry only
    'GFT Spanish Leather': ('trumper', 'spanish leather', False, True),
    'GFT Violet':      ('trumper', 'violet', True, False),  # soap entry only
}

def scent_key(n):
    # 'twenty nine' may appear as '29'
    return n

hits = []  # (maker, scent, raw, normed, author, date)
for r in rows:
    soap = r.get('soap') or ''
    n = norm(soap)
    if not n:
        continue
    toks = set(n.split())
    if 'harris' in toks or 'trumper' in toks or 'trumpers' in toks:
        maker = 'harris' if 'harris' in toks else 'trumper'
        for label, (mk, sk, has_soap, has_cream) in SCENTS.items():
            if mk != maker:
                continue
            if sk == 'twenty nine':
                matched = ('twenty nine' in n) or (' 29 ' in f' {n} ') or n.endswith(' 29')
            else:
                matched = sk in n
            if matched:
                hits.append((label, soap, n, r.get('author'), r.get('thread_date')))
                break

print(f"\nDRH/Trumper soap-field rows: {len(hits)}")
by_scent = defaultdict(list)
for h in hits:
    by_scent[h[0]].append(h)

for label in SCENTS:
    hs = by_scent.get(label, [])
    mk, sk, has_soap, has_cream = SCENTS[label]
    soap_rows = [h for h in hs if 'soap' in h[2].split()]
    cream_rows = [h for h in hs if 'cream' in h[2].split() or 'crema' in h[2].split()]
    bare_rows = [h for h in hs if h not in soap_rows and h not in cream_rows]
    both = [h for h in hs if h in soap_rows and h in cream_rows]
    print(f"\n=== {label} (catalog soap={has_soap} cream={has_cream}): {len(hs)} rows ===")
    print(f"  'soap'-worded: {len(soap_rows)} | 'cream'-worded: {len(cream_rows)} | bare/neither: {len(bare_rows)} | both words: {len(both)}")
    if soap_rows:
        print("  'soap' authors:", dict(Counter(h[3] for h in soap_rows).most_common()))
        print("  'soap' years:", dict(sorted(Counter((h[4] or '')[:4] for h in soap_rows).items())))
        print("  'soap' strings:")
        for s, c in Counter(h[1] for h in soap_rows).most_common(15):
            print(f"    {c}x {s!r}")
        print("  'soap' TTS vs plain:", sum(1 for h in soap_rows if is_tts(h[1])), "TTS /",
              sum(1 for h in soap_rows if not is_tts(h[1])), "plain")
    if cream_rows:
        print("  'cream' authors:", dict(Counter(h[3] for h in cream_rows).most_common(8)))

# Cross-maker author scope: authors using 'soap' for a cream-only scent
# (DRH Rose / GFT Coconut, Limes, Sandalwood, Spanish Leather) -- do they
# also use 'soap' for Moon Soaps creams (251 plain-'soap' author set)?
moon_plain = {'adoreyou','ahjoyc2','jlcl119','EmuEducator','pencilneckgeekster',
 'Ali4451','sgrdddy','Specialist-Quiet-833','sudslinger_','pencilneckco','Lyak',
 'SamIAmShepard','Priusaurus','Absenth','jwoods23','throwa-waaaay','worbx',
 'chronnoisseur42O','unitedstatesghost','USCryptocyber','KerblimeySkal',
 'EldrormR','intertextonics','ValhallaRecon','HuginMuninGlaux','socialkittielynx',
 'drichlin','teeraymcfly','johnnyxcupcake','snoo-ting','plathrop01',
 'wyze0ne','squarish_woodworking','whosgotthepudding','sahenders','BatmanBrady'}
cream_only = ['DRH Rose', 'GFT Coconut', 'GFT Limes', 'GFT Sandalwood', 'GFT Spanish Leather']
co_soap_authors = set()
for label in cream_only:
    for h in by_scent.get(label, []):
        if 'soap' in h[2].split():
            co_soap_authors.add(h[3])
print("\n=== Cream-only scents: 'soap'-worded authors ===")
print("authors:", sorted(co_soap_authors))
print("overlap with Moon Soaps plain-'soap' author set:",
      sorted(co_soap_authors & moon_plain))

# Also: all DRH/Trumper 'soap'-worded authors vs all 'cream'-worded authors
# (do the same authors use both words for the same scent = loose usage?)
print("\n=== Per-scent author overlap: same author uses BOTH 'soap' and 'cream' ===")
for label in SCENTS:
    hs = by_scent.get(label, [])
    sa = {h[3] for h in hs if 'soap' in h[2].split()}
    ca = {h[3] for h in hs if 'cream' in h[2].split() or 'crema' in h[2].split()}
    print(f"  {label}: soap-authors={len(sa)} cream-authors={len(ca)} both={sorted(sa & ca)}")
