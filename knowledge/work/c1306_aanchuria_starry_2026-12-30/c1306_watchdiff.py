import json, glob
def load(p):
    try: return json.load(open(p))['products']
    except Exception as e: print("ERR", p, e); return []
base = '/home/hatch/workspace/sotd/knowledge/work/c1301_arno_classb_2026-12-30/watches/'
def summ(ps):
    return {p['handle']: (p['title'], sum(1 for v in p['variants'] if v['available']), len(p['variants']), sorted(set(v['price'] for v in p['variants']))) for p in ps}
for name, cur_files, base_files in [
    ('B&M', ['watches/bm_products.json'], [base+'bm_products.json']),
    ('CL', ['watches/cl_products.json'], [base+'cl_products.json']),
    ('WWBW', ['watches/wwbw_products.json'], [base+'wwbw_products.json']),
    ('Stirling', [f'watches/st_p{i}.json' for i in (1,2,3,4)], [base+f'st_p{i}.json' for i in (1,2,3,4)]),
]:
    cur = []
    for f in cur_files: cur += load(f)
    old = []
    for f in base_files: old += load(f)
    cs, os_ = summ(cur), summ(old)
    print(f"== {name}: {len(old)} -> {len(cur)} products")
    added = set(cs) - set(os_)
    removed = set(os_) - set(cs)
    changed = [h for h in set(cs) & set(os_) if cs[h] != os_[h]]
    print("  added:", sorted(added)[:10])
    print("  removed:", sorted(removed)[:10])
    for h in sorted(changed)[:20]:
        print("  CHANGED:", h, "| old:", os_[h], "| new:", cs[h])
