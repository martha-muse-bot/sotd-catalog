import subprocess, json, os
UA = 'Mozilla/5.0 (X11; Linux x86_64; rv:128.0) Gecko/20100101 Firefox/128.0'
TARGETS = {
 'bm_products.json': 'https://barristerandmann.com/products.json?limit=250',
 'cl_products.json': 'https://chatillonlux.com/products.json?limit=250',
 'wwbw_products.json': 'https://wildwestbrushworks.com/products.json?limit=250',
 'urkunet_products.json': 'https://urkunetrazor.com/products.json?limit=250',
 'arno_products.json': 'https://arnoshavingbrush.com/products.json?limit=250',
}
for out, url in TARGETS.items():
    r = subprocess.run(['curl','-sS','--compressed','-A',UA,'-o',f'watches/{out}','-w','%{http_code} %{size_download}',url],
                       capture_output=True, text=True, timeout=90)
    print(out, r.stdout.strip(), (r.stderr or '')[:120])
for i in (1,2,3,4):
    url = f'https://stirlingsoap.com/products.json?limit=250&page={i}'
    r = subprocess.run(['curl','-sS','--compressed','-A',UA,'-o',f'watches/st_p{i}.json','-w','%{http_code} %{size_download}',url],
                       capture_output=True, text=True, timeout=90)
    print(f'st_p{i}.json', r.stdout.strip(), (r.stderr or '')[:120])
