import json, subprocess, os
NEW_DIR = '/home/hatch/workspace/sotd/knowledge/work/c1212_sparrow_s1_census_2026-12-28/watches'
OLD_DIR = '/home/hatch/workspace/sotd/knowledge/work/c1223_bm_edt_reprice_2026-12-28/watches'
os.makedirs(NEW_DIR, exist_ok=True)
TARGETS = {
    'bm_products.json': 'https://barristerandmann.com/products.json?limit=250',
    'cl_products.json': 'https://chatillonlux.com/products.json?limit=250',
    'wwbw_products.json': 'https://wildwestbrushworks.com/products.json?limit=250',
    'st_p1.json': 'https://www.stirlingsoap.com/products.json?limit=250&page=1',
    'st_p2.json': 'https://www.stirlingsoap.com/products.json?limit=250&page=2',
    'st_p3.json': 'https://www.stirlingsoap.com/products.json?limit=250&page=3',
    'st_p4.json': 'https://www.stirlingsoap.com/products.json?limit=250&page=4',
}
HDRS = ['-A','Mozilla/5.0 (Windows NT 10.0; Win64; x64; rv:133.0) Gecko/20100101 Firefox/133.0',
        '-H','Referer: https://www.stirlingsoap.com/']
def fetch(url, out):
    for attempt in (1,2,3):
        tmp = out + '.tmp'
        r = subprocess.run(['curl','-s','--compressed','--max-time','60','-w','%{http_code}',*HDRS,url,'-o',tmp], capture_output=True, text=True)
        code = r.stdout.strip()
        try:
            d = json.load(open(tmp)); ok = 'products' in d
        except Exception: ok = False
        print(f'{os.path.basename(out)} attempt {attempt}: HTTP {code} json={ok} n={len(d.get("products",[])) if ok else "?"}')
        if code == '200' and ok:
            os.replace(tmp, out); return True
        try: os.remove(tmp)
        except FileNotFoundError: pass
    print(f'FAILED: {out}'); return False
for name, url in TARGETS.items():
    fetch(url, os.path.join(NEW_DIR, name))
