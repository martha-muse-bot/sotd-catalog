#!/usr/bin/env python3
"""Follow-up: JSON titles, exact old-handle check, Van Gogh occurrences, description snippets."""
import json, re
def products_json(s):
    m = re.search(r'\{"products":\[', s)
    i = m.start(); depth = 0; j = i
    while j < len(s):
        c = s[j]
        if c == '{': depth += 1
        elif c == '}':
            depth -= 1
            if depth == 0: j += 1; break
        elif c == '"':
            j += 1
            while j < len(s) and s[j] != '"':
                if s[j] == '\\': j += 1
                j += 1
        j += 1
    return json.loads(s[i:j])["products"]
s = open("coll_ti_20250518.html", encoding="utf-8", errors="replace").read()
ps = products_json(s)
for p in ps:
    print(f"title={p.get('title')!r} handle={p.get('handle')!r} vendor={p.get('vendor')!r} variants={len(p.get('variants',[]))} created={p.get('created_at')} published={p.get('published_at')}")
    body = (p.get("body_html") or "")[:400].replace("\n", " ")
    print(f"    body: {body}")
print("\n--- exact old-handle check ---")
old = "titanium-color-engraving-brush-handle-only-handle"
print("exact handle in JSON handles:", old in [p.get("handle") for p in ps])
print("occurrences of old+'\"' in file:", len(re.findall(re.escape(old) + r'"', s)))
print("occurrences of old+'-1' in file:", len(re.findall(re.escape(old) + r'-1', s)))
print("occurrences of old followed by non-dash char:", len(re.findall(re.escape(old) + r'(?![-0-9a-z])', s)))
print("\n--- Van Gogh contexts ---")
for m in re.finditer(r"Van Gogh", s):
    print("  ...", repr(s[max(0,m.start()-120):m.start()+120].replace("\n"," ")))
print("\n--- '复制' (copy) contexts ---")
for m in re.finditer("复制", s):
    print("  ...", repr(s[max(0,m.start()-120):m.start()+120].replace("\n"," ")))
