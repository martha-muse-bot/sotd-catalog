import json, glob, re, sys

def load(pattern):
    prods = []
    for f in sorted(glob.glob(pattern)):
        with open(f) as fh:
            d = json.load(fh)
        prods.extend(d.get('products', []))
    return prods

dec29 = load('work/c1229_oumo_handles_2026-12-29/oumo_products_p*.json')
alt   = load('work/c1321_ming_prelaunch_2026-12-31/oumo_alt_p*.json')
print(f"Dec29 feed: {len(dec29)} products; alt feed: {len(alt)} products")

def show(prods, label, pat):
    hits = [p for p in prods if re.search(pat, p.get('title',''), re.I)]
    print(f"\n== {label}: {len(hits)} hits for /{pat}/ ==")
    for p in sorted(hits, key=lambda x: x.get('created_at','')):
        vs = p.get('variants', [])
        prices = sorted({v.get('price') for v in vs})
        avail = sum(1 for v in vs if v.get('available'))
        print(f"- {p.get('title')!r} | handle={p.get('handle')} | created={p.get('created_at')} published={p.get('published_at')} | variants={len(vs)} avail={avail} prices={prices} | tags={p.get('tags')}")

show(dec29, 'Dec29 feed', 'Ming')
show(dec29, 'Dec29 feed', 'Exceed')
show(alt, 'Alt feed', 'Ming')
show(alt, 'Alt feed', 'Exceed')
show(dec29, 'Dec29 feed', 'Suzhou')
show(alt, 'Alt feed', 'Suzhou')
