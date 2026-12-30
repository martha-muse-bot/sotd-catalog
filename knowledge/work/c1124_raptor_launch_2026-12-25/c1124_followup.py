#!/usr/bin/env python3
"""(1124) follow-up: full notes for key rows + won/PIF language near Raptor."""
import json, glob, re

rows = []
for path in sorted(glob.glob('/home/hatch/workspace/sotd/sotd_20*_full.json')):
    with open(path) as f:
        rows.extend(json.load(f))

def sval(v):
    if v is None:
        return ''
    if isinstance(v, str):
        return v
    return json.dumps(v, ensure_ascii=False)

# Full Dec 31 2024 Priusaurus row
for r in rows:
    if r['author'] == 'Priusaurus' and r['thread_date'] == '2024-12-31':
        print("== FULL ROW 2024-12-31 Priusaurus ==")
        print(json.dumps(r, indent=1, ensure_ascii=False))

# Priusaurus Dec 2024 posts mentioning raptor anywhere
print("\n== Priusaurus Dec 2024 rows with 'raptor' anywhere ==")
for r in rows:
    if r['author'] == 'Priusaurus' and r['thread_date'].startswith('2024-12'):
        blob = ' '.join(sval(r.get(f)) for f in r)
        if 'raptor' in blob.lower():
            print(f"  {r['thread_date']} brush={r.get('brush')!r}")

# Notes-field 'raptor' + won/pif/giveaway/prize
rx = re.compile(r'raptor', re.I)
rx2 = re.compile(r'won|pif|giveaway|prize|gifted|loan', re.I)
print("\n== notes-field Raptor + won/PIF/giveaway/prize/gifted/loan ==")
for r in rows:
    n = sval(r.get('notes'))
    if rx.search(n) and rx2.search(n):
        print(f"  {r['thread_date']} {r['author']} brush={r.get('brush')!r}")
        print(f"    notes: {n[:400]!r}")

# anchovie7468 first Raptor rows: full notes of Feb 1 2025
print("\n== anchovie7468 2025-02-01 full notes ==")
for r in rows:
    if r['author'] == 'anchovie7468' and r['thread_date'] == '2025-02-01':
        print(json.dumps(r, indent=1, ensure_ascii=False))

# tsrblke Aftermath first row full notes (2025-05-14)
print("\n== tsrblke 2025-05-14 full notes ==")
for r in rows:
    if r['author'] == 'tsrblke' and r['thread_date'] == '2025-05-14':
        print(json.dumps(r, indent=1, ensure_ascii=False))
