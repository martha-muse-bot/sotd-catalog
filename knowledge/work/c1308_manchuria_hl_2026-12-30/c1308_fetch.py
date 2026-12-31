import subprocess, json, sys, os
UA={'User-Agent':'Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120 Safari/537.36'}
def fetch(url, out):
    r=subprocess.run(['curl','-sS','--max-time','60','-A',UA['User-Agent'],url,'-o',out,'-w','%{http_code} %{size_download}'],capture_output=True,text=True)
    code=r.stdout.strip()
    print(url,'->',code, r.stderr.strip()[:120])
    return code
os.makedirs('watches',exist_ok=True)
fetch('https://barristerandmann.com/products.json?limit=250','watches/bm_products.json')
fetch('https://chatillonlux.com/products.json?limit=250','watches/cl_products.json')
fetch('https://wildwestbrushworks.com/products.json?limit=250','watches/wwbw_products.json')
for i in (1,2,3,4):
    fetch(f'https://stirlingsoap.com/products.json?limit=250&page={i}',f'watches/st_p{i}.json')
fetch('https://urkunetrazor.com/products.json?limit=250','watches/urkunet_products.json')
fetch('https://arnoshavingbrush.com/products.json?limit=250','watches/arno_products.json')
fetch('https://oumo.com/products.json?limit=250&page=1','watches/oumo_p1.json')
