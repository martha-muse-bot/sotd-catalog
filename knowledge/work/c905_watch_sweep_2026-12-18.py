"""Run 2026-12-18 ~11:06 CST — new-pull (Dec 17) watch sweep.
Watches: (757)/(758) Stirling BF2026 nine scents; (776)/(777) Touque and
Toucan; (754) TroyCraft; (755) 2023 Hybrid; (785) EZ1; (874) EZ1 PLUS+;
(795) RDC Blue Skys/Enigma; (797) SBS zero-row virtues; (871) Anjali
singletons + Tiger Bright; (878) Trowell ST1; (899) Raptor 24mm rows;
(900) BrontoBoar/Black Boarty; (901) whiskyey Raptor Wolflaration.
Method: full-corpus census (sotd_2016-2026_full.json), per-field counts
(soap/aftershave/fragrance/brush), new rows = thread_date 2026-12-17.
"""
import json, re, glob, collections

allrows = []
for f in sorted(glob.glob('/home/hatch/workspace/sotd/sotd_20*_full.json')):
    allrows.extend(json.load(open(f)))
print('corpus rows:', len(allrows), 'max thread_date:',
      max(r.get('thread_date', '') for r in allrows))
newrows = [r for r in allrows if (r.get('thread_date') or '') >= '2026-12-17']
print('new-pull rows (>=2026-12-17):', len(newrows))

FIELDS = ['razor', 'blade', 'brush', 'soap', 'preshave', 'aftershave',
          'fragrance', 'bowl', 'notes', 'other']

def census(term, pat, fields, label=None):
    label = label or term
    hits = {}
    for fld in fields:
        hs = [r for r in allrows if pat.search(str(r.get(fld) or ''))]
        if hs:
            hits[fld] = hs
    total = sum(len(v) for v in hits.values())
    authors = sorted(set(r.get('author', '') for v in hits.values() for r in v))
    newh = [r for v in hits.values() for r in v
            if (r.get('thread_date') or '') >= '2026-12-17']
    print(f"--- {label}: total {total} rows / {len(authors)} authors; "
          f"new-pull {len(newh)}")
    for fld, hs in hits.items():
        ds = sorted(r.get('thread_date', '') for r in hs)
        print(f"    {fld}: {len(hs)} rows, {ds[0]} -> {ds[-1]}, "
              f"authors {collections.Counter(r.get('author','') for r in hs).most_common(4)}")
    for r in newh:
        print(f"    NEW {r.get('thread_date')} {r.get('author')}: "
              f"soap={r.get('soap')} | as={r.get('aftershave')} | "
              f"fr={r.get('fragrance')} | brush={r.get('brush')}")
    return hits

# --- (757)/(758) Stirling BF2026 nine scents (soap/as/fragrance fields) ---
print('\n== (757)/(758) Stirling BF2026 ==')
for scent in ['brutish', 'senescence', 'verbena', 'mellon', 'yue',
              'goron spice', 'liguria', 'peffercorn', 'rejuvenation']:
    pat = re.compile(re.escape(scent), re.I)
    census(scent, pat, ['soap', 'aftershave', 'fragrance', 'notes'])
# Liguria false-positive check: show all Liguria rows' soap strings
lig = [r for r in allrows if re.search(r'liguria', (r.get('soap') or '') + ' ' +
                                       (r.get('aftershave') or '') + ' ' +
                                       (r.get('fragrance') or ''), re.I)]
print('Liguria product-field rows:', len(lig))
for r in lig[:30]:
    print('  LIG:', r.get('thread_date'), r.get('author'), '|',
          r.get('soap'), '|', r.get('aftershave'), '|', r.get('fragrance'))

# --- (776)/(777) Touque and Toucan (Touque-qualified: same field must name Touque) ---
print('\n== (776)/(777) Touque and Toucan ==')
for scent in ['caprificus', 'meridian', 'taiga', 'plume noire', 'limoeiro']:
    pat = re.compile(re.escape(scent), re.I)
    for fld in ['soap', 'aftershave', 'fragrance']:
        hs = [r for r in allrows if pat.search(str(r.get(fld) or ''))
              and 'touque' in str(r.get(fld) or '').lower()]
        if hs:
            ds = sorted(r.get('thread_date', '') for r in hs)
            print(f"  Touque {scent} [{fld}]: {len(hs)} rows, "
                  f"{ds[0]} -> {ds[-1]}, authors "
                  f"{collections.Counter(r.get('author','') for r in hs).most_common(4)}")
            for r in hs:
                print(f"      {r.get('thread_date')} {r.get('author')}: {str(r.get(fld))[:120]}")
        else:
            print(f"  Touque {scent} [{fld}]: 0 rows")
