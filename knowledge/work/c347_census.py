#!/usr/bin/env python3
"""c347: census of brand-less numeric-label catalog entries.
- For each of the 44 entries (label = bare number/fraction, brand null):
  pull attestation examples and resolve the RAW dataset field string.
- Count matched_*.json rows whose field match id is one of the 44.
Output: knowledge/work/c347_numeric_clusters_2026-11-23.txt
"""
import sqlite3, json, glob, re, collections

SOTD = {}
def load_year(y):
    if y in SOTD: return SOTD[y]
    with open(f'sotd_{y}_full.json') as fh:
        data = json.load(fh)
    rows = data if isinstance(data, list) else data.get('rows', [])
    idx = {}
    for r in rows:
        idx.setdefault((r.get('thread_id'), r.get('author')), []).append(r)
    SOTD[y] = idx
    return idx

con = sqlite3.connect('catalog/catalog.db')
cur = con.cursor()
cur.execute("SELECT id, category, status, data FROM entries")
targets = []
for id_, cat, st, data in cur.fetchall():
    d = json.loads(data) if data else {}
    lbl = str(d.get('label') or '').strip()
    if re.fullmatch(r'\d+([.,/x\-]\d+)?', lbl) and not d.get('brand'):
        att = d.get('attestation') or {}
        targets.append((id_, cat, st, lbl, att))

print(f"brand-less numeric-label entries: {len(targets)}")
FIELD = {'soap':'soap','aftershave':'aftershave','blade':'blade','razor':'razor',
         'fragrance':'fragrance','brush':'brush'}
raw = {}
for id_, cat, st, lbl, att in sorted(targets):
    exs = (att.get('examples') or [])[:3]
    strs = []
    for ex in exs:
        y = (ex.get('thread_date') or '')[:4]
        if not y: continue
        idx = load_year(y)
        for r in idx.get((ex.get('thread_id'), ex.get('author')), []):
            v = r.get(FIELD.get(cat, cat))
            strs.append(f"{ex.get('thread_date')} {ex.get('author')}: {v!r}")
    raw[id_] = strs
    print(f"\n{id_} [{cat}/{st}] label={lbl!r} uses={att.get('uses')} authors={att.get('distinct_authors')} years={att.get('years')}")
    for s in strs: print(f"   raw: {s}")
    if not strs: print("   raw: NOT FOUND")

# Matched-file routing census
ids = set(t[0] for t in targets)
counts = collections.Counter()
examples = collections.defaultdict(list)
for f in sorted(glob.glob('matched_*.json')):
    if 'llm' in f: continue
    with open(f) as fh:
        data = json.load(fh)
    rows = data if isinstance(data, list) else data.get('rows', [])
    for r in rows:
        m = r.get('matches') or {}
        for field, mm in m.items():
            if not isinstance(mm, dict): continue
            mid = mm.get('id') or mm.get('brush_id')
            if mid in ids:
                counts[(field, mid)] += 1
                if len(examples[(field, mid)]) < 2:
                    examples[(field, mid)].append((r.get('thread_date'), r.get('author'), r.get(field)))
print("\n=== matched-file rows routing TO a brand-less numeric entry ===")
tot = 0
for (field, mid), n in sorted(counts.items(), key=lambda kv: -kv[1]):
    tot += n
    print(f"{n:4d}  {field:11s} -> {mid}")
    for e in examples[(field, mid)]: print(f"        e.g. {e}")
print("TOTAL rows routing to a numeric cluster:", tot)

print("\ndone")
