#!/usr/bin/env python3
"""(860) Mid-line-life handle-migration sweep.
Question: Port-au-Prince's EdT migrated handles mid-line-life
(50ml-eau-de-toilette -> eau-de-toilette, Jul 2025) — a NEW trap class
(a handle change is not a delist, and not a rename batch). How many
other Stirling handles migrated mid-line-life, and in which patterns?

Method: 21 saved Wayback sitemap captures (Feb 2023 - Mar 2026) +
live Dec 17 2026 09:06 feed. A migration candidate = two handles with
the SAME core stem and SAME format token, differing only by a size
suffix (-2oz/-3oz/-50ml/-200ml/-1-2oz/-1) or a container suffix
(-tin/-jar), where the OLD handle's last sitemap presence PRECEDES the
NEW handle's first presence (overlap <= 1 capture tolerated), and the
new handle's live created_at (when live) predates its first sitemap
appearance (i.e. the product existed under the old handle first).
Parallel live variants (both handles live now) are excluded.
Hyphen-spelling migrations (deton-8 -> deton8) are a separate pass.
Sitemap ABSENCE is weak (852 correction) - brackets are
first-observed-absence / first-observed-presence only.
"""
import re, json, os
from urllib.parse import urlparse

W = os.path.dirname(os.path.abspath(__file__))

CAPS = [
    ("2023-02-03", "c841_sitemap_2023-02-03.xml"),
    ("2023-03-19", "c841_sitemap_2023-03-19.xml"),
    ("2023-06-28", "c841_sitemap_2023-06-28.xml"),
    ("2023-08-10", "c841_sitemap_2023-08-10.xml"),
    ("2023-10-17", "c841_sitemap_2023-10-17.xml"),
    ("2023-11-10", "c841_sitemap_2023-11-10.xml"),
    ("2023-12-12", "c841_sitemap_2023-12-12.xml"),
    ("2024-01-07", "c841_sitemap_2024-01-07.xml"),
    ("2024-02-04", "c841_sitemap_2024-02-04.xml"),
    ("2024-03-30", "c841_sitemap_2024-03-30.xml"),
    ("2024-04-01", "c841_sitemap_2024-04-01.xml"),
    ("2024-07-13", "c841_sitemap_2024-07-13.xml"),
    ("2024-11-08", "c855_sitemap_2024-11-08.xml"),
    ("2025-03-19", "c855_sitemap_2025-03-19.xml"),
    ("2025-04-06", "c855_sitemap_2025-04-06.xml"),
    ("2025-07-04", "c841_sitemap_2025-07-04.xml"),
    ("2025-08-18", "c855_sitemap_2025-08-18.xml"),
    ("2025-09-25", "c855_sitemap_2025-09-25.xml"),
    ("2025-10-22", "c855_sitemap_2025-10-22.xml"),
    ("2025-12-06", "c841_sitemap_2025-12-06.xml"),
    ("2026-01-23", "c841_sitemap_2026-01-23.xml"),
    ("2026-03-02", "c841_sitemap_2026-03-02.xml"),
]

# Longest-first so "-eau-de-toilette" wins; "-50ml" is stripped as a size
# suffix afterwards (do NOT list "-50ml-eau-de-toilette" here - it would
# make the format token differ from the bare EdT handle and hide the
# Port-au-Prince-class migration).
FORMATS = [
    "-eau-de-toilette", "-solid-cologne-jar",
    "-solid-cologne", "-shave-soap", "-aftershave-splash",
    "-aftershave-balm", "-post-shave-balm", "-beard-pre-shave-oil",
    "-beard-balm", "-beard-oil", "-bath-soap", "-shampoo-bar",
    "-conditioner-bar", "-witch-hazel-aloe", "-body-butter",
    "-hand-body-soap", "-lip-balm", "-deodorant",
]
SIZES = ["-2oz", "-3oz", "-1oz", "-200ml", "-100ml", "-50ml",
         "-1-2oz", "-1", "-tin", "-jar", "-sample"]


def split_handle(h):
    """Return (core stem, format token or '', size/container suffix chain)."""
    rest, fmt, sizes = h, "", []
    # format token: exactly one, the leftmost format suffix present
    for f in FORMATS:
        if rest.endswith(f):
            rest = rest[: -len(f)]
            fmt = f
            break
    # size/container suffixes, repeatedly (e.g. "-3oz" then nothing)
    changed = True
    while changed:
        changed = False
        for s in SIZES:
            if rest.endswith(s):
                rest = rest[: -len(s)]
                sizes.append(s)
                changed = True
                break
    # a size suffix can sit BETWEEN stem and format ("x-50ml-eau-de-toilette")
    # - already handled by the long FORMATS entry; also try format-after-size:
    if not fmt:
        for f in FORMATS:
            if rest.endswith(f):
                rest = rest[: -len(f)]
                fmt = f
                break
    return rest, fmt, tuple(sizes)


def handles(path):
    with open(path, encoding="utf-8", errors="replace") as f:
        txt = f.read()
    hs = set()
    for u in re.findall(r"<loc>(.*?)</loc>", txt):
        if "/products/" in u:
            hs.add(urlparse(u).path.split("/products/")[-1].rstrip("/"))
    return hs


