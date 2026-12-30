import json, re
rows = json.load(open('sotd_2026_full.json'))
print('rows', len(rows), 'max', max(r.get('thread_date','') for r in rows))
FIELDS = ['razor','blade','soap','aftershave','fragrance','brush','other']
def scan(pat, label, fields=FIELDS):
    rx = re.compile(pat, re.I)
    hits = [r for r in rows if any(rx.search(str(r.get(f,''))) for f in fields)]
    print(f'--- {label}: {len(hits)} rows')
    for r in hits[-12:]:
        print(' ', r.get('thread_date'), r.get('author'), {f: r.get(f) for f in fields if r.get(f) and rx.search(str(r.get(f)))})
    return hits
scan(r'\bliguria\b', 'Liguria (any field)')
scan(r'\bpeffercorn\b', 'Peffercorn')
scan(r'\brejuvenation\b', 'Rejuvenation')
scan(r'ez1', 'EZ1')
scan(r'troycraft', 'TroyCraft')
scan(r'2023 hybrid|hybrid 2023', '2023 Hybrid')
scan(r'\btaiga\b|\bplume noire\b|\blimoeiro\b', 'Touque new scents')
scan(r'blue skys|enigma', 'RDC Blue Skys/Enigma')
scan(r'\bv32\b', 'Fanchurian v32')
scan(r'snippid', 'Snippid (any field)')
scan(r'\btrowell\b|\bst1\b', 'Trowell/ST1')
