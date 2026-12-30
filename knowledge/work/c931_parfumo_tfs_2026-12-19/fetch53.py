import re, subprocess, html, time, os
slugs=[l.strip().split('Tcheon_Fung_Sing/')[1] for l in open('all_slugs.txt') if l.strip()]
UA="Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0 Safari/537.36"
os.makedirs('pages', exist_ok=True)
out=[]
for s in slugs:
    url=f"https://www.parfumo.com/Perfumes/Tcheon_Fung_Sing/{s}"
    fn=f"pages/{s}.html"
    if not os.path.exists(fn):
        subprocess.run(['curl','-s','-A',UA,url,'-o',fn])
        time.sleep(0.4)
    h=open(fn, errors='ignore').read()
    # strip tags to text
    t=re.sub(r'<script.*?</script>','',h,flags=re.S)
    t=re.sub(r'<style.*?</style>','',t,flags=re.S)
    t=re.sub(r'<[^>]+>',' ',t)
    t=html.unescape(re.sub(r'\s+',' ',t))
    # first perfume sentence
    m=re.search(r'A (limited-edition )?perfume by Tcheon Fung Sing for (men|women|women and men)[^.]*\.', t)
    sent=m.group(0) if m else 'NO-SENTENCE'
    # concentration words anywhere
    concs=sorted(set(re.findall(r'Eau de Parfum|Eau de Toilette|Eau de Cologne|Acqua di Colonia|Dopobarba|Aftershave|After Shave|Extrait de Parfum', t, flags=re.I)))
    # bottle image url
    im=re.search(r'https://media\.parfumo\.com/perfumes/[^"\s]+_1200\.jpg', h)
    out.append((s, sent, concs, im.group(0) if im else ''))
for s,sent,concs,im in out:
    print(f"### {s}\n  SENT: {sent}\n  CONC-WORDS: {concs}\n  IMG: {im}")
