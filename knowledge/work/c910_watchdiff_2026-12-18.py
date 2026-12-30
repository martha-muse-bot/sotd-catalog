import json, sys
def load(p):
    with open(p) as f: return json.load(f)
def avail(p):
    d = load(p)
    prods = d.get('products', d if isinstance(d, list) else [])
    out = {}
    for pr in prods:
        vs = pr.get('variants', [])
        out[pr.get('handle', pr.get('title'))] = (pr.get('title'), any(v.get('available') for v in vs), pr.get('variants',[{}])[0].get('price') if vs else None)
    return out
def diff(old, new, name):
    o, n = avail(old), avail(new)
    flips = []
    for h in sorted(set(o) | set(n)):
        if h not in o: flips.append(('NEW', h, n[h]))
        elif h not in n: flips.append(('GONE', h, o[h]))
        elif o[h][1] != n[h][1]: flips.append(('FLIP', h, o[h], '->', n[h]))
    print(f"== {name}: old {len(o)} products / {sum(1 for v in o.values() if v[1])} avail; new {len(n)} / {sum(1 for v in n.values() if v[1])} avail; {len(flips)} changes")
    for f in flips: print('  ', f)
if __name__ == '__main__':
    diff(sys.argv[1], sys.argv[2], sys.argv[3])
