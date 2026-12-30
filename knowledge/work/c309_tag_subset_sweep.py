import json, re
from collections import defaultdict

prods = []
for f in ['c309_wk_products_2026-11-22.json','c309_wk_products_2026-11-22_p2.json']:
    prods += json.load(open(f))['products']
print("total products:", len(prods))
# tag stats
no_tags = [p for p in prods if not p.get('tags')]
print("products with zero tags:", len(no_tags))
def tagset(p):
    return set(t.strip().lower() for t in p.get('tags', []) if t.strip())
def norm_text(p):
    return re.sub(r'\s+', ' ', re.sub(r'<[^>]+>', ' ', p.get('body_html') or '')).strip().lower()

# 1. strict-subset pairs (A tags strictly inside B tags, both non-empty, sizes differ)
subsets = []
for i, a in enumerate(prods):
    ta = tagset(a)
    if not ta: continue
    for j, b in enumerate(prods):
        if i == j: continue
        tb = tagset(b)
        if tb and ta < tb:
            subsets.append((a['handle'], len(ta), b['handle'], len(tb), sorted(ta)))
print("strict-subset pairs:", len(subsets))
# group: for each A, how many supersets
from collections import Counter
c = Counter(s[0] for s in subsets)
print("products whose tags are a strict subset of >=1 other product:", len(c))
for h, n in sorted(c.items(), key=lambda x: -x[1])[:40]:
    print(f"  {h}: subset of {n} products")
print()
# 2. exact-duplicate tag sets (same tags, different products)
by_tags = defaultdict(list)
for p in prods:
    t = frozenset(tagset(p))
    if t: by_tags[t].append(p['handle'])
dups = {k: v for k, v in by_tags.items() if len(v) > 1}
print("exact-duplicate tag sets:", len(dups))
for k, v in sorted(dups.items(), key=lambda x: -len(x[1]))[:20]:
    print("  tags:", sorted(k))
    print("    ", v)
print()
# 3. DFS 2021 cream case re-verified
def find(h):
    for p in prods:
        if p['handle'] == h: return p
for h in ['donkey-milk-shaving-soap-donkey-milk-shaving-cream', 'donkey-milk-shaving-cream-donkey-milk-shaving-cream']:
    pass
for p in prods:
    if 'donkey' in p['handle'] and ('cream' in p['handle'] or '2021' in p['title']):
        print("DFS:", p['handle'], '|', p['title'], '| tags:', sorted(tagset(p)))
# 4. body_html near-duplicates: same scent, soap vs cream
print()
print("=== body_html identical pairs (normalized) ===")
bodies = defaultdict(list)
for p in prods:
    b = norm_text(p)
    if len(b) > 200: bodies[b].append(p['handle'])
for b, hs in bodies.items():
    if len(hs) > 1:
        print("  ", hs, "| len", len(b))
