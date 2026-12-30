import json, re
prods = []
for f in ['c309_wk_products_2026-11-22.json','c309_wk_products_2026-11-22_p2.json']:
    prods += json.load(open(f))['products']
def tagset(p):
    return set(t.strip().lower() for t in p.get('tags', []) if t.strip())
def line_of(p):
    for t in tagset(p):
        if t.startswith('line:'): return t[5:]
    return None
# DFS 2021 cream + soap handles
for p in prods:
    if '2021' in p['title'] or 'donkey' in p['handle'].lower():
        print("DFS:", p['handle'], '|', p['title'], '| line:', line_of(p), '| tags:', sorted(tagset(p)))
print()
# cross-line strict subsets: A tags ⊂ B tags, line(A) != line(B), both lines present
cross = []
for a in prods:
    ta = tagset(a); la = line_of(a)
    if not ta or not la: continue
    for b in prods:
        if a is b: continue
        tb = tagset(b); lb = line_of(b)
        if tb and la != lb and ta < tb:
            cross.append((a['handle'], la, len(ta), b['handle'], lb, len(tb), sorted(ta - set())))
print("cross-line strict-subset pairs:", len(cross))
for c in cross:
    print("  A:", c[0], f"[{c[1]}] {c[2]} tags  ⊂  B:", c[3], f"[{c[4]}] {c[5]} tags")
    print("     A tags:", c[6])
print()
# cross-line EXACT duplicate tag sets with different lines
from collections import defaultdict
by_tags = defaultdict(list)
for p in prods:
    t = frozenset(tagset(p))
    if t: by_tags[t].append((p['handle'], line_of(p)))
print("cross-line exact-duplicate tag sets:")
for k, v in by_tags.items():
    lines = {l for _, l in v}
    if len(v) > 1 and len(lines) > 1:
        print("  tags:", sorted(k))
        print("   ", v)
# products with a line tag but tags that include a DIFFERENT line's note-profile?
# Also: soaps vs creams of same line — do cream tags ever differ from soap tags within a line?
print()
print("=== same-line soap vs cream tag comparison ===")
by_line = defaultdict(list)
for p in prods:
    l = line_of(p)
    if l: by_line[l].append(p)
for l, ps in sorted(by_line.items()):
    soaps = [p for p in ps if 'soap' in p['handle']]
    creams = [p for p in ps if 'cream' in p['handle']]
    if soaps and creams:
        st = tagset(soaps[0]); ct = tagset(creams[0])
        flag = "SAME" if st == ct else ("cream⊂soap" if ct < st else ("soap⊂cream" if st < ct else "DIFFER"))
        print(f"  {l}: {flag} soap={sorted(st)} cream={sorted(ct)}")
