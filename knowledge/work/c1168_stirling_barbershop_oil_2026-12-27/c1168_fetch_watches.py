import json, subprocess, sys, os
OLD_DIR = '/home/hatch/workspace/sotd/knowledge/work/c1181_tfs_511_2026-12-27/watches'
NEW_DIR = '/home/hatch/workspace/sotd/knowledge/work/c1168_stirling_barbershop_oil_2026-12-27/watches'
TARGETS = {
    'bm_products.json': 'https://barristerandmann.com/products.json?limit=250',
    'cl_products.json': 'https://chatillonlux.com/products.json?limit=250',
    'wwbw_products.json': 'https://wildwestbrushworks.com/products.json?limit=250',
    'st_p1.json': 'https://stirlingsoap.com/products.json?limit=250&page=1',
}
def fetch(url, out):
    for attempt in (1,2,3):
        tmp = out + '.tmp'
        r = subprocess.run(['curl','-s','--max-time','60','-w','%{http_code}',url,'-o',tmp],
                           capture_output=True, text=True)
        code = r.stdout.strip()
        try:
            d = json.load(open(tmp))
            ok = 'products' in d
        except Exception:
            ok = False
        print(f'{os.path.basename(out)} attempt {attempt}: HTTP {code} json={ok}')
        if code == '200' and ok:
            os.replace(tmp, out)
            return True
        try: os.remove(tmp)
        except FileNotFoundError: pass
    print(f'FAILED: {out}')
    return False
for name, url in TARGETS.items():
    fetch(url, os.path.join(NEW_DIR, name))
