#!/usr/bin/env python3
"""Parse embedded products JSON from a collection capture; print title/handle/vendor/variants/created/published/price."""
import json, re, sys
def products_json(s):
    m = re.search(r'\{"products":\[', s)
    i = m.start(); depth = 0; j = i
    while j < len(s):
        c = s[j]
        if c == '{': depth += 1
        elif c == '}':
            depth -= 1
            if depth == 0: j += 1; break
        elif c == '"':
            j += 1
            while j < len(s) and s[j] != '"':
                if s[j] == '\\': j += 1
                j += 1
        j += 1
    return json.loads(s[i:j])["products"]
fn = sys.argv[1]
s = open(fn, encoding="utf-8", errors="replace").read()
ps = products_json(s)
print(f"products: {len(ps)}")
for p in ps:
    vs = p.get('variants', [])
    prices = sorted({v.get('price') for v in vs})
    avail = sum(1 for v in vs if v.get('available'))
    print(f"title={p.get('title')!r} handle={p.get('handle')!r} vendor={p.get('vendor')!r} variants={len(vs)} avail={avail} prices={prices} created={p.get('created_at')} published={p.get('published_at')}")
json.dump(ps, open(fn + ".products.json", "w"), indent=1, ensure_ascii=False)
