import json, re, html
# --- Cerberus blog post from atom ---
atom=open('carry_says_atom.xml').read()
entries=re.findall(r'<entry>(.*?)</entry>', atom, re.S)
for e in entries:
    t=re.search(r'<title[^>]*>(.*?)</title>', e, re.S)
    title=html.unescape(re.sub(r'\s+',' ',t.group(1)).strip()) if t else '?'
    if 'Cerberus' in title:
        pub=re.search(r'<published>(.*?)</published>', e).group(1)
        upd=re.search(r'<updated>(.*?)</updated>', e).group(1)
        link=re.search(r'<link[^>]*href="([^"]+)"', e).group(1)
        content=re.search(r'<content[^>]*>(.*?)</content>', e, re.S)
        txt=html.unescape(re.sub('<[^>]+>',' ',content.group(1))) if content else ''
        txt=' '.join(txt.split())
        print(f"TITLE: {title}\nPUBLISHED: {pub}\nUPDATED: {upd}\nLINK: {link}\nLEN: {len(txt)} chars")
        print("CONTENT:\n"+txt)
        open('c1248_cerberus_blog.txt','w').write(f"TITLE: {title}\nPUBLISHED: {pub}\nUPDATED: {upd}\nLINK: {link}\n\n{txt}\n")
# --- M-8 / T-9 handles ---
prods={}
for pg in (1,2,3):
    d=json.load(open(f'oumo_products_p{pg}.json'))
    for p in d.get('products',[]): prods[p['handle']]=p
for h,p in sorted(prods.items()):
    if 'm-8' in h.lower() or 't-9' in h.lower() or 'M-8' in p['title'] or 'T-9' in p['title']:
        print(f"HANDLE {h!r} | {p['title']!r}")
