#!/usr/bin/env python3
"""(c4-narrow-341) The Eucris subset-rev trap: do other maker-URL-linked
Trumper cream strings route to the wrong sibling entry?
Part A: every soap-field row carrying a trumpers.com URL + its routing.
Part B: every soap-field row naming a Trumper cream scent that routes to a
different scent's geo-f-trumper-*-shaving-cream entry (general trap check).
"""
import json, glob, re

FIELDS = ['razor','blade','brush','soap','preshave','aftershave','fragrance','bowl','other']
SCENTS = ['gft','eucris','almond','violet','violets','coconut','rose','spanish leather',
          'sandalwood','limes','west indian limes','wellington','marlborough','curzon',
          'astor','ajaccio','lavender','santal','oud','extract of limes']
CREAM_ENTRY = re.compile(r'soap/geo-f-trumper-([a-z-]+)-shaving-cream$')

def scent_in(s):
    s2 = s.lower()
    hits = [sc for sc in SCENTS if sc in s2]
    # 'violets' contains 'violet'; prefer longest
    hits.sort(key=len, reverse=True)
    return hits[0] if hits else None

def entry_scent(eid):
    m = CREAM_ENTRY.match(eid or '')
    return m.group(1).replace('-', ' ') if m else None

rows = []
for f in sorted(glob.glob('/home/hatch/workspace/sotd/sotd_20*_full.json')):
    rows.extend(json.load(open(f)))
matched = {}
for f in sorted(glob.glob('/home/hatch/workspace/sotd/matched_20*.json')):
    for r in json.load(open(f)):
        matched[(r.get('thread_id'), r.get('author'), r.get('thread_date'), r.get('soap'))] = r
print("corpus rows:", len(rows), "matched rows:", len(matched))

# Part A: trumpers.com URLs in soap field
print("\n=== PART A: trumpers.com URLs in soap field ===")
n_url = 0
for r in rows:
    soap = str(r.get('soap') or '')
    if 'trumpers.com' not in soap.lower():
        continue
    n_url += 1
    m = matched.get((r.get('thread_id'), r.get('author'), r.get('thread_date'), r.get('soap')))
    sm = (m or {}).get('matches', {}).get('soap', {}) if m else {}
    urls = re.findall(r'https?://[^\s\)\]]+', soap)
    print(f"{r.get('thread_date')} {r.get('author')}: {soap[:160]}")
    print(f"    urls={urls} -> soap match: {sm.get('id')} [{sm.get('method')}/{sm.get('tier')}]")
print("total soap-field trumpers.com rows:", n_url)

# Part B: general trap — Trumper cream strings routing to a sibling scent
print("\n=== PART B: Trumper cream strings routing to a DIFFERENT scent's cream entry ===")
bad = []
checked = 0
for r in rows:
    soap = str(r.get('soap') or '')
    if 'trumper' not in soap.lower():
        continue
    m = matched.get((r.get('thread_id'), r.get('author'), r.get('thread_date'), r.get('soap')))
    if not m:
        continue
    sm = m.get('matches', {}).get('soap', {}) or {}
    eid = sm.get('id') or ''
    if 'geo-f-trumper' not in eid or 'shaving-cream' not in eid:
        continue
    checked += 1
    es = entry_scent(eid)
    ss = scent_in(soap)
    if ss and es and ss != es:
        # 'coconut' string vs 'coconut oil' entry is the SAME product —
        # mismatch only when neither scent token contains the other.
        if ss in es or es in ss:
            continue
        if not (ss in ('violets','violet') and es in ('violet','violets')) and not (ss=='west indian limes' and es=='limes'):
            bad.append((r, soap, eid, sm.get('method'), ss, es))
print("Trumper rows routing to a geo-f-trumper-*-shaving-cream entry:", checked)
print("MISMATCHED (string scent != entry scent):", len(bad))
for r, soap, eid, method, ss, es in bad:
    print(f"{r.get('thread_date')} {r.get('author')}: string scent={ss!r} -> {eid} [{method}]")
    print(f"    {soap[:200]}")

# Part B2: any verified geo-f-trumper soap entry (cream OR hard soap) with a
# differing string scent — plus GFT-named strings routing anywhere verified.
print("\n=== PART B2: Trumper strings routing to ANY verified geo-f-trumper soap entry, scent differs ===")
bad2 = []
gft_verified = []
for r in rows:
    soap = str(r.get('soap') or '')
    if 'trumper' not in soap.lower():
        continue
    m = matched.get((r.get('thread_id'), r.get('author'), r.get('thread_date'), r.get('soap')))
    if not m:
        continue
    sm = m.get('matches', {}).get('soap', {}) or {}
    eid = sm.get('id') or ''
    if not eid.startswith('soap/geo-f-trumper-'):
        continue
    ss = scent_in(soap)
    if ss == 'gft':
        gft_verified.append((r, soap, eid, sm.get('method')))
    # entry scent token: strip prefix/suffix
    es2 = eid[len('soap/geo-f-trumper-'):]
    es2 = re.sub(r'-(shaving-cream|shaving-soap|soap)$', '', es2).replace('-', ' ')
    if ss and es2 and ss != es2 and ss not in es2 and es2 not in ss:
        if not (ss in ('violets','violet') and es2 in ('violet','violets')) and not (ss=='west indian limes' and es2=='limes'):
            bad2.append((r, soap, eid, sm.get('method'), ss, es2))
print("MISMATCHED (any verified Trumper soap entry):", len(bad2))
for r, soap, eid, method, ss, es in bad2:
    print(f"{r.get('thread_date')} {r.get('author')}: string scent={ss!r} -> {eid} [{method}]")
    print(f"    {soap[:200]}")
print("GFT-named strings routing to a VERIFIED entry:", len(gft_verified))
for r, soap, eid, method in gft_verified:
    print(f"{r.get('thread_date')} {r.get('author')}: -> {eid} [{method}] | {soap[:160]}")

# Part C: trumpers.com URLs in ANY field (context)
print("\n=== PART C: trumpers.com URLs by field (all years) ===")
from collections import Counter
c = Counter()
for r in rows:
    for f in FIELDS:
        if 'trumpers.com' in str(r.get(f) or '').lower():
            c[f] += 1
print(dict(c))
