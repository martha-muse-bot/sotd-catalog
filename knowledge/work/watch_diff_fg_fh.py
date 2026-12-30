#!/usr/bin/env python3
"""Watch diff fg -> fh (2026-11-26 ~23:06 run).
- All stores fg -> fh (both full sets, 2026-11-26).
- Never diff partial paginated pages.
Writes watch_diff_fg_fh.txt next to this script; also prints a summary.
"""
import json, glob, os

S = "/home/hatch/workspace/goals/sotd-canonical-product-catalog/hidden_files/watch-snapshots/"
W = "/home/hatch/workspace/sotd/knowledge/work/"

def load_single(prefix, suffix, date="2026-11-26"):
    f = S + f"{prefix}_products_{date}{suffix}.json"
    d = json.load(open(f))
    return d["products"]

def load_paged(prefix, suffix, npages, date="2026-11-26"):
    out = []
    for i in range(1, npages + 1):
        f = S + f"{prefix}_products_{date}{suffix}_p{i}.json"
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
out.append("Watch diff \u2014 fg (2026-11-26 ~21:06) -> fh (2026-11-26 ~23:06)")
out.append("All stores fg -> fh (both full sets, 2026-11-26).")
out.append("")

# fg -> fh single-file stores
for prefix, label in [
    ("barristerandmann", "B&M"),
    ("chatillonlux", "Chatillon Lux"),
    ("blackshipgroomingco", "Black Ship"),
    ("battlebrothers", "Battle Brothers"),
    ("houseofmammoth", "House of Mammoth"),
]:
    old = load_single(prefix, "fg", "2026-11-26")
    new = load_single(prefix, "fh")
    out += diff_pair(old, new, f"{label} (fg->fh)")
    out.append("")

# TBS fg -> fh (single fetch, default UA, theblackstuff.com)
old = load_single("c304_tbs", "fg", "2026-11-26")
new = load_single("c304_tbs", "fh")
out += diff_pair(old, new, "TBS / The Black Stuff (fg->fh)")
out.append("")

# NA fg -> fh (7 pages; p7 empty terminator)
old = load_paged("nakedarmor", "fg", 7, "2026-11-26")
new = load_paged("nakedarmor", "fh", 7)
out += diff_pair(old, new, "Naked Armor (fg->fh)")
out.append("")

# Maggard fg -> fh (14 pages; p14 empty terminator)
old = load_paged("maggardrazors", "fg", 14, "2026-11-26")
new = load_paged("maggardrazors", "fh", 14)
out += diff_pair(old, new, "Maggard (fg->fh)")
out.append("")

txt = "\n".join(out)
open(W + "watch_diff_fg_fh.txt", "w").write(txt + "\n")
print(txt)