# Brule strict: brule/brule with accent, not brulee
brule = [r for r in allrows if re.search(r'br[uû]l[eé]\b', str(r.get('soap') or '') + ' ' + str(r.get('aftershave') or ''), re.I)
         and 'brulee' not in (str(r.get('soap') or '') + str(r.get('aftershave') or '')).lower()]
print(f"  Brule (strict, excl. brulee): {len(brule)} rows")
for r in brule[:15]:
    print(f"      {r.get('thread_date')} {r.get('author')}: soap={r.get('soap')} | as={r.get('aftershave')}")
# Peffercorn 2023 notes row
pf = [r for r in allrows if re.search(r'peffercorn', str(r.get('notes') or ''), re.I)]
for r in pf:
    print('  PEFFERCORN notes row:', r.get('thread_date'), r.get('author'), '|',
          str(r.get('notes'))[:300].replace('\n', ' '))

# --- (754) TroyCraft / (755) 2023 Hybrid ---
print('\n== (754)/(755) ==')
census('troycraft', re.compile(r'troycraft', re.I), ['brush', 'notes', 'other'])
census('2023 hybrid', re.compile(r'2023 hybrid', re.I), FIELDS)

# --- (785) EZ1 / (874) EZ1 PLUS+ ---
print('\n== (785)/(874) EZ1 ==')
census('ez1', re.compile(r'\bez1\b', re.I), ['razor', 'notes'])
census('ez1 plus', re.compile(r'ez1 plus', re.I), FIELDS)

# --- (795) RDC Blue Skys / Enigma ---
print('\n== (795) RDC Blue Skys/Enigma ==')
census('blue skys', re.compile(r'blue skys', re.I), ['brush', 'notes'])
census('enigma (RDC ctx)', re.compile(r'enigma', re.I), ['brush', 'notes'])

# --- (797) SBS zero-row virtues (brush field) ---
print('\n== (797) SBS virtues ==')
for v in ['connection', 'compassion', 'patience', 'serenity', 'gratitude',
          'empathy', 'authenticity']:
    pat = re.compile(r'\b' + v + r'\b', re.I)
    bhits = [r for r in allrows if pat.search(str(r.get('brush') or ''))
             and 'summer break' in ((r.get('brush') or '') + ' ' +
                                     (r.get('notes') or '')).lower()]
    print(f"  SBS {v}: brush-field {len(bhits)} rows; "
          f"authors {sorted(set(r.get('author','') for r in bhits))}")
    for r in bhits:
        print(f"      {r.get('thread_date')} {r.get('author')}: "
              f"{(r.get('brush') or '')[:110]}")

# --- (871) Anjali ---
print('\n== (871) Anjali ==')
for scent in ['tiger bright', 'iconic island', 'chai chai chai',
              'flame of the forest', 'under the mango tree']:
    census('anjali ' + scent, re.compile(re.escape(scent), re.I),
           ['fragrance', 'notes'])

# --- (878) Trowell ST1 ---
print('\n== (878) ST1 ==')
st1 = [r for r in allrows if re.search(r'\bst1\b', str(r.get('razor') or ''), re.I)]
print('ST1 razor-field rows:', len(st1))
for r in st1:
    print('  ST1:', r.get('thread_date'), r.get('author'), '|', r.get('razor'))

# --- (899) Raptor 24mm rows ---
print('\n== (899) Raptor 24mm ==')
rr = [r for r in allrows if re.search(r'raptor', str(r.get('brush') or ''), re.I)
      and re.search(r'24mm', str(r.get('brush') or ''))]
print('Raptor 24mm brush rows:', len(rr))
for r in rr:
    print('  ', r.get('thread_date'), r.get('author'), '|',
          (r.get('brush') or '')[:140])

# --- (900) BrontoBoar / Black Boarty non-Priusaurus ---
print('\n== (900) BrontoBoar/Black Boarty ==')
for name, pat in [('brontoboar', re.compile(r'brontoboar', re.I)),
                  ('black boarty', re.compile(r'black boarty', re.I))]:
    hs = [r for r in allrows if pat.search(str(r.get('brush') or ''))]
    others = [r for r in hs if r.get('author') != 'Priusaurus']
    print(f"  {name}: {len(hs)} rows, non-Priusaurus: {len(others)}")
    for r in others:
        print('   ', r.get('thread_date'), r.get('author'), '|',
              (r.get('brush') or '')[:120])

# --- (901) whiskyey Raptor Wolflaration ---
print('\n== (901) ==')
w = [r for r in allrows if re.search(r'wolflaration', str(r.get('brush') or ''), re.I)]
print('wolflaration rows:', len(w))
for r in w:
    print('  ', r.get('thread_date'), r.get('author'), '|',
          (r.get('brush') or '')[:140])
