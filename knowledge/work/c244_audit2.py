#!/usr/bin/env python3
"""(c4-narrow-244) Bulk-harvest audit beyond WK, v2 — against live catalog.db.
WK pattern (243): a verified SOAP entry carries CREAM-format aliases
(TTS product_type=cream, or alias text naming a cream) for a scent the
maker sells in BOTH soap and cream formats.
Method: group soap-category entries by (brand_group, scent key) after
stripping format words; report groups where a soap-form entry carries
cream aliases, and whether a cream-form sibling entry exists."""
import sqlite3, json, re, collections

con = sqlite3.connect("/home/hatch/workspace/sotd/catalog/catalog.db")
rows = con.execute("SELECT id, data FROM entries WHERE category='soap'").fetchall()
print("soap entries in DB:", len(rows))
entries = []
for eid, data in rows:
    d = json.loads(data)
    entries.append(d)

FORMAT_WORDS = ["shaving soap", "shave soap", "soap", "shaving cream", "shave cream",
                "cream", "crema da barba", "crema", "stick", "puck", "croap"]
def scent_key(product):
    if not product:
        return None
    s = product.lower()
    s = s.replace("&", " and ")
    for w in sorted(FORMAT_WORDS, key=len, reverse=True):
        s = s.replace(w, " ")
    s = re.sub(r"[^a-z0-9]+", " ", s)
    s = re.sub(r"\s+", " ", s).strip()
    # drop size/weight tokens
    s = re.sub(r"\b(4oz|4 oz|6oz|150g|150 ml|100ml|200ml|60ml)\b", "", s).strip()
    return s or None

def is_cream_alias(a):
    if re.search(r"product_type=cream\b", a):
        return True
    # alias text naming a cream as format: ends with '- Cream', 'Shaving Cream', etc.
    t = re.sub(r"\[|\]|\(https?://[^)]*\)", "", a).strip()
    if re.search(r"\b(shaving|shave)\s+cream\b", t, re.I):
        return True
    if re.search(r"-\s*cream\s*$", t, re.I):
        return True
    if re.search(r"\bcrema da barba\b", t, re.I):
        return True
    return False

def is_cream_entry(e):
    p = (e.get("product") or "").lower()
    if "cream" in p or "crema" in p:
        return True
    return False

groups = collections.defaultdict(list)
for e in entries:
    k = scent_key(e.get("product"))
    if k:
        groups[(e.get("brand_group") or "", k)].append(e)

print("\n== parallel-format groups (soap-form entry carrying cream aliases) ==")
hits = []
for (bg, sk), es in sorted(groups.items()):
    for e in es:
        if e.get("status") not in ("verified", "corroborated"):
            continue
        if is_cream_entry(e):
            continue
        cas = [a for a in e.get("aliases", []) if is_cream_alias(a)]
        if cas:
            sibs = [(x["id"], x["status"], x.get("product"), is_cream_entry(x)) for x in es]
            cream_sib = any(s[3] for s in sibs)
            hits.append((e["id"], e["status"], e.get("brand"), e.get("product"),
                         len(cas), cream_sib, cas[:4], sibs))
            print("\n%s | %s | %s | cream_aliases=%d | cream_sibling=%s" % (
                e["id"], e["status"], e.get("product"), len(cas), cream_sib))
            for a in cas[:6]:
                print("    ALIAS:", a[:160])
            print("    SIBLINGS:", sibs)

print("\n== summary: %d verified/corroborated soap-form entries carry cream aliases ==" % len(hits))
print("with cream sibling:", sum(1 for h in hits if h[5]))
print("without cream sibling (cream entry owed / alias hygiene):", sum(1 for h in hits if not h[5]))

# Also: cream-form entries whose aliases contain soap-format strings (reverse direction)
print("\n== reverse: cream-form entries carrying soap-format aliases ==")
rev = 0
for e in entries:
    if e.get("status") not in ("verified", "corroborated"):
        continue
    if not is_cream_entry(e):
        continue
    soap_aliases = [a for a in e.get("aliases", [])
                    if re.search(r"product_type=soap\b", a)
                    and "soap_vegan" not in a and "soap_le" not in a]
    if soap_aliases:
        rev += 1
        print(" %s | %s | soap-aliases=%d" % (e["id"], e.get("product"), len(soap_aliases)))
        for a in soap_aliases[:3]:
            print("    ALIAS:", a[:160])
print("reverse hits:", rev)

json.dump([{"id": h[0], "status": h[1], "brand": h[2], "product": h[3],
            "n_cream_aliases": h[4], "cream_sibling": h[5], "aliases": h[6]}
           for h in hits],
          open("/home/hatch/workspace/sotd/knowledge/work/c244_soap_cream_aliases.json", "w"), indent=1)
print("\nsaved c244_soap_cream_aliases.json")
