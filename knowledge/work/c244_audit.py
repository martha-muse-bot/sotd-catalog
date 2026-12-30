#!/usr/bin/env python3
"""(c4-narrow-244) Bulk-harvest audit beyond WK: find soap-category entries
whose aliases/attestation evidence are actually CREAM strings (the
2026-10-20 bulk-harvest mis-harvest pattern found on WK Dulci Tobacco /
Peach Karma, 2026-11-19 21:06 run). Also flag TTS-markdown aliases whose
product_type is not soap, and scent-name 'cream' false positives."""
import json, re, collections

D = "/home/hatch/workspace/sotd/catalog/catalog_merged/soap.json"
d = json.load(open(D))
entries = d["entries"]

# 1. Aliases containing 'cream' (case-insensitive)
cream_alias_hits = []
for e in entries:
    for a in e.get("aliases", []):
        if "cream" in a.lower():
            cream_alias_hits.append((e["id"], e["status"], e["brand"], e["product"], a))
print("== soap entries with a 'cream' alias: %d ==" % len(cream_alias_hits))
by_brand = collections.Counter(h[2] for h in cream_alias_hits)
print("brands:", dict(by_brand.most_common(40)))
print("statuses:", dict(collections.Counter(h[1] for h in cream_alias_hits)))

# 2. TTS-markdown aliases with a non-soap product_type
tts_other = []
tts_soap = 0
for e in entries:
    for a in e.get("aliases", []):
        m = re.search(r"trythatsoap\.com/collection/\d+/\?product_type=([a-z_]+)", a)
        if m:
            if m.group(1) == "soap":
                tts_soap += 1
            else:
                tts_other.append((e["id"], e["status"], e["brand"], e["product"], m.group(1), a[:120]))
print("\n== TTS-markdown aliases: soap-type=%d, non-soap-type=%d ==" % (tts_soap, len(tts_other)))
for t in tts_other:
    print(" ", t)

# 3. match_notes / decisions mentioning 'cream'
notes_cream = []
for e in entries:
    blob = (e.get("match_notes") or "") + " " + " ".join(e.get("decisions") or [])
    if "cream" in blob.lower():
        notes_cream.append((e["id"], e["status"], e["brand"], e["product"]))
print("\n== entries with 'cream' in match_notes/decisions: %d ==" % len(notes_cream))
print("brands:", dict(collections.Counter(n[2] for n in notes_cream).most_common(30)))

# 4. Save full cream-alias list for manual triage
with open("/home/hatch/workspace/sotd/knowledge/work/c244_cream_aliases.json", "w") as f:
    json.dump(cream_alias_hits, f, indent=1)
with open("/home/hatch/workspace/sotd/knowledge/work/c244_notes_cream.json", "w") as f:
    json.dump(notes_cream, f, indent=1)
print("\nsaved c244_cream_aliases.json (%d) + c244_notes_cream.json (%d)" % (len(cream_alias_hits), len(notes_cream)))
