#!/usr/bin/env python3
"""Watch diff en -> eo (2026-11-25 ~09:06 run).
- All stores en -> eo (both full sets, 2026-11-25).
- Never diff partial paginated pages.
Writes watch_diff_en_eo.txt next to this script; also prints a summary.
"""
import json, glob, os

S = "/home/hatch/workspace/goals/sotd-canonical-product-catalog/hidden_files/watch-snapshots/"
W = "/home/hatch/workspace/sotd/knowledge/work/"

def load_single(prefix, suffix, date="2026-11-25"):
    f = S + f"{prefix}_products_{date}{suffix}.json"
    d = json.load(open(f))
    return d["products"]

def load_paged(prefix, suffix, npages):
    out = []
    for i in range(1, npages + 1):
        f = S + f"{prefix}_products_2026-11-25{suffix}_p{i}.json"
        d = json.load(open(f))
        out.extend(d["products"])
    return out

def load_ei_single(name):
    d = json.load(open(W + name))
    return d["products"]

def load_ei_paged(prefix, npages):
    out = []
    for i in range(1, npages + 1):
        f = S + f"{prefix}_products_2026-11-24ei_p{i}.json"
        d = json.load(open(f))
        out.extend(d["products"])
    return out

def avail(p):
    return any(v.get("available") for v in p["variants"])

def diff_pair(old, new, label):
    oh = {p["handle"]: p for p in old}
    nh = {p["handle"]: p for p in new}
    lines = []
    lines.append(f"== {label} ==  old {len(old)}/{sum(avail(p) for p in old)} avail  ->  new {len(new)}/{sum(avail(p) for p in new)} avail")
    gone = [h for h in oh if h not in nh]
    added = [h for h in nh if h not in oh]
    flips = [(h, avail(oh[h]), avail(nh[h])) for h in nh if h in oh and avail(oh[h]) != avail(nh[h])]
    republ = [(h, oh[h].get("published_at"), nh[h].get("published_at")) for h in nh
              if h in oh and oh[h].get("published_at") != nh[h].get("published_at")]
    title_ch = [(h, oh[h].get("title"), nh[h].get("title")) for h in nh
                if h in oh and oh[h].get("title") != nh[h].get("title")]
    price_ch = []
    for h in nh:
        if h in oh:
            op = min((v.get("price") for v in oh[h]["variants"] if v.get("price") is not None), default=None)
            np_ = min((v.get("price") for v in nh[h]["variants"] if v.get("price") is not None), default=None)
            if op != np_:
                price_ch.append((h, op, np_))
    if gone: lines.append("  GONE: " + "; ".join(gone))
    if added:
        for h in added:
            p = nh[h]
            lines.append(f"  NEW: {h} | {p.get('title')} | created {p.get('created_at')} | published {p.get('published_at')} | avail {avail(p)} | ${min((v.get('price') for v in p['variants'] if v.get('price') is not None), default='?')}")
    if flips: lines.append("  AVAIL FLIPS: " + "; ".join(f"{h} {a}->{b}" for h, a, b in flips))
    if republ: lines.append("  REPUBLISHED: " + "; ".join(f"{h} {a} -> {b}" for h, a, b in republ))
    if title_ch: lines.append("  TITLE CHANGES: " + "; ".join(f"{h}: '{a}' -> '{b}'" for h, a, b in title_ch))
    if price_ch: lines.append("  PRICE CHANGES: " + "; ".join(f"{h}: {a} -> {b}" for h, a, b in price_ch))
    if not (gone or added or flips or republ or title_ch or price_ch):
        lines.append("  NO CHANGE")
    return lines

out = []
out.append("Watch diff — en (2026-11-25 ~07:06) -> eo (2026-11-25 ~09:06)")
out.append("All stores en -> eo (both full sets).")
out.append("")

# en -> eo single-file stores
for prefix, label in [
    ("barristerandmann", "B&M"),
    ("chatillonlux", "Chatillon Lux"),
    ("blackshipgroomingco", "Black Ship"),
    ("battlebrothers", "Battle Brothers"),
    ("houseofmammoth", "House of Mammoth"),
]:
    old = load_single(prefix, "en")
    new = load_single(prefix, "eo")
    out += diff_pair(old, new, f"{label} (en->eo)")
    out.append("")

# TBS en -> eo (single fetch, default UA, theblackstuff.com)
old = load_single("c304_tbs", "en")
new = load_single("c304_tbs", "eo")
out += diff_pair(old, new, "TBS / The Black Stuff (en->eo)")
out.append("")

# NA en -> eo (7 pages; p7 empty terminator)
old = load_paged("nakedarmor", "en", 7)
new = load_paged("nakedarmor", "eo", 7)
out += diff_pair(old, new, "Naked Armor (en->eo)")
out.append("")

# Maggard en -> eo (14 pages; p14 empty terminator)
old = load_paged("maggardrazors", "en", 14)
new = load_paged("maggardrazors", "eo", 14)
out += diff_pair(old, new, "Maggard (en->eo)")
out.append("")

txt = "\n".join(out)
open(W + "watch_diff_en_eo.txt", "w").write(txt + "\n")
print(txt)
