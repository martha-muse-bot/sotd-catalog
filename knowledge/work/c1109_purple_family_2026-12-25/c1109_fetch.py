import json, urllib.request, os
UA={'User-Agent':'Mozilla/5.0 (X11; Linux x86_64; rv:128.0) Gecko/20100101 Firefox/128.0','Accept':'application/json'}
def get(url, dest=None):
    req=urllib.request.Request(url, headers=UA)
    with urllib.request.urlopen(req, timeout=60) as r:
        data=r.read()
    if dest:
        open(dest,'wb').write(data)
    return data
# fresh WWBW feed
d=json.loads(get('https://wildwestbrushworks.com/products.json?limit=250'))
json.dump(d, open('watches/wwbw_products.json','w'), indent=1)
print('wwbw products:', len(d['products']))
for p in d['products']:
    t=p['title'].lower()
    if 'amethyst' in t:
        print('---', p['title'], '|', p['handle'], '| created', p.get('created_at'), '| published', p.get('published_at'))
        for v in p.get('variants',[]):
            print('   variant:', v.get('title'), v.get('price'), 'avail', v.get('available'))
        print('   body:', (p.get('body_html') or '')[:400].replace('\n',' '))
        for i,img in enumerate(p.get('images',[])):
            print('   img',i, img.get('src'))
