import json, glob, re, collections
rows=[]
for f in sorted(glob.glob('/home/hatch/workspace/sotd/sotd_20*_full.json')):
    rows.extend(json.load(open(f)))
def field(r,k):
    v=r.get(k); return v if isinstance(v,str) else ''

def show(title, filt, maxn=60):
    print(f'\n== {title} ==')
    hs=[r for r in rows if filt(r)]
    print(f'{len(hs)} rows')
    for r in sorted(hs, key=lambda r: field(r,'thread_date'))[:maxn]:
        print(f"{field(r,'thread_date')}  {r['author']:20s} | {field(r,'brush')!r} | notes: {re.sub(r'\\s+',' ',field(r,'notes'))[:150]}")

# UbaldJr any B17
show('UbaldJr all rows mentioning B17 anywhere', lambda r: r['author']=='UbaldJr' and ('b17' in field(r,'brush').lower() or 'b17' in field(r,'notes').lower()))
# BourbonInExile DG rows
show('BourbonInExile DG brush rows', lambda r: r['author']=='BourbonInExile' and ('declaration' in field(r,'brush').lower() or 'dg ' in field(r,'brush').lower() or re.search(r'\bB1[0-9]\b', field(r,'brush'))))
# wolfpackncsu1 DG rows
show('wolfpackncsu1 DG brush rows', lambda r: r['author']=='wolfpackncsu1' and ('declaration' in field(r,'brush').lower() or re.search(r'\bB1[0-9]\b', field(r,'brush'))))
# EldrormR DG rows 2024
show('EldrormR DG brush rows 2024', lambda r: r['author']=='EldrormR' and field(r,'thread_date')[:4]=='2024' and ('declaration' in field(r,'brush').lower() or re.search(r'\bB1[0-9]\b', field(r,'brush'))))
# souleater7173 DG rows 2024
show('souleater7173 DG brush rows 2024', lambda r: r['author']=='souleater7173' and field(r,'thread_date')[:4]=='2024' and ('declaration' in field(r,'brush').lower() or re.search(r'\bB1[0-9]\b', field(r,'brush'))))
# truck_nuts DG rows 2024
show('truck_nuts DG brush rows 2024', lambda r: r['author']=='truck_nuts' and field(r,'thread_date')[:4]=='2024' and ('declaration' in field(r,'brush').lower() or re.search(r'\bB1[0-9]\b', field(r,'brush'))))
# tsrblke: did he post B17 after May 6? and his DG rows 2024
show('tsrblke DG brush rows 2024', lambda r: r['author']=='tsrblke' and field(r,'thread_date')[:4]=='2024' and ('declaration' in field(r,'brush').lower() or re.search(r'\bB1[0-9]\b', field(r,'brush'))))
# "Scrooge" brush strings anywhere (DG)
show('"Scrooge" brush strings', lambda r: 'scrooge' in field(r,'brush').lower())
# "Magic Hour" brush strings
show('"Magic Hour" brush strings', lambda r: 'magic hour' in field(r,'brush').lower())
# "Vast(er)" B17 rows already known; check any other Vast(er) B-batch rows by other authors
show('"Vast(er)" brush strings with B17 or B-batch', lambda r: 'vast' in field(r,'brush').lower() and re.search(r'\bB1[0-9]\b', field(r,'brush')))
