#!/usr/bin/env python3
"""(1125) follow-up: classify false positives; Priusaurus's own notes for any I.S.T./Bronto gloss;
bare-ISS non-brokenjaw rows; brokenjaw622's 12th ISS row."""
import json, glob, re, collections

FIELDS = ['razor', 'blade', 'brush', 'soap', 'preshave', 'aftershave', 'fragrance', 'bowl', 'notes', 'other']
rows = []
for path in sorted(glob.glob('/home/hatch/workspace/sotd/sotd_20*_full.json')):
    rows.extend(json.load(open(path)))

def sval(v):
    if v is None: return ''
    return v if isinstance(v, str) else json.dumps(v, ensure_ascii=False)

print("== 2018 steelersroc86 soap-field 'I.S.T. Special' hits ==")
for r in rows:
    if r['author']=='steelersroc86' and r['thread_date'].startswith('2018-12-1'):
        print(r['thread_date'], 'soap=', repr(r.get('soap')), 'brush=', repr(r.get('brush')))

print("\n== bare ISS, non-brokenjaw622 rows ==")
for r in rows:
    if re.search(r'\biss\b', sval(r.get('notes'))+sval(r.get('fragrance'))+sval(r.get('other')), re.I) and r['author']!='brokenjaw622':
        print(r['thread_date'], r['author'], 'frag=', repr(r.get('fragrance')), 'notes=', repr(sval(r.get('notes'))[:160]))

print("\n== brokenjaw622 12th bare-ISS row (not ISS Special) ==")
for r in rows:
    if r['author']=='brokenjaw622' and re.search(r'\biss\b', sval(r.get('notes'))+sval(r.get('brush')), re.I):
        if 'ISS Special' not in sval(r.get('brush')):
            print(r['thread_date'], 'brush=', repr(r.get('brush')), 'notes=', repr(sval(r.get('notes'))[:300]))

print("\n== Priusaurus's own rows, notes mentioning test/tester/bronto/ist/special ==")
for r in rows:
    if r['author']=='Priusaurus' and re.search(r'test|bronto|\bi\.?s\.?t\.?\b|special', sval(r.get('notes')), re.I):
        print(r['thread_date'], 'brush=', repr(r.get('brush')), 'notes=', repr(sval(r.get('notes'))[:400]))

print("\n== any row (any author) with 'bronto' anywhere ==")
n=0
for r in rows:
    for f in FIELDS:
        if 'bronto' in sval(r.get(f)).lower():
            n+=1
            print(r['thread_date'], r['author'], f, repr(sval(r.get(f))[:200]))
            break
print("total bronto rows:", n)

print("\n== brokenjaw622 rows mentioning Priusaurus/Rad Dino in notes (ISS gloss hunt) ==")
for r in rows:
    if r['author']=='brokenjaw622' and re.search(r'priusaurus|rad dino|iss', sval(r.get('notes')), re.I):
        print(r['thread_date'], 'notes=', repr(sval(r.get('notes'))[:500]))
