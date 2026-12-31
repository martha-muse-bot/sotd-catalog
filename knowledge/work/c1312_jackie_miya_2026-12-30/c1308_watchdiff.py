import json
def load(p):
    try: return json.load(open(p))['products']
    except Exception as e: print("ERR", p, e); return []
new='/home/hatch/workspace/sotd/knowledge/work/c1308_manchuria_hl_2026-12-30/watches/'
base='/home/hatch/workspace/sotd/knowledge/work/c1306_aanchuria_starry_2026-12-30/watches/'
def summ(ps):
    return {p['handle']: (p['title'], sum(1 for v in p['variants'] if v['available']), len(p['variants']), sorted(set(v['price'] for v in p['variants'])), p.get('updated_at')) for p in ps}
for name, files in [
    ('B&M', ['bm_products.json']),
    ('CL', ['cl_products.json']),
    ('WWBW', ['wwbw_products.json']),
    ('Stirling', [f'st_p{i}.json' for i in (1,2,3,4)]),
    ('Urkunet', ['urkunet_products.json']),
    ('Arno', ['arno_products.json']),
]:
    cur=[]; old=[]
    for f in files: cur+=load(new+f)
    for f in files: old+=load(base+f) if name!='Urkunet' else load('/home/hatch/workspace/sotd/knowledge/work/c1306_aanchuria_starry_2026-12-30/urkunet_products.json')
    cs, os_=summ(cur), summ(old)
    print(f"== {name}: {len(old)} -> {len(cur)} products")
    added=sorted(set(cs)-set(os_)); removed=sorted(set(os_)-set(cs))
    changed=[h for h in set(cs)&set(os_) if cs[h][:4]!=os_[h][:4]]
    print("  added:", added[:10]); print("  removed:", removed[:10])
    for h in sorted(changed)[:25]: print("  CHANGED:", h, "| old:", os_[h][:4], "| new:", cs[h][:4])
    # updated_at bulk touch?
    uts=set(v[4] for v in cs.values()); print("  distinct updated_at:", len(uts), list(uts)[:2])
