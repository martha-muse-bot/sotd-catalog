#!/usr/bin/env python3
"""(888) segment-level census: same-segment scent+format strings, first uses."""
import json, glob, re
from collections import defaultdict

FILES = sorted(glob.glob("/home/hatch/workspace/sotd/sotd_20*_full.json"))
def norm(s):
    if isinstance(s, dict): s = json.dumps(s)
    elif not isinstance(s, str): s = str(s or "")
    return re.sub(r"[^a-z0-9]+", " ", s.lower()).strip()

def segments(v):
    return [seg.strip() for seg in (v or "").split("|")]

CASES = {
 "campania": ["campania"],
 "candy-cane": ["candy cane"],
 "evergreen-forest": ["evergreen forest"],
 "deep-blue-sea": ["deep blue sea"],
 "margaritas-in-the-arctic": ["margaritas in the arctic"],
 "sandpiper": ["sandpiper"],
 "christmas-eve": ["christmas eve"],
 "oro-valley": ["oro valley"],
 "sandalwood": ["sandalwood"],
}
# for each scent: first segment in soap field, first segment in aftershave field
# containing scent AND 'beard balm', first segment scent AND 'post shave balm'/'balm',
# first segment scent AND 'splash', first segment scent in fragrance field
first = {k: {"soap": None, "beardbalm": None, "psbalm": None, "splash": None,
             "fragrance": None, "anyprod": None} for k in CASES}
counts = {k: defaultdict(int) for k in CASES}
total = 0
for f in FILES:
    for r in json.load(open(f)):
        total += 1
        d = r.get("thread_date") or ""
        for scent, needles in CASES.items():
            def has(seg):
                ns = norm(seg)
                return any(n in ns for n in needles)
            def upd(key, seg):
                if first[scent][key] is None or d < first[scent][key][0]:
                    first[scent][key] = (d, r.get("author"), seg[:220])
            for seg in segments(r.get("soap")):
                if has(seg):
                    upd("soap", seg); upd("anyprod", seg)
            for seg in segments(r.get("aftershave")):
                if not has(seg): continue
                ns = norm(seg)
                upd("anyprod", seg)
                if "beard balm" in ns: upd("beardbalm", seg)
                elif "balm" in ns: upd("psbalm", seg)
                if "splash" in ns or "aftershave" in ns: upd("splash", seg)
            for seg in segments(r.get("fragrance")):
                if has(seg):
                    upd("fragrance", seg); upd("anyprod", seg)
            for seg in segments(r.get("preshave")):
                if has(seg): upd("anyprod", seg)
            counts[scent][d[:4]] += 0  # placeholder
print(f"corpus rows: {total}")
for scent in CASES:
    print(f"\n===== {scent}")
    for k, v in first[scent].items():
        print(f"  first {k}: {v}")
