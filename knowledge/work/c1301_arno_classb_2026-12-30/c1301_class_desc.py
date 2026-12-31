import json, re, html
d = json.load(open('arno_products.json'))
for p in d['products']:
    if p['handle'] in ('class-b-4-finest-two-band-shaving-brush-knot',
                       'class-b-1-finest-two-band-shaving-brush-knot-的副本',
                       'class-a-5-finest-two-band-shaving-brush-knot',
                       'class-c-1-finest-two-band-shaving-brush-knot-的副本',
                       'class-a-1-finest-two-band-shaving-brush-knot-的副本'):
        txt = re.sub(r'<[^>]+>', ' ', p['body_html'])
        txt = html.unescape(txt)
        txt = re.sub(r'\s+', ' ', txt).strip()
        print(f"===== {p['title']} (created {p['created_at'][:10]}, published {p['published_at'][:10]}) =====")
        print(txt[:1500])
        print()