caps = []
for date, fname in CAPS:
    p = os.path.join(W, fname)
    if not os.path.exists(p):
        print("MISSING", fname)
        continue
    caps.append((date, handles(p)))
    print(date, len(caps[-1][1]), "product URLs", flush=True)
dates = [d for d, _ in caps]
print("captures:", len(caps))

live = {}
for i in (1, 2, 3, 4):
    d = json.load(open(os.path.join(W, f"st{i}_products_2026-12-17_09.json")))
    for pr in d["products"]:
        live[pr["handle"]] = pr
print("live products:", len(live))

# timeline per handle: first / last capture index.
# Handles live now but in NO capture get first = len(caps) ("post-last-capture").
first, last = {}, {}
for i, (date, hs) in enumerate(caps):
    for h in hs:
        first.setdefault(h, i)
        last[h] = i
for h in live:
    first.setdefault(h, len(caps))
    last.setdefault(h, len(caps) - 1)
AFTER = len(caps)  # pseudo-index for "first seen after the last capture"

# group handles by (core, format)
groups = {}
all_handles = set(first) | set(live)
for h in all_handles:
    core, fmt, sizes = split_handle(h)
    groups.setdefault((core, fmt), []).append(h)

print("\ngroups with >1 handle:", sum(1 for v in groups.values() if len(v) > 1))

cands = []
for (core, fmt), hs in sorted(groups.items()):
    if len(hs) < 2:
        continue
    # order by first-seen
    hs_sorted = sorted(hs, key=lambda h: first.get(h, 99))
    for a in hs_sorted:
        for b in hs_sorted:
            if a == b:
                continue
            fa, la = first.get(a, None), last.get(a, None)
            fb, lb = first.get(b, None), last.get(b, None)
            if fa is None or fb is None:
                continue
            # B must start after A ends (overlap <= 1 capture tolerated)
            if fb < la - 1:
                continue  # parallel variants / overlapping listings
            # B must not be a brand-new product created at migration time:
            # a true handle change keeps the ORIGINAL created_at (Shopify
            # product record unchanged). created_at AFTER A's last sighting
            # means a NEW product record was created in the gap = re-list,
            # not a migration (the product was genuinely absent in between).
            lb_live = live.get(b)
            created = lb_live.get("created_at", "")[:10] if lb_live else ""
            published = lb_live.get("published_at", "")[:10] if lb_live else ""
            from datetime import date as _date
            def _parse(s):
                return _date.fromisoformat(s) if s else None
            gap_days = None
            if fb < AFTER and la < len(dates):
                gap_days = (_parse(dates[fb]) - _parse(dates[la])).days
            fb_label = dates[fb] if fb < AFTER else "after 2026-03-02 (live now)"
            if lb_live and created and created <= dates[la]:
                verdict = "CONFIRMED (B created before A last seen)"
            elif lb_live and created and created > dates[la]:
                verdict = "SUSPECT-RELIST (B created after A last seen)"
            elif not lb_live and gap_days is not None and gap_days <= 365:
                verdict = "LIKELY (timeline only, gap <=1y)"
            elif not lb_live:
                verdict = "WEAK (timeline only, gap >1y - re-list likely)"
            else:
                verdict = "LIKELY (timeline only)"
            cands.append({
                "core": core, "format": fmt, "old": a, "new": b,
                "old_last_seen": dates[la], "new_first_seen": fb_label,
                "bracket": f"({dates[la]}, {fb_label}]",
                "gap_days": gap_days,
                "new_live": b in live,
                "new_created": created, "new_published": published,
                "verdict": verdict,
            })

print(f"\n== migration candidates: {len(cands)} ==")
for c in cands:
    print(f"{c['old']:55} -> {c['new']:55} {c['bracket']:28} "
          f"live={c['new_live']} created={c['new_created']} pub={c['new_published']} :: {c['verdict']}")

# hyphen-spelling pass: same core after removing ALL hyphens
def dehyph(h):
    return h.replace("-", "")

by_dehyph = {}
for h in all_handles:
    core, fmt, sizes = split_handle(h)
    by_dehyph.setdefault((dehyph(core), fmt), []).append(h)
print("\n== hyphen-spelling candidates ==")
n_sp = 0
for (core, fmt), hs in sorted(by_dehyph.items()):
    cores = {split_handle(h)[0] for h in hs}
    if len(hs) > 1 and len(cores) > 1:
        # only pairs whose timelines are sequential
        hs_sorted = sorted(hs, key=lambda h: first.get(h, 99))
        for a in hs_sorted:
            for b in hs_sorted:
                if a == b or split_handle(a)[0] == split_handle(b)[0]:
                    continue
                fa, la = first.get(a, None), last.get(a, None)
                fb, lb = first.get(b, None), last.get(b, None)
                if fa is None or fb is None or fb < la - 1:
                    continue
                n_sp += 1
                fb_label = dates[fb] if fb < AFTER else "after 2026-03-02 (live now)"
                print(f"{a:55} -> {b:55} A last {dates[la]} B first {fb_label}")
print("spelling candidates:", n_sp)

json.dump({"dates": dates, "candidates": cands},
          open(os.path.join(W, "c860_migrations_2026-12-17.json"), "w"), indent=1)
print("\nsaved c860_migrations_2026-12-17.json")
