#!/usr/bin/env python3
"""Generalized matcher over the sharded catalog (catalog/catalog_merged/<category>.json).

Fields blade/razor/soap/aftershave/fragrance: exact alias -> normalized ->
token-subset (most specific alias wins; ties across entries = ambiguous,
never forced), plus a reverse-subset phase for aliases carrying spec tokens
the poster omitted. Brush resolves via the brush-parts contract:
  {kind: complete|composite|knot_only|handle_only|series|ambiguous|unmatched,
   brush_id, handle_id, knot_id, series_id, specs_source, method}
Generation-scoped knot entries match before series-level ones (exact and
normalized phases hit their specific aliases first; the subset phase picks
the largest alias token set). Bare knot-type names with no seller named
match nothing -- no catalog entry carries such an alias.

Three resolution tiers (P-13, user ruling 2026-10-21): tier-1 =
verified/needs-review, tier-2 = attested/corroborated (their own middle
tier), tier-3 = unverified clusters. Precedence tier-1 > tier-2 >
unverified; a hit OR an ambiguity at a tier is final. Every stored match
records its tier; tier-2 hits report method "tier-2" (mirroring the
unverified tier's method "unverified").

Loose aliases (P-15, user ruling 2026-10-21): an entry may carry
`loose_aliases`, separate from its certain `aliases`. Each record names
an ambiguous string, the target entry (the entry carrying the record),
and a `basis_share` -- the target's share among identified uses of the
family. A declared loose alias governs its exact string unless an
explicit exact/normalized ASSERTED alias uniquely identifies that same
string; synthesized keys (the canonical brand+product key, the bare
product-name key) do not count as explicit and do not outrank a
declared loose alias (2026-10-28 fix). It takes precedence over subset/reverse-subset inference and
over ambiguities (e.g. "Shark (Egypt)" must not be captured by the bare
"Shark" cluster's subset hit). The loose-alias index itself matches
exact, then normalized. A
loose resolution reports method "loose-alias", `probabilistic: true`,
the matched `loose_alias`, and its `basis_share`. It retains the target
entry's tier for provenance, but coverage counts it in a separate
probable sub-line, never in the certain tier counts. A loose record may
carry `format_context` (e.g. "AC"): such a record is scoped to posts
whose paired razor/blade is in that format, is excluded from the
context-free loose index, and is consulted only by the hard format
filter below (bare "Feather" in an AC-razor post -> AC Professional).

Author-scoped aliases (§B4, user ruling 2026-10-21): an entry may carry
`author_scoped_aliases` -- records {alias, author, basis} declaring that
ONE named author's use of an ambiguous string is documentary-proven to
mean this entry (e.g. the author's own string history settles it). The
rule is a per-post contextual layer, like P-14: it fires only for posts
by that author, and only when the certain match is ambiguous or a clean
miss -- it never overrides a certain hit, and it is NOT probabilistic
(the proof is documentary, so resolutions count in their certain tier).
Stored matches report method "author-scoped" with `author_alias` and
`scoped_author`. Every other author's use of the same string is
untouched (the §B4 residue stays ambiguous, per the P-15 boundary).

Format agreement (P-14, user ruling 2026-10-21): blade and format must
agree within a post. When a blade string is ambiguous across formats, the
format of the razor matched in the same post narrows the candidates;
symmetrically, an ambiguous razor string is narrowed by the post's blade
format. A bare brand string (just the brand, e.g. "Kai", "Personna") for
a brand with entries in more than one format is NOT blanket-aliased:
the paired razor's format selects the format first, then the P-07
popularity default picks within that format (bare-alias holder, then the
format-generic product, then a single candidate, then a dominant
footprint). With no razor signal the context-free result stands (which
is where P-07 lives). Razor format comes from the razor entry's `type`
when it names a blade format, else from a format map derived in a
pre-pass from the same run's unambiguous razor<->specific-blade pairings
(>=3 posts, >=90% purity). P-14 resolutions carry method suffix
"+razor-format" / "+blade-format" (or bare "razor-format" when the
context-free pass had no hit).

Hard format constraint on defaults (P-14, user ruling 2026-10-21): no
default of any kind -- popularity default, P-15 loose alias, bare-brand
blanket hit, or a hit whose only identification basis is the bare-brand
alias (a "bare-decisive" subset capture, e.g. "Kai Captain Sharpblade"
landing on the DE Kai via its bare "Kai" record) -- may resolve a blade
against the format of the razor matched in the same post, or a razor
against the post's blade format. Certain evidence-based matches are
untouched; the constraint governs defaults only. Where the filter voids
a default, the fallback order is: (1) a within-format loose alias
recorded for that format context (scoped loose aliases); (2) the
certain match recomputed within the paired format (which may narrow to
a hit or to an ambiguity inside that format); (3) an ambiguity among
the brand's entries in that format; (4) unresolved. Relatedly, a
bare-decisive context-free hit yields to a specific identification of
the same string at a lower tier (the bare record is the weakest
identification in the system; a lower-tier entry whose own aliases
specifically match the string outranks it).

Composite split (P-25, user ruling 2026-11-16): a field string joining
two or more products splits at match time so each part matches its own
entry (dataset rows untouched; each matched part counts as one use of
its product). Per-field separator table + guard G0-G6 per
catalog/multi_item_field_analysis_2026-11-16.md §5/§8; nothing splits
in brush. A row failing any guard clause stays whole. Set
SPLIT_ENABLED = False to disable splitting without an edit.

Comma carve-out (variant (e), user ruling 2026-11-17): paren-aware
comma-joined strings split under the strict discipline of
catalog/comma_carveout_scoping_2026-11-17.md run 4 -- parts resolve via
exact/normalized ONLY, plus the alum fallback (O2, P-24-compliant) and
the weak-only P5 paren rule. Fields: aftershave, blade, razor,
fragrance; soap is held. Runs only when the P-25 split did not fire.
Set COMMA_SPLIT_ENABLED = False to disable the carve-out without an
edit.

Usage: python3 match_all.py [years...]  (default 2026 2025 2024 2022)
Writes ~/workspace/sotd/matched_<year>.json and catalog/coverage_report.md.
"""
import glob, html, json, re, sys
from collections import Counter, defaultdict

SOTD = '/home/hatch/workspace/sotd/'
CAT = SOTD + 'catalog/'

def N(s):
    """Normalization identical to match_blades.py v1."""
    if not s: return ''
    s = s.lower()
    s = re.sub(r'https?://\S+', ' ', s)
    s = re.sub(r'\(\d[^)]*\)', ' ', s)
    s = re.sub(r'\[\d+\]', ' ', s)
    s = re.sub(r'\b(double edge|de)\s*$', ' ', s)
    s = re.sub(r'[^a-z0-9 ]', ' ', s)
    return re.sub(r'\s+', ' ', s).strip()

def T(s):
    return frozenset(N(s).split())

# ---------------- catalog + indexes ----------------
# Sharded catalog (2026-11-18): one file per category under
# catalog/catalog_merged/<category>.json; concatenated in deterministic
# sorted-filename order. The single catalog_merged.json is retired.
merged = []
for _f in sorted(glob.glob(CAT + 'catalog_merged/*.json')):
    merged.extend(json.load(open(_f))['entries'])
BY_ID = {e['id']: e for e in merged}
SIMPLE_FIELDS = {'blade': 'blade', 'razor': 'razor', 'soap': 'soap',
                 'aftershave': 'aftershave', 'fragrance': 'fragrance'}
# Skincare category (P-27, user ruling 2026-12-05): routine products
# posters log in shaving fields (moisturizer/SPF, cleanser, bath soap)
# get verified entries in their own category so matches confirm and
# composites resolve, without polluting shaving categories or the
# encyclopedia. Matcher-visible in the fields they actually appear in.
FIELD_CATS = {f: (c,) for f, c in SIMPLE_FIELDS.items()}
FIELD_CATS['aftershave'] = ('aftershave', 'skincare')
FIELD_CATS['soap'] = ('soap', 'skincare')
BRUSH_CATS = ('brush', 'handle', 'knot')

PRIMARY_STATUSES = {'verified', 'needs-review'}
MID_STATUSES = {'attested', 'corroborated', 'anecdotal'}

def build_index(cats, statuses=None):
    exact = defaultdict(set)
    norm = defaultdict(set)
    explicit_norm = defaultdict(set)
    records = []            # (tokens, entry_id)
    by_token = defaultdict(set)
    def add_record(alias, eid):
        t = T(alias)
        if not t: return
        idx = len(records)
        records.append((t, eid))
        for tok in t: by_token[tok].add(idx)
    for e in merged:
        if e['category'] not in cats: continue
        if statuses and e.get('status') not in statuses: continue
        eid = e['id']
        for a in e['aliases']:
            exact[a].add(eid)
            norm[N(a)].add(eid)
            explicit_norm[N(a)].add(eid)
            add_record(a, eid)
        if e.get('brand') and e.get('product'):
            canon = f"{e['brand']} {e['product']}"
            norm[N(canon)].add(eid)
            add_record(canon, eid)
    # unique product-only normalized keys
    prod = defaultdict(set)
    for e in merged:
        if e['category'] in cats and not (statuses and e.get('status') not in statuses):
            prod[(e['category'], N(e['product']))].add(e['id'])
    for (cat, key), ids in prod.items():
        if len(ids) == 1 and key:
            norm[key].add(next(iter(ids)))
    return {'exact': exact, 'norm': norm, 'explicit_norm': explicit_norm, 'records': records, 'by_token': by_token}

def add_to_index(idx, alias, eid):
    idx['norm'][N(alias)].add(eid)
    idx['explicit_norm'][N(alias)].add(eid)
    t = T(alias)
    if t:
        ri = len(idx['records'])
        idx['records'].append((t, eid))
        for tok in t: idx['by_token'][tok].add(ri)

# series-level entries: within a series group, the entry whose id prefixes
# the generation-scoped siblings' ids (e.g. knot/chisel-and-hound-fanchurian
# vs ...-v21) is the series-level entry; bare series strings land there.
_series_groups = defaultdict(list)
for e in merged:
    if e.get('series'): _series_groups[e['series']].append(e)
SERIES_IDS = set()
for sname, es in _series_groups.items():
    if len(es) > 1:
        for e in es:
            if any(o['id'].startswith(e['id'] + '-') for o in es if o is not e):
                SERIES_IDS.add(e['id'])

INDEXES = {f: build_index(FIELD_CATS[f], PRIMARY_STATUSES) for f in SIMPLE_FIELDS}
MID_INDEXES = {f: build_index(FIELD_CATS[f], MID_STATUSES) for f in SIMPLE_FIELDS}
UV_INDEXES = {f: build_index(FIELD_CATS[f], {'unverified'}) for f in SIMPLE_FIELDS}

# ---------------- P-15: loose (probabilistic) aliases ----------------
def _loose_alias_record(raw):
    """Normalize a loose-alias declaration to a dict, or None."""
    if isinstance(raw, str) and raw:
        return {'alias': raw}
    if isinstance(raw, dict) and raw.get('alias'):
        return raw
    return None

def build_loose_index(cats):
    if isinstance(cats, str): cats = (cats,)
    """Exact/normalized index of `loose_aliases` for one category.

    Loose aliases live on their TARGET entry, separate from `aliases`, so
    the certain indexes above never see them. Values are (entry_id,
    record) pairs; the record carries at least `alias` and, when known,
    `basis_share` and `basis`.
    """
    exact = defaultdict(list)
    norm = defaultdict(list)
    for e in merged:
        if e['category'] not in cats: continue
        for raw in e.get('loose_aliases') or []:
            rec = _loose_alias_record(raw)
            if not rec: continue
            if rec.get('format_context'):
                # Scoped to a paired-format context; consulted only by
                # the hard format filter, never context-free.
                continue
            item = (e['id'], rec)
            exact[rec['alias']].append(item)
            norm[N(rec['alias'])].append(item)
    return {'exact': exact, 'norm': norm}

LOOSE_INDEXES = {f: build_loose_index(FIELD_CATS[f]) for f in SIMPLE_FIELDS}

def loose_match(s, idx):
    """Resolve `s` through the loose-alias index, or None.

    Exact form first, then normalized. A string declared for more than
    one target is not forced -- it stays unresolved probabilistically.
    """
    if not s: return None
    for key, table in ((s, idx['exact']), (N(s), idx['norm'])):
        items = table.get(key)
        if not items: continue
        ids = {eid for eid, _rec in items}
        if len(ids) != 1: return None
        eid = next(iter(ids))
        rec = next(rec for i, rec in items if i == eid)
        return {'id': eid, 'method': 'loose-alias',
                'tier': tier_of(eid), 'probabilistic': True,
                'loose_alias': rec['alias'],
                'basis_share': rec.get('basis_share')}
    return None

def explicit_certain_id(s, field):
    """The entry uniquely identified by an EXACT or NORMALIZED ASSERTED
    alias for `s` across the three tier indexes, or None.

    "Asserted" is the operative word: only aliases the catalog actually
    declares count here. Synthesized keys -- the canonical brand+product
    key and the bare product-name key -- do NOT count as explicit, even
    though they live in the same norm dict for ordinary matching: a
    declared P-15 loose alias outranks them (2026-10-28 Wilkinson /
    Feather Pro fix: without this, bare "Wilkinson Sword" resolved
    certain to Gillette via its product-name key, and "Feather Pro" to
    a typo cluster via its canonical key, despite ruled loose aliases).
    Subset/reverse-subset hits are inference, not explicit
    identification, and do not count here: a declared P-15 loose alias
    for the string outranks them. An explicit key shared by several
    entries is an ambiguity, which a loose alias may also resolve.
    """
    if not s: return None
    for idx in (INDEXES[field], MID_INDEXES[field], UV_INDEXES[field]):
        ids = idx['exact'].get(s) or idx['explicit_norm'].get(N(s))
        if ids:
            return next(iter(ids)) if len(ids) == 1 else None
    return None

# ---------------- author-scoped aliases (§B4) ----------------
def _author_alias_record(raw):
    """Normalize an author-scoped alias declaration to a dict, or None."""
    if isinstance(raw, dict) and raw.get('alias') and raw.get('author'):
        return raw
    return None

def build_author_index(cats):
    if isinstance(cats, str): cats = (cats,)
    """Author-scoped alias index for one category.

    Scoped aliases live on their TARGET entry as `author_scoped_aliases`,
    separate from `aliases`, so the certain indexes never see them.
    Keys are (author.lower(), alias) in both exact and normalized form;
    values are (entry_id, record). Author comparison is case-insensitive
    (Reddit usernames are); the declaration records the dataset form.
    """
    exact = {}
    norm = {}
    for e in merged:
        if e['category'] not in cats: continue
        for raw in e.get('author_scoped_aliases') or []:
            rec = _author_alias_record(raw)
            if not rec: continue
            item = (e['id'], rec)
            akey = str(rec['author']).lower()
            exact.setdefault((akey, rec['alias']), item)
            norm.setdefault((akey, N(rec['alias'])), item)
    return {'exact': exact, 'norm': norm}

AUTHOR_INDEXES = {f: build_author_index(FIELD_CATS[f]) for f in SIMPLE_FIELDS}

def author_scoped_match(field, s, author, base):
    """Resolve through an author-scoped alias declared for this post's
    author, or None. Fires only when the certain result `base` is an
    ambiguity or a clean miss -- a certain hit always stands."""
    if not s or not author: return None
    if base and 'id' in base: return None
    idx = AUTHOR_INDEXES[field]
    akey = str(author).lower()
    item = idx['exact'].get((akey, s)) or idx['norm'].get((akey, N(s)))
    if not item: return None
    eid, rec = item
    return {'id': eid, 'method': 'author-scoped', 'tier': tier_of(eid),
            'author_alias': rec['alias'], 'scoped_author': rec['author']}

BRUSH_INDEX = build_index(BRUSH_CATS, PRIMARY_STATUSES)
BRUSH_MID_INDEX = build_index(('brush',), MID_STATUSES)
BRUSH_UV_INDEX = build_index(('brush',), {'unverified'})
# bare series strings resolve to the series-level entry
_last_words = defaultdict(set)
for eid in SERIES_IDS:
    _last_words[N(BY_ID[eid].get('series') or BY_ID[eid]['product']).split()[-1]].add(eid)
for eid in SERIES_IDS:
    sname = BY_ID[eid].get('series') or BY_ID[eid]['product']
    add_to_index(BRUSH_INDEX, sname, eid)
    last = N(sname).split()[-1]
    if len(_last_words[last]) == 1:
        add_to_index(BRUSH_INDEX, last, eid)

# ---------------- P-14: razor<->blade format agreement ----------------
def _fmt_norm(f):
    """Normalize a format name for comparison ('Half-DE' == 'Half DE')."""
    if not f: return None
    return re.sub(r'[^a-z0-9]', '', str(f).lower()) or None

def entry_format(e):
    """Blade format of a catalog entry: the `format` field, else the
    <Format>/ id prefix of a settled entry. None when unknown."""
    if e.get('format'): return _fmt_norm(e['format'])
    eid = e['id']
    if '/' in eid and not eid.startswith('unverified/'):
        return _fmt_norm(eid.split('/')[0])
    return None

def tier_of(eid):
    s = BY_ID[eid].get('status')
    if s in PRIMARY_STATUSES: return 'tier-1'
    if s in MID_STATUSES: return 'tier-2'
    return 'unverified'

# razor `type` values that name a blade format directly. 'Shavette',
# 'Straight' and 'SE' do not (a shavette may take AC, Half-DE or
# Hair Shaper blades) -- those razors get their format from the
# derived map below, or give no signal.
RAZOR_TYPE_FORMAT = {'de': 'de', 'ac': 'ac', 'gem': 'gem',
                     'injector': 'injector', 'cartridge': 'cartridge',
                     'fhs': 'fhs', 'a77': 'a77', 'halfde': 'halfde',
                     'hairshaper': 'hairshaper',
                     'durhamduplex': 'durhamduplex'}

# Derived razor-format map {razor entry id: normalized blade format},
# built by build_derived_razor_formats() from the current run's data.
DERIVED_RAZOR_FORMAT = {}

def razor_format_of_entry(eid):
    e = BY_ID.get(eid)
    if not e: return None
    t = _fmt_norm(e.get('type'))
    if t in RAZOR_TYPE_FORMAT: return RAZOR_TYPE_FORMAT[t]
    return DERIVED_RAZOR_FORMAT.get(eid)

def _footprint(e):
    return len(e.get('aliases') or []) + len(e.get('clusters') or [])

# products that ARE the format-generic product of their brand+format
# (e.g. Personna "Injector Blades" in Injector format): product tokens
# must all be format-descriptor words.
_GENERIC_PRODUCT_TOKENS = {
    'injector': {'injector', 'blade', 'blades'},
    'hairshaper': {'hair', 'shaper', 'blade', 'blades'},
    'de': {'de', 'double', 'edge', 'blade', 'blades'},
    'ac': {'ac', 'artist', 'club', 'blade', 'blades'},
    'gem': {'gem', 'single', 'edge', 'blade', 'blades'},
    'cartridge': {'cartridge', 'blade', 'blades'},
    'halfde': {'half', 'de', 'blade', 'blades'},
    'fhs': {'fhs', 'blade', 'blades'},
}

def _is_format_generic(e, fmt):
    toks = set(N(e.get('product') or '').split())
    allowed = _GENERIC_PRODUCT_TOKENS.get(fmt, {'blade', 'blades'})
    return bool(toks) and toks <= allowed

# Bare-brand detection: brands (normalized, single token) whose formatted
# blade entries span more than one format. A blade string that is just
# such a brand (optionally + "blade"/"blades") is a P-14 bare string.
BARE_BRAND_ENTRIES = {}
_brand_formats = defaultdict(set)
for e in merged:
    if e['category'] == 'blade' and e.get('brand'):
        f = entry_format(e)
        if f: _brand_formats[N(e['brand'])].add(f)
for e in merged:
    if e['category'] == 'blade' and e.get('brand'):
        key = N(e['brand'])
        if ' ' not in key and len(_brand_formats.get(key, ())) > 1:
            BARE_BRAND_ENTRIES.setdefault(key, []).append(e)

def bare_brand_key(s):
    """The bare-brand key of a blade string, or None. 'Kai' -> 'kai';
    'Personna Blades' -> 'personna'; 'Kai Stainless' -> None."""
    if not s: return None
    toks = [t for t in N(s).split() if t not in ('blade', 'blades')]
    if len(toks) == 1 and toks[0] in BARE_BRAND_ENTRIES: return toks[0]
    return None

def pick_bare_candidate(brand_key, fmt):
    """P-07 within the P-14-decided format: among the brand's formatted
    entries in `fmt`, take the highest tier present, then prefer (a) the
    entry holding the bare brand string as an alias, (b) the
    format-generic product, (c) a single candidate, (d) a dominant
    footprint (>=10 and >=3x the runner-up). None when no rule fires."""
    cands = [e for e in BARE_BRAND_ENTRIES[brand_key]
             if entry_format(e) == fmt]
    if not cands: return None
    for statuses in (PRIMARY_STATUSES, MID_STATUSES, {'unverified'}):
        tc = [e for e in cands if e.get('status') in statuses]
        if not tc: continue
        holders = [e for e in tc
                   if any(N(a) == brand_key for a in e.get('aliases') or ())]
        if len(holders) == 1: return holders[0]['id']
        if len(holders) > 1: return None
        gen = [e for e in tc if _is_format_generic(e, fmt)]
        if len(gen) == 1: return gen[0]['id']
        if len(gen) > 1: return None
        if len(tc) == 1: return tc[0]['id']
        fps = sorted(tc, key=_footprint, reverse=True)
        if _footprint(fps[0]) >= 10 and _footprint(fps[0]) >= 3 * _footprint(fps[1]):
            return fps[0]['id']
        return None
    return None

def _result_format(result, kind):
    """The format a match result speaks for: a hit's entry format, or
    the unanimous format of an ambiguity's candidates (every candidate's
    format known and identical). None otherwise."""
    if not result: return None
    if 'id' in result:
        e = BY_ID[result['id']]
        return entry_format(e) if kind == 'blade' else razor_format_of_entry(result['id'])
    if 'ambiguous' in result:
        get = (lambda eid: entry_format(BY_ID[eid])) if kind == 'blade' \
            else razor_format_of_entry
        fmts = [get(eid) for eid in result['ambiguous']]
        if fmts and all(fmts) and len(set(fmts)) == 1: return fmts[0]
    return None

def _p14_blade(s, base, razor_fmt, counter):
    """Apply P-14 to a blade result given the paired razor's format."""
    if not s or not razor_fmt: return base
    # bare brand first: it can override even a (wrong-format) hit, since
    # the hit typically comes from a blanket bare alias (P-07 artifact).
    bk = bare_brand_key(s)
    if bk:
        plain_fmt = entry_format(BY_ID[base['id']]) if base and 'id' in base else None
        if plain_fmt != razor_fmt:
            pick = pick_bare_candidate(bk, razor_fmt)
            if pick:
                counter['blade'] += 1
                return {'id': pick, 'method': 'razor-format',
                        'tier': tier_of(pick)}
    # ambiguity across formats: narrow by the razor's format.
    if base and 'ambiguous' in base:
        cands = base['ambiguous']
        fmts = {eid: entry_format(BY_ID[eid]) for eid in cands}
        if all(fmts.values()) and len(set(fmts.values())) > 1:
            keep = [eid for eid in cands if fmts[eid] == razor_fmt]
            if len(keep) == 1:
                counter['blade'] += 1
                return {'id': keep[0],
                        'method': (base.get('method') or 'ambiguous') + '+razor-format',
                        'tier': tier_of(keep[0])}
            if keep:
                return {'ambiguous': keep, 'method': base.get('method'),
                        'tier': base.get('tier')}
    return base

def _p14_razor(s, base, blade_fmt, counter):
    """Apply P-14 to a razor result given the paired blade's format:
    narrow a cross-format ambiguity to the agreeing candidate."""
    if not s or not blade_fmt or not base or 'ambiguous' not in base:
        return base
    cands = base['ambiguous']
    fmts = {eid: razor_format_of_entry(eid) for eid in cands}
    if all(fmts.values()) and len(set(fmts.values())) > 1:
        keep = [eid for eid in cands if fmts[eid] == blade_fmt]
        if len(keep) == 1:
            counter['razor'] += 1
            return {'id': keep[0],
                    'method': (base.get('method') or 'ambiguous') + '+blade-format',
                    'tier': tier_of(keep[0])}
        if keep:
            return {'ambiguous': keep, 'method': base.get('method'),
                    'tier': base.get('tier')}
    return base

# ---------------- hard format filter on defaults (P-14 constraint) ----
def _field_format(field, eid):
    """The format a match on `eid` speaks for, per field."""
    e = BY_ID.get(eid)
    if not e: return None
    return entry_format(e) if field == 'blade' else razor_format_of_entry(eid)

# Format-scoped loose aliases (records with `format_context`, excluded
# from the context-free loose index): consulted only by the filter,
# when the paired entry's format selects the record's context.
SCOPED_LOOSE_INDEXES = {}
for _f, _c in SIMPLE_FIELDS.items():
    _ex, _nm = {}, {}
    for e in merged:
        if e['category'] != _c: continue
        for raw in e.get('loose_aliases') or []:
            rec = _loose_alias_record(raw)
            if not rec or not rec.get('format_context'): continue
            item = (_fmt_norm(rec['format_context']), e['id'], rec)
            _ex.setdefault(rec['alias'], []).append(item)
            _nm.setdefault(N(rec['alias']), []).append(item)
    SCOPED_LOOSE_INDEXES[_f] = {'exact': _ex, 'norm': _nm}

def _scoped_loose_hit(field, s, fmt):
    """Fallback (1): a format-scoped loose alias for `s` whose context
    is `fmt` and whose target entry is itself in `fmt`, or None."""
    if not s or not fmt: return None
    idx = SCOPED_LOOSE_INDEXES[field]
    for key, table in ((s, idx['exact']), (N(s), idx['norm'])):
        items = [it for it in table.get(key, ()) if it[0] == fmt]
        ids = {eid for _cf, eid, _r in items}
        if len(ids) != 1: continue
        eid = next(iter(ids))
        if _field_format(field, eid) != fmt: continue
        rec = next(r for _cf, i, r in items if i == eid)
        return {'id': eid, 'method': 'loose-alias', 'tier': tier_of(eid),
                'probabilistic': True, 'loose_alias': rec['alias'],
                'basis_share': rec.get('basis_share')}
    return None

def _has_specific_basis(s, e, brand_key):
    """True when entry `e` identifies string `s` through something more
    specific than its bare-brand alias: a non-bare alias (exact,
    normalized, subset, or reverse-subset), the canonical
    brand+product, or the product-only key."""
    ts = T(s)
    if not ts: return False
    ns = N(s)
    for a in e.get('aliases') or ():
        if N(a) == brand_key or T(a) == {brand_key}: continue
        ta = T(a)
        if a == s or N(a) == ns or (ta and ta <= ts) or \
                (len(ts) >= 2 and ts <= ta):
            return True
    if e.get('brand') and e.get('product'):
        canon = f"{e['brand']} {e['product']}"
        tc = T(canon)
        # Guard: a canon whose tokens collapse to the bare brand alone
        # (e.g. product "DE" normalizes away, leaving {brand}) is the
        # bare alias again, not a specific basis.
        if N(canon) == ns or (tc and tc != {brand_key} and
                              (tc <= ts or (len(ts) >= 2 and ts <= tc))):
            return True
    if e.get('product') and N(e['product']) == ns:
        return True
    return False

_BARE_DECISIVE_CACHE = {}
def _bare_decisive(field, s, eid):
    """True when the hit on `eid` for string `s` rests solely on the
    bare-brand alias of a multi-format blade brand -- the weakest
    identification in the system, hence a default, not evidence
    (e.g. "Kai Captain Sharpblade" captured by the bare "Kai" record
    of the DE Kai entry, shadowing the AC Sharpblade entry)."""
    if field != 'blade' or not s: return False
    key = (s, eid)
    if key not in _BARE_DECISIVE_CACHE:
        e = BY_ID.get(eid)
        bk = N(e.get('brand') or '') if e else ''
        _BARE_DECISIVE_CACHE[key] = bool(
            e and bk in BARE_BRAND_ENTRIES
            and not _has_specific_basis(s, e, bk))
    return _BARE_DECISIVE_CACHE[key]

def _certain_within_format(field, s, fmt):
    """Fallback (2): the certain match for `s` recomputed under the
    format constraint. Walk the tiers in precedence order; at each,
    take that tier's winning candidate pool (its hit, or its ambiguity
    set) and keep only entries in `fmt`. The first tier with an
    in-format candidate decides: a hit if one remains, an ambiguity
    if several."""
    for idx, label in ((INDEXES[field], 'tier-1'),
                       (MID_INDEXES[field], 'tier-2'),
                       (UV_INDEXES[field], 'unverified')):
        eid, method, amb = _match_with_index(s, idx)
        pool = [eid] if eid else list(amb or ())
        keep = [i for i in pool if _field_format(field, i) == fmt]
        if not keep: continue
        m = method if label == 'tier-1' else label
        if len(keep) == 1:
            return {'id': keep[0], 'method': m, 'tier': label}
        return {'ambiguous': sorted(keep), 'method': m, 'tier': label}
    return None

RAZOR_BRAND_ENTRIES = defaultdict(list)
for e in merged:
    if e['category'] == 'razor' and e.get('brand'):
        RAZOR_BRAND_ENTRIES[N(e['brand'])].append(e)

_MF_RAZOR_BRANDS = None
def _multi_fmt_razor_brands():
    """Razor brands whose entries span more than one format (formats
    resolved lazily: the derived razor-format map is built per run)."""
    global _MF_RAZOR_BRANDS
    if _MF_RAZOR_BRANDS is None:
        _MF_RAZOR_BRANDS = {
            b for b, es in RAZOR_BRAND_ENTRIES.items()
            if len({razor_format_of_entry(e['id']) for e in es} - {None}) > 1}
    return _MF_RAZOR_BRANDS

def _brand_pool_within_format(field, s, hit_entry, fmt):
    """Fallback (3): the brand's entries in `fmt`, highest tier present
    -- an ambiguity if several, the single entry as a hit if one."""
    if field == 'blade':
        bk = bare_brand_key(s)
        if not bk: return None
        pool = [e for e in BARE_BRAND_ENTRIES[bk] if entry_format(e) == fmt]
    else:
        pool = [e for e in RAZOR_BRAND_ENTRIES.get(N(hit_entry.get('brand') or ''), ())
                if razor_format_of_entry(e['id']) == fmt]
    if not pool: return None
    for statuses, label in ((PRIMARY_STATUSES, 'tier-1'),
                            (MID_STATUSES, 'tier-2'),
                            ({'unverified'}, 'unverified')):
        tp = sorted(e['id'] for e in pool if e.get('status') in statuses)
        if not tp: continue
        if len(tp) == 1:
            return {'id': tp[0],
                    'method': 'razor-format' if field == 'blade' else 'blade-format',
                    'tier': label}
        return {'ambiguous': tp, 'method': 'ambiguous', 'tier': label}
    return None

def _is_default_hit(field, s, result):
    """Whether a hit is a DEFAULT resolution, governed by the hard
    format constraint, rather than a certain evidence-based match:
    a P-15 loose pick; a bare-brand string's hit; a bare-decisive hit;
    or (razor field) a bare brand string landing on a brand-generic
    entry of a multi-format razor brand."""
    if result.get('probabilistic') or result.get('method') == 'loose-alias':
        return True
    e = BY_ID[result['id']]
    if field == 'blade':
        if bare_brand_key(s): return True
        return _bare_decisive(field, s, result['id'])
    brand = N(e.get('brand') or '')
    if brand and N(s or '') == brand and brand in _multi_fmt_razor_brands():
        prod = N(e.get('product') or '')
        if prod in ('', brand, 'unspecified') or e.get('status') == 'unverified':
            return True
    return False

def _format_filter(field, s, result, other_fmt, counter):
    """Hard P-14 constraint: a DEFAULT hit may not resolve against the
    paired entry's format. Void it and fall back in the ruled order:
    (1) within-format (scoped) loose alias, (2) certain match
    recomputed within the format, (3) brand-pool ambiguity in the
    format, (4) unresolved. Certain matches are returned untouched."""
    if not s or not result or 'id' not in result or not other_fmt:
        return result
    fmt = _field_format(field, result['id'])
    if not fmt or fmt == other_fmt: return result
    if not _is_default_hit(field, s, result): return result
    counter[field] += 1
    scoped = _scoped_loose_hit(field, s, other_fmt)
    if scoped: return scoped
    within = _certain_within_format(field, s, other_fmt)
    if within: return within
    pool = _brand_pool_within_format(field, s, BY_ID[result['id']], other_fmt)
    if pool: return pool
    return None

def subset_candidates(idx, tokens):
    """Alias records whose token set is a subset of the string tokens,
    grouped by entry, keeping each entry's largest alias size."""
    if not tokens: return {}
    cand = None
    for tok in tokens:
        hits = idx['by_token'].get(tok, set())
        cand = set(hits) if cand is None else cand | hits
    best = {}
    for ri in cand or ():
        t, eid = idx['records'][ri]
        if t and t <= tokens:
            if eid not in best or len(t) > best[eid]: best[eid] = len(t)
    return best

def _match_with_index(s, idx):
    """-> (entry_id|None, method|None, ambiguous_ids|None)"""
    if not s: return (None, None, None)
    ids = idx['exact'].get(s)
    if ids:
        if len(ids) == 1: return (next(iter(ids)), 'exact', None)
        return (None, 'exact', sorted(ids))
    ids = idx['norm'].get(N(s))
    if ids:
        if len(ids) == 1: return (next(iter(ids)), 'normalized', None)
        return (None, 'normalized', sorted(ids))
    best = subset_candidates(idx, T(s))
    if best:
        top = max(best.values())
        winners = sorted(e for e, n in best.items() if n == top)
        if len(winners) == 1: return (winners[0], 'subset', None)
        return (None, 'subset', winners)
    # reverse subset: the string's tokens are all inside an alias (aliases
    # often carry spec tokens the poster omitted). Smallest such alias wins.
    tokens = T(s)
    if len(tokens) >= 2:
        cand = None
        for tok in tokens:
            hits = idx['by_token'].get(tok, set())
            cand = set(hits) if cand is None else cand & hits
        rev = {}
        for ri in cand or ():
            t, eid = idx['records'][ri]
            if tokens <= t and (eid not in rev or len(t) < rev[eid]):
                rev[eid] = len(t)
        if rev:
            low = min(rev.values())
            winners = sorted(e for e, n in rev.items() if n == low)
            if len(winners) == 1: return (winners[0], 'subset-rev', None)
            return (None, 'subset-rev', winners)
    return (None, None, None)

def match_with_index(s, idx):
    return _match_with_index(s, idx)

def match_field(s, idx, mid_idx, uv_idx):
    """Three-tier field match (P-13). The tier-1 (verified/needs-review)
    index decides first -- a hit OR an ambiguity there is final. A clean
    miss falls through to the tier-2 index (attested/corroborated), whose
    hits report method 'tier-2'; only another clean miss falls through to
    the unverified-tier index (method 'unverified'). Ambiguities surface
    with their tier's method. Returns (entry_id, method, ambiguous_ids,
    tier) with tier in {'tier-1', 'tier-2', 'unverified', None}."""
    eid, method, amb = _match_with_index(s, idx)
    if eid: return (eid, method, None, 'tier-1')
    if amb: return (None, method, amb, 'tier-1')
    eid, method, amb = _match_with_index(s, mid_idx)
    if eid: return (eid, 'tier-2', None, 'tier-2')
    if amb: return (None, 'tier-2', amb, 'tier-2')
    eid, method, amb = _match_with_index(s, uv_idx)
    if eid: return (eid, 'unverified', None, 'unverified')
    if amb: return (None, 'unverified', amb, 'unverified')
    return (None, None, None, None)

def contained_match(s, idx, cats):
    """Best entry of the given categories whose alias appears inside the
    string (normalized containment or token-subset). For composite parts."""
    ns = N(s); tokens = T(s)
    best = {}
    for t, eid in idx['records']:
        if BY_ID[eid]['category'] not in cats or not t: continue
        na = ' '.join(sorted(t))  # not used for containment; token path below
        if t <= tokens:
            if eid not in best or len(t) > best[eid]: best[eid] = len(t)
    if not best: return None
    top = max(best.values())
    winners = [e for e, n in best.items() if n == top]
    return winners[0] if len(winners) == 1 else None

DIM_RE = re.compile(r'\d{2}(?:\.\d+)?\s*(?:mm|×|x)\s*\d{2}|\b\d{2}(?:\.\d+)?\s*mm\b')

def specs_source(s, primary_entry):
    if s and DIM_RE.search(s): return 'poster'
    if primary_entry and primary_entry.get('specs'): return 'catalog'
    return None

def same_product_forms(ids):
    """True when ids are the same brand+product sold in multiple forms."""
    stems = {((BY_ID[i].get('brand') or '').lower(),
              (BY_ID[i].get('product') or BY_ID[i].get('label') or '').lower())
             for i in ids}
    return len(stems) == 1

# ---------------- handle guard H1/H2 (2026-11-18) ----------------
# A handle alias is a short model name ("Dogwood Hybrid"); token-subset
# matching cannot see word attachment, so "Hybrid" in a Briar/badger-boar
# hybrid KNOT ("Dogwood/Briar Hybrid 28mm") was crediting the Dogwood
# Hybrid HANDLE. Design + measured classes:
# catalog/handle_knot_parsing_analysis_2026-11-18.md §6.
# H1: the alias's tokens must all lie in one segment of the string
# (segments split on /, with, w/, in, +, |, then -- NOT " - ", NOT comma).
# H2: no knot noun ({briar, badger, boar, knot}) may intervene between
# the first occurrences of the alias's tokens inside the segment H1
# found. Applies to handle
# entries only: knot/brush aliases are often full poster strings that
# legitimately span separators, so H1 on them would break knot matching.
# The guard only ever REMOVES handle entries from a candidate set, so a
# voided row's selection is exactly the pre-handle selection. Set
# HANDLE_GUARD_ENABLED = False to disable the guard without an edit.
HANDLE_GUARD_ENABLED = True

HANDLE_SEG_RE = re.compile(
    r'\s+w/\s*|\s*/\s*|\s+with\s+|\s+in\s+|\s*\+\s*|\s*\|\s*|\s+then\s+',
    re.I)
HANDLE_KNOT_NOUNS = frozenset({'briar', 'badger', 'boar', 'knot'})

def _handle_alias_token_sets(eid):
    """Token sets a handle entry can match on: its aliases, its canonical
    'brand product' name, and its product name -- the same evidence the
    brush index holds (records come from aliases + canonical; the norm
    index additionally holds unique product-only keys)."""
    e = BY_ID[eid]
    out = []
    for a in (e.get('aliases') or []):
        t = T(a)
        if t: out.append(t)
    brand = e.get('brand') or ''
    prod = e.get('product') or ''
    if brand and prod:
        t = T(brand + ' ' + prod)
        if t: out.append(t)
    if prod:
        t = T(prod)
        if t: out.append(t)
    return out

def _handle_matched_alias(eid, tokens, stage):
    """The alias token set the matcher selected entry `eid` on: largest
    contained alias for subset wins, smallest containing alias for
    subset-rev wins. None when the entry has no such alias (the guard
    then passes -- there is nothing to judge)."""
    sets = _handle_alias_token_sets(eid)
    if stage == 'sub':
        best = None
        for t in sets:
            if t and t <= tokens and (best is None or len(t) > len(best)):
                best = t
        return best
    best = None
    for t in sets:
        if t and tokens <= t and (best is None or len(t) < len(best)):
            best = t
    return best

def _handle_guard_ok(s, eid, alias_toks):
    """H1+H2 for one handle entry against its matched alias token set.
    Only the alias tokens PRESENT in the string are judged, so the same
    check serves subset wins (all alias tokens present) and subset-rev
    wins (a subset present)."""
    if not HANDLE_GUARD_ENABLED or not alias_toks:
        return True
    present = alias_toks & T(s)
    if not present:
        return True
    # H1: all present tokens in one segment. Keep the first passing
    # segment: H2 judges the alias's occurrence inside it.
    seg_lists = [N(seg).split()
                 for seg in HANDLE_SEG_RE.split(s or '') if seg.strip()]
    passing = [sl for sl in seg_lists if present <= set(sl)]
    if not passing:
        return False
    # H2: inside that segment, no knot noun strictly between the first
    # occurrences of the present tokens (alias tokens themselves
    # excluded). Judging the first occurrence is deliberate: a later
    # repeat of a brand token in prose/annotations must not stretch
    # the window across the knot's own words ("Dogwood hybrid brush
    # with 30mm black synth knot | I know it's from Dogwood ...").
    seq = passing[0]
    pos = {}
    for i, t in enumerate(seq):
        if t in present and t not in pos:
            pos[t] = i
    lo, hi = min(pos.values()), max(pos.values())
    return not any(t in HANDLE_KNOT_NOUNS
                   for t in seq[lo + 1:hi] if t not in present)

def _brush_match_with_guard(s):
    """match_with_index(s, BRUSH_INDEX) with voided handle winners
    removed. Same return shape (eid, method, amb). Exact and normalized
    handle wins pass the guard by construction (the string IS the handle
    name: no separators in handle aliases, no knot nouns in them) but
    are still run through it for uniformity."""
    if not s:
        return (None, None, None)
    for idx_key, method in (('exact', 'exact'), ('norm', 'normalized')):
        ids = BRUSH_INDEX[idx_key].get(s if idx_key == 'exact' else N(s))
        if ids:
            ids = [i for i in ids
                   if BY_ID[i]['category'] != 'handle'
                   or _handle_guard_ok(s, i, _handle_matched_alias(i, T(s), 'sub'))]
            if len(ids) == 1:
                return (ids[0], method, None)
            if len(ids) > 1:
                return (None, method, sorted(ids))
            # every candidate voided: fall through to the next stage
    best = subset_candidates(BRUSH_INDEX, T(s))
    if best:
        best = {e: n for e, n in best.items()
                if BY_ID[e]['category'] != 'handle'
                or _handle_guard_ok(s, e, _handle_matched_alias(e, T(s), 'sub'))}
        if best:
            top = max(best.values())
            winners = sorted(e for e, n in best.items() if n == top)
            if len(winners) == 1:
                return (winners[0], 'subset', None)
            return (None, 'subset', winners)
    tokens = T(s)
    if len(tokens) >= 2:
        cand = None
        for tok in tokens:
            hits = BRUSH_INDEX['by_token'].get(tok, set())
            cand = set(hits) if cand is None else cand & hits
        rev = {}
        for ri in cand or ():
            t, eid = BRUSH_INDEX['records'][ri]
            if tokens <= t and (eid not in rev or len(t) < rev[eid]):
                rev[eid] = len(t)
        if rev:
            rev = {e: n for e, n in rev.items()
                   if BY_ID[e]['category'] != 'handle'
                   or _handle_guard_ok(s, e, _handle_matched_alias(e, tokens, 'rev'))}
            if rev:
                low = min(rev.values())
                winners = sorted(e for e, n in rev.items() if n == low)
                if len(winners) == 1:
                    return (winners[0], 'subset-rev', None)
                return (None, 'subset-rev', winners)
    return (None, None, None)

def _contained_handle_guarded(s):
    """contained_match(s, BRUSH_INDEX, ('handle',)) with voided handles
    removed; same single-winner-or-None semantics. Handle-only: knot
    containment is untouched (this helper is never called for knots)."""
    tokens = T(s)
    best = {}
    for t, eid in BRUSH_INDEX['records']:
        if BY_ID[eid]['category'] != 'handle' or not t:
            continue
        if t <= tokens:
            if eid not in best or len(t) > best[eid]:
                best[eid] = len(t)
    if not best:
        return None
    best = {e: n for e, n in best.items()
            if _handle_guard_ok(s, e, _handle_matched_alias(e, tokens, 'sub'))}
    if not best:
        return None
    top = max(best.values())
    winners = [e for e, n in best.items() if n == top]
    return winners[0] if len(winners) == 1 else None

def _match_brush_primary(s):
    empty = {'kind': 'unmatched', 'brush_id': None, 'handle_id': None,
             'knot_id': None, 'series_id': None, 'specs_source': None, 'method': None}
    if not s: return empty
    eid, method, amb = _brush_match_with_guard(s)
    if amb:
        if same_product_forms(amb):
            # same product sold as complete brush and as loose knot (e.g.
            # Maggard Black and White): resolve by the form named, default
            # to the complete brush.
            want = 'knot' if 'knot' in N(s) else 'brush'
            pick = [i for i in amb if BY_ID[i]['category'] == want]
            if len(pick) == 1:
                eid, method = pick[0], method + '+form-default'
                amb = None
        if amb:
            out = dict(empty); out['kind'] = 'ambiguous'; out['method'] = method
            out['ambiguous'] = amb
            return out
    if eid:
        e = BY_ID[eid]
        if eid in SERIES_IDS:
            return {'kind': 'series', 'brush_id': None, 'handle_id': None,
                    'knot_id': None, 'series_id': eid,
                    'specs_source': specs_source(s, e), 'method': method}
        if e['category'] == 'brush':
            return {'kind': 'complete', 'brush_id': eid, 'handle_id': None,
                    'knot_id': None, 'series_id': None,
                    'specs_source': specs_source(s, e), 'method': method}
        if e['category'] == 'knot':
            hid = _contained_handle_guarded(s)
            return {'kind': 'composite' if hid else 'knot_only',
                    'brush_id': None, 'handle_id': hid, 'knot_id': eid,
                    'series_id': None, 'specs_source': specs_source(s, e),
                    'method': method}
        if e['category'] == 'handle':
            kid = contained_match(s, BRUSH_INDEX, ('knot',))
            pe = BY_ID[kid] if kid else e
            return {'kind': 'composite' if kid else 'handle_only',
                    'brush_id': None, 'handle_id': eid, 'knot_id': kid,
                    'series_id': None, 'specs_source': specs_source(s, pe),
                    'method': method}
    # no full-string match: try part containment (composite / part-only)
    kid = contained_match(s, BRUSH_INDEX, ('knot',))
    hid = _contained_handle_guarded(s)
    if kid and kid in SERIES_IDS:
        return {'kind': 'series', 'brush_id': None, 'handle_id': hid,
                'knot_id': None, 'series_id': kid,
                'specs_source': specs_source(s, BY_ID[kid]), 'method': 'contained'}
    if kid or hid:
        pe = BY_ID[kid] if kid else BY_ID[hid]
        return {'kind': 'composite' if (kid and hid) else ('knot_only' if kid else 'handle_only'),
                'brush_id': None, 'handle_id': hid, 'knot_id': kid,
                'series_id': None, 'specs_source': specs_source(s, pe),
                'method': 'contained'}
    return empty

# Exact-vs-subset-rev clauses + brush handle+knot veto (2026-12-09,
# user-approved, simulation first): narrow discriminator clauses for
# the post-match validator's needs-mechanism families. NOT general
# exact-beats-subset (rejected 2026-12-05: 7,112 distinct / 16,917
# rows). Family 1 clauses live in _cluster_exact_veto (simple
# fields) and match_brush clause (1a); family 2 is
# _brush_handle_knot_veto below. Each flag disables its clause
# without an edit. Simulated 2026-12-09 over 215,657 distinct
# 2016-2026 field strings (candidate-restricted per clause:
# exact-lower strings, brush exact-lower with dimension/short
# strings, aftershave pipe/semicolon and comma strings, eau-phrase
# strings; every changed string read): family 1 simple 64
# distinct / 445 rows + brush 57 / 374, family 2 brush veto 192 /
# 1,049, combined brush 234 / 1,373; traps single, previously
# fixed validator strings unchanged (0 of 81).
EXACT_VS_SUBSET_REV_ENABLED = True
BRUSH_HANDLE_KNOT_VETO_ENABLED = True
# 2026-12-11 extensions (user-approved, simulation first): exact-
# cluster precedence shapes the Dec-9 clauses missed. (4a) brush
# tier-2 subset capture resting only on brand+generic knot words
# while the winner is a specific model (slug discriminator absent
# from the string) and the residual names a specific knot/model --
# Dogwood Quartermoon/2BED vs the Matte Black UHD entry, Turn N
# Shave BoBa7/Hawk vs Barber Pole; generic brand-line winners
# (Maggard/Yaqi/Semogue slug = brand) are NOT vetoed, their credit
# is honest brand-level. (4b) brush tier-1 subset-rev foreign-brand
# capture: winner brand absent from the string, the exact lower
# line's brand named in it (Plisson Synthetic vs Maggard Granite,
# Yaqi Timberwolf vs Summer Break). (4c) brush tier-1 subset-rev
# generic string: brand+generic/digit tokens only, unique exact
# tier-2 generic line, winner missing a discriminator (Razor
# Emporium badger, Omega 10081 vs S10081 synthetic). Each flag
# disables its clause without an edit.
BRUSH_TIER2_GENERIC_WITNESS_VETO_ENABLED = True
BRUSH_SUBSET_REV_FOREIGN_BRAND_ENABLED = True
BRUSH_SUBSET_REV_GENERIC_MID_ENABLED = True
_BRUSH_GENERIC = frozenset(
    'synthetic synth badger boar horse mistura silvertip two band '
    'finest pure best super shd fan bulb knot brush shaving handle '
    'resin acrylic wood fibre fiber hair aftershave splash balm soap '
    'shave cream lotion tonic toner serum oil gel milk fragrance '
    'parfum perfume cologne edt edp edc eau toilette post pre '
    'liniment moisturizer blade blades razor safety co company inc '
    'llc ltd the and of for a s as ml oz mm g kg inch sample '
    'samples travel mini set matching de la le di da du pour homme '
    'men man sir'.split())
_BRUSH_DIM_RE = re.compile(r'\b\d{2}(?:\.\d+)?\s*mm\b', re.I)
_BRUSH_SEP_RE = re.compile(r'\bw/\s*|\bwith\b|\s/\s|\sx\s|\s\+\s', re.I)
# Colour/finish words: descriptors, not model names. Used by the (4g)
# gate -- a handle named only by colour ('Maggard Black Handle')
# identifies no knot, while a distinctive handle token ('Lagoon')
# does. Handle materials (butterscotch, tortoise, marble, jade) are
# deliberately NOT here: they are distinctive handle names.
_BRUSH_COLORS = frozenset(
    'black white blue red green brown clear amber ivory grey gray '
    'silver gold chrome copper pink purple orange yellow cream tan '
    'coral teal burgundy rainbow dark light natural'.split())
_BRUSH_MODEL_RE = re.compile(r'^[a-z]\d{1,2}[a-z]?$')
_BRUSH_KNOT_NOUNS = frozenset(
    'knot badger boar synth synthetic fan bulb tip tuxedo silvertip '
    'mistura gelousy quartermoon fullmoon shoat horse'.split())
# 2026-12-16 mech6 p1d: disc-only exclusions for _brush_model_disc.
# These words are not model discriminators even though they appear in
# a winner's product/alias: knot-line names (Snowman IS the model,
# Plissoft the knot line; same Mokasoft), handle materials (the 11126
# IS the Ovangkol wooden brush; Romera Manchurian's handle IS
# imitation horn; the 011842 IS the Premium Faux Jade), number words
# + 'no' (Vulfix No. 41 Three Band), size codes/words ('XL' is the
# 25mm size; 'Short' is the Chubby Scrubby's description), the line
# word 'pro' (the 48/49 ARE the Pro 48/49), 'size' ('Travel Size'
# is a descriptor, not a variant -- Mixed Midget), and apostrophe
# fragments ('li'/'il' from Li'l/L'il). NOT excluded: 'classic'
# (would restore the guessed Classic Silvertip Fibre on bare
# 'Muhle Synth'), 'big' (IS the Big Bruce discriminator), colours
# (C3 Pure Black, B37 Gray Chubby are genuine variants).
_BRUSH_DISC_EXCLUDE = frozenset(
    'plissoft mokasoft wooden horn imitation ivory ebony walnut '
    'maple burl celluloid faux jade three four five six seven eight '
    'nine ten one no xs xl xxl xxxl xxs short long pro size li il'
    .split())

# 2026-12-15 mech6 (4f/4g/brandless): brush subset-rev discriminator
# guards in match_brush (see there). (4f) model discriminator: winner's
# product carries a non-generic token the string omits (Omega Evo ->
# il Duca, RazoRock Bruce -> Big Bruce, RR Plissoft -> Barber Handle
# 24, Varlet XD -> Ranger). (4g) knot discriminator: string names a
# handle and no knot while the winner names a knot type (Maggard Black
# Handle -> synthetic brush). Brandless: a subset-rev capture on a
# string naming no brand at all ('24mm two band badger') is unmatched.
# Simulated 2026-12-15 over 2016-2026 distinct brush strings (see
# work/mech6_sim.py runs).
MODEL_DISCRIMINATOR_BRUSH_ENABLED = True
KNOT_DISCRIMINATOR_BRUSH_ENABLED = True
BRANDLESS_SUBSET_REV_BRUSH_ENABLED = True
# 2026-12-15 mech6 (V1/V2/V4): handle+knot veto extensions in
# match_brush (see there). (V1) tier-1 subset capture on a
# separator-joined handle+knot string yields to the string's own exact
# unverified composite cluster (Q363/Q366/Q367/Q376). (V2) tier-2
# subset-rev capture yields to the exact cluster when the winner's
# product carries a model token the string omits (Q373 Kaylee vs
# Ginny's Joy). (V4) an exact-alias capture on a handle+knot string
# yields to the exact cluster (Q292/Q294; extends the Dec-9 veto,
# which covered subset matches only). Simulated 2026-12-15 over
# 2016-2026 distinct brush strings (see work/mech6_sim.py runs).
TIER1_SUBSET_HANDLE_KNOT_VETO_ENABLED = True
TIER2_SUBSET_REV_EXACT_ENABLED = True
EXACT_ALIAS_HANDLE_KNOT_VETO_ENABLED = True
# 2026-12-16 mech6 p1d: a bare-size unverified cluster ('24mm') is
# never the destination for a string naming a brush brand -- the
# size cluster is a junk magnet for the (4f)/V2 fall-through
# ('Vie-Long 24mm', 'Dogwood 24mm Cashmere', 'Razorock 24mm
# Tuxedo'). A bare size string itself ('24mm') has no brand token
# and is untouched. Simulated 2026-12-16 (see work/mech6_sim.py
# run p1d).
BRUSH_UV_SIZE_CLUSTER_VETO_ENABLED = True

def _brush_handle_knot_veto(s, eid):
    """True when tier-2 brush subset winner `eid` should be vetoed
    in favour of the string's own unique exact unverified cluster:
    (2) handle+knot structure -- a dimension (mm) plus a handle/knot
    separator (w/ / with / /) or knot-model token, with a knot noun
    or knot-model code in the residual the subset capture does not
    explain (Dogwood 28mm DG B9b, Chisel & Hound w/ Turn N Shave
    Tip); or (1d) brand-only witness -- the capture rests solely on
    the winner's brand tokens and the residual carries a model code
    (Turn N Shave L4 vs the Barber Pole entry). The exact-cluster
    requirement is part of the clause: no own line, no veto."""
    uv_ids = BRUSH_UV_INDEX['exact'].get(s)
    if not uv_ids or len(uv_ids) != 1:
        return False
    witness = _witness_tokens(eid, s, 'subset')
    resid = T(s) - witness
    model_resid = any(_BRUSH_MODEL_RE.match(t) for t in resid)
    if EXACT_VS_SUBSET_REV_ENABLED and model_resid and \
            witness <= T(BY_ID[eid].get('brand') or ''):
        return True
    if BRUSH_TIER2_GENERIC_WITNESS_VETO_ENABLED:
        # (4a) generic-witness capture of a specific model: witness
        # is brand+generic knot words only, residual names something
        # specific, and the winner's slug carries a discriminator
        # the string never names (matte/black/uhd, barber/pole,
        # svolaer/aurora). A generic brand-line winner (slug =
        # brand+generic) keeps its honest brand-level credit.
        brand = T(BY_ID[eid].get('brand') or '')
        slug = frozenset(eid.split('/')[-1].split('-'))
        slug_spec = [t for t in slug if t not in _BRUSH_GENERIC
                     and t not in brand and not t.isdigit()
                     and not t.endswith('mm')]
        resid_spec = [t for t in resid if t not in _BRUSH_GENERIC
                      and not t.isdigit() and not t.endswith('mm')]
        if witness and witness <= brand | _BRUSH_GENERIC \
                and resid_spec and slug_spec:
            return True
    if not BRUSH_HANDLE_KNOT_VETO_ENABLED:
        return False
    if not _BRUSH_DIM_RE.search(s) and not _BRUSH_SEP_RE.search(s):
        # 2026-12-15 mech6: a separator-joined handle+knot string
        # (Q273 'Paragon Boar x ...', Q375 'Dogwood / Maggard ...')
        # has handle+knot structure without a dimension; only a string
        # with neither a dimension nor a separator is excluded now.
        return False
    knot_spec = bool(resid & _BRUSH_KNOT_NOUNS) or model_resid
    if _BRUSH_SEP_RE.search(s) and knot_spec:
        return True
    if _BRUSH_SEP_RE.search(s) and any(
            t in _brush_brand_tokens()
            and t not in T(BY_ID[eid].get('brand') or '')
            for t in resid):
        # 2026-12-15 mech6 (Q273 'Paragon Boar x Chisel & Hound
        # Broom Handle'): a separator-joined string whose residual
        # names a second brush maker the winner does not explain is
        # a composite, even when the residual carries no knot noun
        # or model code -- the knot side is named by its brand.
        return True
    return bool(model_resid and T(s) & _BRUSH_KNOT_NOUNS)

_BRUSH_BRAND_TOKENS = set()


# 2026-12-16 mech6 p1e: brand-acronym exclusion in _brush_model_disc
# (flag-gated so the p1e sim can isolate it). A winner's brand acronym
# ('ftc' for Farvour Turn Craft, 'hom' for House of Mammoth) is the
# brand itself, not a model discriminator: the string spells the brand
# out in full, so the acronym in a witness alias adds no information.
# Without this, 'Farvour Turn Craft "Gandalf" 24mm Two-Band' vetoes
# on 'ftc' and falls to unmatched instead of its own Gandalf line.
# A genuine knot/model token ('hmw' = High Mountain White on the
# Elite Honduran Rosewood Burl line) is NOT an acronym and still
# discriminates. Simulated 2026-12-16 over 2016-2026 distinct
# brush strings (see work/mech6_sim.py runs p1e).
BRUSH_DISC_BRAND_ACRONYM_ENABLED = True

def _brand_acronyms(brand):
    """Acronym strings for a brand name: first letters of all brand
    tokens, and first letters of the content tokens (skipping
    connectors/company words). 'Farvour Turn Craft' -> {'ftc'};
    'House of Mammoth' -> {'hom', 'hm'}; 'Barrister and Mann' ->
    {'bam', 'bm'}; single-token brands yield a 1-char acronym the
    disc already excludes by length."""
    toks = [t for t in N(brand or '').split() if len(t) > 1]
    if len(toks) < 2:
        return frozenset()
    full = ''.join(t[0] for t in toks)
    content = [t for t in toks if t not in
               {'and', 'of', 'the', 'co', 'company', 'inc', 'llc', 'ltd'}]
    out = {full}
    if len(content) >= 2:
        out.add(''.join(t[0] for t in content))
    return frozenset(out)


def _brush_model_disc(eid, s, witness=None):
    """Non-generic product tokens the string omits (model discriminator
    for (4f)/V2): the pool is the winner's product tokens plus the
    subset-rev witness-alias tokens when given (unverified-tier
    winners carry a generic product such as 'Badger' and the model
    name lives in the alias -- Wolf Whiskers Ginny's Joy). Excludes
    knot nouns (a handle+size string need not name the knot -- 'AP
    Blue Lagoon Handle w/ 24mm' is the Blue Lagoon Tuxedo), 'model'
    (a catalog-naming word, not a variant -- 'Omega 599' IS the
    599), the winner's brand tokens (and plural variants), single
    chars, digits and sizes, and tokens explained by an
    initial+number abbreviation in the string ('T3' names Trafalgar,
    'CH3' names Chubby 3). 2026-12-16 p1d: also excludes the winner's
    brand_group tokens ('CaYuen Workshop' is the full brand name
    while the brand field is only 'CaYuen') and _BRUSH_DISC_EXCLUDE
    (knot-line names, handle materials, number words, size codes/
    words, the line word 'pro', 'size', apostrophe fragments).
    2026-12-16 p1e: also excludes the winner's brand acronym
    ('ftc' for Farvour Turn Craft, 'hom' for House of Mammoth) when
    BRUSH_DISC_BRAND_ACRONYM_ENABLED -- the acronym IS the brand,
    not a model discriminator."""
    toks = T(s)
    wbrand = T(BY_ID[eid].get('brand') or '')
    wgroup = set((BY_ID[eid].get('brand_group') or '').split('-'))
    wacronyms = _brand_acronyms(BY_ID[eid].get('brand') or '') \
        if BRUSH_DISC_BRAND_ACRONYM_ENABLED else frozenset()
    pool = T(BY_ID[eid].get('product') or '')
    if witness:
        pool = pool | set(witness)
    out = []
    for t in pool - toks:
        if t in _BRUSH_GENERIC or t in _BRUSH_KNOT_NOUNS \
                or t in _BRUSH_DISC_EXCLUDE or t == 'model':
            continue
        if t in wbrand or (t.endswith('s') and t[:-1] in wbrand) \
                or (t + 's') in wbrand:
            continue
        if t in wgroup or (t.endswith('s') and t[:-1] in wgroup) \
                or (t + 's') in wgroup:
            continue
        if t in wacronyms or (t.endswith('s') and t[:-1] in wacronyms):
            continue
        if any(c.isdigit() for c in t) or t.endswith('mm') or len(t) <= 1:
            continue
        if any(2 <= len(u) <= 3 and any(c.isdigit() for c in u)
               and u[0] == t[0] for u in toks):
            continue
        out.append(t)
    return out


def _brush_brand_tokens():
    """Tokens of brush/handle/knot maker brands (lazy cache), for the
    brandless subset-rev guard: single-char tokens and generic words
    excluded, so 'B&M' contributes nothing and '24mm' never counts."""
    if not _BRUSH_BRAND_TOKENS:
        toks = set()
        for e in BY_ID.values():
            if e.get('category') in BRUSH_CATS:
                for t in T(e.get('brand') or ''):
                    if len(t) > 1 and t not in _BRUSH_GENERIC:
                        toks.add(t)
        _BRUSH_BRAND_TOKENS.update(toks)
    return _BRUSH_BRAND_TOKENS


def match_brush(s):
    """Three-tier brush resolution (P-13). Primary brush-parts resolution
    (tier-1) first; a clean 'unmatched' falls through to the tier-2 brush
    entries (attested/corroborated, all complete brushes), then to the
    unverified-tier brush entries. Every result carries its 'tier'."""
    r = _match_brush_primary(s)
    r['tier'] = 'tier-1' if r['kind'] != 'unmatched' else None
    if r['kind'] == 'ambiguous' and r.get('method') == 'subset-rev' \
            and EXACT_VS_SUBSET_REV_ENABLED:
        # 2026-12-09 clause (1a): a tier-1 subset-rev AMBIGUITY (the
        # string names no variant: 'Omega Synthetic') yields to the
        # string's own unique exact lower-tier line. Ambiguity is
        # never forced; the exact cluster is the P-11 line for the
        # bare string. Brush-only (simple-field ambiguities keep
        # their standing dispositions, e.g. bare Old Spice).
        for idx, label in ((BRUSH_MID_INDEX, 'tier-2'),
                           (BRUSH_UV_INDEX, 'unverified')):
            ids = idx['exact'].get(s)
            if ids and len(ids) == 1:
                eid = next(iter(ids))
                return {'kind': 'complete', 'brush_id': eid,
                        'handle_id': None, 'knot_id': None,
                        'series_id': None,
                        'specs_source': specs_source(s, BY_ID[eid]),
                        'method': label, 'tier': label}
            if ids:
                break
    if r['kind'] == 'complete' and r.get('method') == 'subset-rev' \
            and r.get('brush_id') and (
                BRUSH_SUBSET_REV_FOREIGN_BRAND_ENABLED
                or BRUSH_SUBSET_REV_GENERIC_MID_ENABLED):
        # (4b/4c) tier-1 subset-rev HIT vs the string's own unique
        # exact lower line. Foreign-brand: winner brand absent from
        # the string while the exact line's brand is named in it --
        # the capture rests on a knot-type alias of another maker.
        # Generic-mid: string is brand+generic/digit tokens only and
        # the exact tier-2 line is the generic line for that string,
        # while the winner is a variant missing its discriminator.
        # Same-brand specific strings (RazoRock Plissoft, Omega
        # 40033) name their product and are untouched.
        exact_ids = []
        for idx, label in ((BRUSH_MID_INDEX, 'tier-2'),
                           (BRUSH_UV_INDEX, 'unverified')):
            for eid in idx['exact'].get(s) or ():
                exact_ids.append((eid, label))
        if len({e for e, _l in exact_ids}) == 1:
            exact, label = exact_ids[0]
            winner = r['brush_id']
            wbrand = T(BY_ID[winner].get('brand') or '')
            ebrand = T(BY_ID[exact].get('brand') or '')
            toks = T(s)
            missing = _witness_tokens(winner, s, 'subset-rev') - toks
            foreign = BRUSH_SUBSET_REV_FOREIGN_BRAND_ENABLED \
                and wbrand and wbrand.isdisjoint(toks) \
                and ebrand and ebrand <= toks and ebrand != wbrand
            generic_mid = BRUSH_SUBSET_REV_GENERIC_MID_ENABLED \
                and label == 'tier-2' \
                and all(t in ebrand | _BRUSH_GENERIC
                        or any(c.isdigit() for c in t) for t in toks) \
                and any((t not in _BRUSH_GENERIC or t == 'synthetic')
                        and not any(c.isdigit() for c in t)
                        for t in missing)
            if foreign or generic_mid:
                return {'kind': 'complete', 'brush_id': exact,
                        'handle_id': None, 'knot_id': None,
                        'series_id': None,
                        'specs_source': specs_source(s, BY_ID[exact]),
                        'method': label, 'tier': label}
    if r['kind'] == 'complete' and r.get('method') == 'subset-rev' \
            and r.get('brush_id') and BRANDLESS_SUBSET_REV_BRUSH_ENABLED \
            and not (T(s) & _brush_brand_tokens()) and all(
                t in _BRUSH_GENERIC or t in _BRUSH_KNOT_NOUNS
                or any(c.isdigit() for c in t)
                or t.endswith('mm') or len(t) == 1 for t in T(s)):
        # 2026-12-15 mech6 (Q350 '24mm two band badger'): a subset-rev
        # capture on a string naming no brand at all AND composed
        # purely of generic/size tokens -- no product identified.
        # ('SOC Boar' keeps its credit: 'soc' is a distinctive
        # product-line token, not a descriptor.) Return unmatched
        # directly: the tier-2/UV walks would only offer another
        # guessed variant (Yaqi Panda) or generic clusters. Never
        # fires on exact/normalized hits.
        return {'kind': 'unmatched', 'brush_id': None, 'handle_id': None,
                'knot_id': None, 'series_id': None, 'specs_source': None,
                'method': None}
    if r['kind'] == 'complete' and r.get('method') == 'subset-rev' \
            and r.get('brush_id') and (
                MODEL_DISCRIMINATOR_BRUSH_ENABLED
                or KNOT_DISCRIMINATOR_BRUSH_ENABLED):
        # 2026-12-15 mech6 (4f/4g): model/knot discriminator. (4f) the
        # winner's product carries a non-generic, non-digit token the
        # string never names ('il Duca'/'E1857' line, 'Big' in Big
        # Bruce, 'barber' in Barber Handle 24, 'Ranger', 'Lupa
        # Capitolina'): the string names the line, not the variant.
        # (4g) knot discriminator: the string names a handle and no
        # knot, while the winner's product names a knot type
        # ('Maggard Black Handle' -> synthetic brush). With a unique
        # exact lower-tier line, credit it; without one, fall through
        # to the tier-2/UV walks (a generic line or the string's own
        # cluster -- never the guessed variant).
        winner = r['brush_id']
        toks = T(s)
        wprod = T(BY_ID[winner].get('product') or '')
        wbrand = T(BY_ID[winner].get('brand') or '')
        disc = _brush_model_disc(winner, s)
        # (4g) fires only when the string names nothing distinctive
        # about the winner beyond brand+size: a colour-only handle
        # ('Maggard Black Handle') identifies no knot, while a
        # distinctive handle token present in the winner's product
        # ('Lagoon' in the Blue Lagoon Tuxedo) identifies the brush.
        distinctive = [t for t in toks & wprod
                       if t not in _BRUSH_GENERIC
                       and t not in _BRUSH_COLORS and t not in wbrand
                       and not any(c.isdigit() for c in t)
                       and not t.endswith('mm') and len(t) > 1]
        knot_disc = 'handle' in toks and not (toks & _BRUSH_KNOT_NOUNS) \
            and bool((wprod & _BRUSH_KNOT_NOUNS) - toks) \
            and not distinctive
        if (MODEL_DISCRIMINATOR_BRUSH_ENABLED and disc) or \
                (KNOT_DISCRIMINATOR_BRUSH_ENABLED and knot_disc):
            exact_ids = []
            for idx, label in ((BRUSH_MID_INDEX, 'tier-2'),
                               (BRUSH_UV_INDEX, 'unverified')):
                for eid in idx['exact'].get(s) or ():
                    exact_ids.append((eid, label))
            if len({e for e, _l in exact_ids}) == 1:
                exact, label = exact_ids[0]
                if exact != winner:
                    return {'kind': 'complete', 'brush_id': exact,
                            'handle_id': None, 'knot_id': None,
                            'series_id': None,
                            'specs_source': specs_source(s, BY_ID[exact]),
                            'method': label, 'tier': label}
            r = {'kind': 'unmatched', 'brush_id': None, 'handle_id': None,
                 'knot_id': None, 'series_id': None, 'specs_source': None,
                 'method': None}
    if r['kind'] == 'complete' and r.get('method') == 'exact' \
            and r.get('brush_id') and EXACT_ALIAS_HANDLE_KNOT_VETO_ENABLED:
        # 2026-12-15 mech6 (V4, Q292/Q294): an exact-alias capture on
        # a handle+knot composite string yields to the string's own
        # exact unverified composite cluster when the string has
        # handle+knot structure (a knot noun plus a dimension or a
        # separator). The Dec-10 validator decisions aliased these
        # strings to a single knot entry; the Dec-9 veto covered
        # subset matches only, so exact aliases bypassed it. Jim's
        # Dec-15 "build all" approves this extension; the composite
        # cluster is the honest P-11 line.
        uv_ids = BRUSH_UV_INDEX['exact'].get(s)
        if uv_ids and len(uv_ids) == 1:
            uv = next(iter(uv_ids))
            if uv != r['brush_id'] and (T(s) & _BRUSH_KNOT_NOUNS) and \
                    (_BRUSH_DIM_RE.search(s) or _BRUSH_SEP_RE.search(s)):
                return {'kind': 'complete', 'brush_id': uv,
                        'handle_id': None, 'knot_id': None,
                        'series_id': None,
                        'specs_source': specs_source(s, BY_ID[uv]),
                        'method': 'unverified', 'tier': 'unverified'}
    if r['kind'] == 'complete' and r.get('method') == 'subset' \
            and r.get('brush_id') and TIER1_SUBSET_HANDLE_KNOT_VETO_ENABLED:
        # 2026-12-15 mech6 (V1, Q363/Q366/Q367/Q376): a tier-1 subset
        # capture on a separator-joined handle+knot string yields to
        # the string's own exact unverified composite cluster. The
        # subset witness leaves a non-generic handle-side residual
        # (the handle maker the capture does not explain), and a knot
        # noun or knot-model code is present. Returned directly:
        # falling through would strand on a tier-2 ambiguity instead
        # of reaching the cluster.
        uv_ids = BRUSH_UV_INDEX['exact'].get(s)
        if uv_ids and len(uv_ids) == 1:
            uv = next(iter(uv_ids))
            if uv != r['brush_id']:
                witness = _witness_tokens(r['brush_id'], s, 'subset')
                resid = T(s) - witness
                knot = bool(T(s) & _BRUSH_KNOT_NOUNS) or any(
                    any(c.isalpha() for c in t)
                    and any(c.isdigit() for c in t)
                    and not t.endswith('mm') for t in T(s))
                if _BRUSH_SEP_RE.search(s) and knot and any(
                        t not in _BRUSH_GENERIC and not t.isdigit()
                        and len(t) > 1 for t in resid):
                    return {'kind': 'complete', 'brush_id': uv,
                            'handle_id': None, 'knot_id': None,
                            'series_id': None,
                            'specs_source': specs_source(s, BY_ID[uv]),
                            'method': 'unverified', 'tier': 'unverified'}
    if r['kind'] != 'unmatched' or not s: return r
    eid, method, amb = _match_with_index(s, BRUSH_MID_INDEX)
    if eid and method == 'subset-rev' and TIER2_SUBSET_REV_EXACT_ENABLED:
        # mech6 (2026-12-15, V2 generalized): a tier-2 subset-rev
        # capture is a guess too -- a winner whose product or witness
        # alias names a model the string omits is vetoed and the
        # fall-through proceeds (the UV walk resolves it to the
        # string's own exact line or leaves it honest). First form
        # (Q373) required an exact UV line; the generalized form
        # does not.
        if _brush_model_disc(eid, s,
                             _witness_tokens(eid, s, 'subset-rev')):
            eid = None
    if eid and method == 'subset' and _brush_handle_knot_veto(s, eid):
        # 2026-12-09 clause (2): handle+knot string whose tier-2
        # complete-brush credit rests on a subset capture (knot
        # maker's generic entry, mostly) while the string's own
        # exact unverified composite cluster exists. Veto the
        # tier-2 credit; fall through to the exact cluster (the
        # honest P-11 line, P-19/P-26: no handle+knot crediting
        # design). See _brush_handle_knot_veto.
        eid = None
    if eid:
        return {'kind': 'complete', 'brush_id': eid, 'handle_id': None,
                'knot_id': None, 'series_id': None,
                'specs_source': specs_source(s, BY_ID[eid]),
                'method': 'tier-2', 'tier': 'tier-2'}
    if amb:
        out = dict(r); out['kind'] = 'ambiguous'; out['method'] = 'tier-2'
        out['tier'] = 'tier-2'
        out['ambiguous'] = amb
        return out
    eid, method, amb = _match_with_index(s, BRUSH_UV_INDEX)
    if eid and BRUSH_UV_SIZE_CLUSTER_VETO_ENABLED and method != 'exact' \
            and (T(s) & _brush_brand_tokens()):
        # 2026-12-16 mech6 p1d: a bare-size unverified cluster ('24mm',
        # no brand, no product, size-only aliases) is never the
        # destination for a string naming a brush brand -- it is a
        # junk magnet for the (4f)/V2 fall-through. Veto it; the
        # string falls through to unmatched rather than a wrong
        # size credit.
        e = BY_ID[eid]
        if not e.get('brand') and not e.get('product'):
            aliases = e.get('aliases') or []
            if aliases and all(
                    all(t.isdigit() or t.endswith('mm') for t in T(a))
                    for a in aliases):
                eid = None
    if eid:
        return {'kind': 'complete', 'brush_id': eid, 'handle_id': None,
                'knot_id': None, 'series_id': None,
                'specs_source': specs_source(s, BY_ID[eid]),
                'method': 'unverified', 'tier': 'unverified'}
    if amb:
        out = dict(r); out['kind'] = 'ambiguous'; out['method'] = 'unverified'
        out['tier'] = 'unverified'
        out['ambiguous'] = amb
        return out
    return r

# ---------------- run ----------------
CACHES = {f: {} for f in SIMPLE_FIELDS}
BRUSH_CACHE = {}

def _tier_outcomes(f, v):
    """Per-tier certain outcomes for `v` in precedence order, using
    match_field's labeling conventions: a list of result dicts (hit or
    ambiguity) or None per tier [tier-1, tier-2, unverified]. Each
    outcome also carries 'inner' (the raw _match_with_index method:
    exact/normalized/subset/subset-rev) so the caller can order by
    match strength; 'inner' is stripped before anything is cached or
    reported, so output labels are unchanged."""
    out = []
    for idx, label in ((INDEXES[f], 'tier-1'), (MID_INDEXES[f], 'tier-2'),
                       (UV_INDEXES[f], 'unverified')):
        eid, method, amb = _match_with_index(v, idx)
        m = method if label == 'tier-1' else label
        if eid: out.append({'id': eid, 'method': m, 'tier': label,
                            'inner': method})
        elif amb: out.append({'ambiguous': amb, 'method': m, 'tier': label,
                              'inner': method})
        else: out.append(None)
    return out

# Cluster-exact veto (2026-12-05, user-approved): a unique exact alias
# on a lower-tier entry vetoes a higher-tier subset/subset-rev hit ONLY
# when a discriminator clause shows the subset hit captures a different
# product (dupe/clone marker with foreign head brand; dash-brand
# foreign prefix; fragrance flanker subset-rev with tier-2
# corroboration). This is deliberately NOT general exact-beats-subset:
# the unrefined rule demoted verified products to their own clusters
# (rejected 2026-10-28). Simulated 2026-12-05 over 2016-2026 distinct
# strings: 151 distinct / 399 rows changed, vs 7,112 / 16,917 for
# unrefined exact-lower-beats-subset. Set
# EXACT_CLUSTER_VETO_ENABLED = False to disable without an edit.
EXACT_CLUSTER_VETO_ENABLED = True
# 2026-12-11: (4d) brand-only subset-rev hit vs exact bare line
# (see _exact_vs_subset_rev_clause); (4e) disposable-generic veto:
# 'Bic Disposable' is brand+format only, the subset-rev winners are
# variants missing their discriminator (Sensitive, Metal), and a
# generic disposable line subset-claims the format word -- credit
# the generic line, never a guessed variant. Disposable-only: the
# same shape for lotion/blade strings (CeraVe Lotion, Merkur Blade)
# is an accepted subset-rev credit and is NOT demoted.
BRAND_ONLY_SUBSET_REV_EXACT_ENABLED = True
DISPOSABLE_GENERIC_VETO_ENABLED = True
# 2026-12-15 mech6 (S2/S3): whole-string guards in _base_result (see
# there). (S2) bare material descriptor: a subset capture resting on a
# single material token with the winner's brand absent ('Super Platinum'
# -> Gillette Platinum, Q266) leaves the string uncredited (P-11
# ambiguous). (S3) subset-rev capture resting on alias descriptor words
# outside the winner's own brand+product ('Moisturizing sunscreen' ->
# CeraVe SPF lotion, Q317) likewise. Simulated 2026-12-15 over
# 2016-2026 distinct strings (see work/mech6_sim.py runs).
BARE_MATERIAL_DESCRIPTOR_VETO_ENABLED = True
SUBSET_REV_DESCRIPTOR_VETO_ENABLED = True
# 2026-12-06 extensions (user-approved, simulation first): (d)
# prototype-residual clause -- 'prototype' in the residual of a subset
# capture vetoes to the unique exact lower-tier cluster (a prototype
# is not the production product it subset-matches); (a2) clone-clause
# parenthetical stripping -- a clone/dupe reference inside parentheses
# ('RASASI Hawas Ice (Paco Rabanne Invictus Aqua clone)') must not put
# the winner brand in the head naming the actual maker. Each is
# separately flag-gated; set False to disable without an edit.
# Simulated 2026-12-06 over 178,688 distinct 2016-2026 field strings:
# prototype 7 distinct / 10 rows, clone-paren 2 / 3, all changed
# strings read; every demotion is a prototype/clone naming its own
# exact cluster.
PROTOTYPE_VETO_ENABLED = True
CLONE_PAREN_VETO_ENABLED = True
# 2026-12-15 mech6 (a3): dupe/clone marker with a brandless winner
# (Q297 'Strike Gold Shave - Old Ironsides Old Spice And Brut Dupe':
# subset capture rests on bare 'Brut' of a brandless cluster while the
# head names Strike Gold and the residual carries 'dupe'). Vetoes to
# the unique exact lower-tier cluster. Simulated 2026-12-15 over
# 2016-2026 distinct strings (see work/mech6_sim.py runs).
DUPE_BRANDLESS_VETO_ENABLED = True
_VETO_GENERIC = frozenset(
    'aftershave splash balm soap shaving shave cream lotion tonic '
    'toner serum oil gel milk fragrance parfum perfume cologne edt '
    'edp edc eau toilette post pre liniment moisturizer blade blades '
    'razor safety co company inc llc ltd the and of for a s as ml oz '
    'mm g kg inch sample samples travel mini set matching de la le di '
    'da du pour homme men man sir'.split())
_VETO_MARKERS = frozenset({'dupe', 'dup', 'clone', 'knockoff', 'inspired'})

def _veto_generic(tok):
    return tok in _VETO_GENERIC or len(tok) == 1 or \
        any(ch.isdigit() for ch in tok)


# 2026-12-16 mech6 p1d: strip hashtag tokens from witnesses (see
# _witness_tokens). Flag-gated so the p1d sim can isolate it.
WITNESS_HASHTAG_STRIP_ENABLED = True


def _witness_tokens(eid, v, inner):
    """Alias/canonical token set the subset/subset-rev hit rests on:
    largest contained set for subset, smallest containing set for
    subset-rev; aliases in catalog order, canonical last, first
    max/min wins. 2026-12-16 mech6 p1d (WITNESS_HASHTAG_STRIP_ENABLED):
    hashtag tokens ('#TANGLED' in an alias) are not product words and
    are stripped from the witness, so a tag never counts as a model
    discriminator the string omits (Vie-Long 24mm)."""
    e = BY_ID[eid]
    cands = list(e.get('aliases') or ())
    if e.get('brand') and e.get('product'):
        cands.append(f"{e['brand']} {e['product']}")
    toks = T(v)
    best = None
    for a in cands:
        ta = T(a)
        if not ta:
            continue
        if WITNESS_HASHTAG_STRIP_ENABLED:
            tags = {m.group(1).lower()
                    for m in re.finditer(r'#([A-Za-z0-9_]+)', a)}
            ta = ta - tags
            if not ta:
                continue
        if inner == 'subset' and ta <= toks:
            if best is None or len(ta) > len(best):
                best = ta
        elif inner == 'subset-rev' and toks <= ta:
            if best is None or len(ta) < len(best):
                best = ta
    return best or frozenset()

_MATERIAL_TOKENS = frozenset(
    'stainless platinum steel chrome carbon titanium nickel coated'
    .split())
# (S3) descriptor set: generic format words + material tokens + the
# skincare descriptors (a moisturizer/SPF string names no product).
_S3_DESCRIPTOR = _VETO_GENERIC | _MATERIAL_TOKENS | frozenset(
    'moisturizing moisturising sunscreen sunscreens spf sunblock'.split())
_VERSION_RE = re.compile(r'\b\d+\.\d+\b')

def _exact_vs_subset_rev_clause(f, v, r, exact):
    """2026-12-09 family-1 discriminator clauses: a unique exact
    lower-tier claim beats a subset-rev hit/ambiguity ONLY when
    (1b) brand+generic -- the string is brand plus generic format
    words only ('Cetaphil moisturizer', 'Speick cream') and the
    witness is missing a discriminator token, so the subset-rev
    winner is a guessed variant and the exact cluster is the P-11
    bare line; (1c) version conflict -- the string's X.Y version
    differs from every winner's product version ('Green Cult 1.1'
    vs GC 2.0); or (1e) material discriminator -- exact tier-2
    same-brand line, the winner's product carries a material token
    the string omits and the string's product token is not in the
    winner's product ('Gillette Winning' vs Winner Stainless,
    'Dorco HQ' vs ST300)."""
    toks = T(v)
    winners = [r['id']] if 'id' in r else r['ambiguous']
    brand_toks = frozenset().union(*(
        T(BY_ID[w].get('brand') or '') for w in winners))
    exact_e = BY_ID[exact['id']]
    ebrand = T(exact_e.get('brand') or '')
    missing = frozenset().union(*(
        _witness_tokens(w, v, 'subset-rev') - toks for w in winners))
    # (1c) version conflict
    svers = set(_VERSION_RE.findall(v))
    if svers:
        wvers = set()
        for w in winners:
            wvers |= set(_VERSION_RE.findall(
                BY_ID[w].get('product') or ''))
            wvers |= set(_VERSION_RE.findall(w))
        if wvers and svers.isdisjoint(wvers):
            return True
    # (1b) brand + generic format words only; (4d, 2026-12-11)
    # brand-only hit: rest empty, the string names no product at
    # all, so a subset-rev variant guess yields to the exact bare
    # line ('Blutt Rasur' vs BR-1, bare maker soaps). Hit only --
    # bare ambiguities keep their standing dispositions (bare Old
    # Spice is Jim's pending decision, never pre-empted here).
    brand = brand_toks | ebrand
    rest = toks - brand
    generic = _VETO_GENERIC | {'synthetic', 'fiber', 'fibre'}
    if (rest or ('id' in r and BRAND_ONLY_SUBSET_REV_EXACT_ENABLED)) \
            and toks & brand and all(t in generic for t in rest):
        disc_generic = (generic - {'men', 'man', 'homme'}) | {'original'}
        if any(t not in disc_generic and not t.isdigit()
               for t in missing):
            return True
    # (1e) material discriminator, exact tier-2 same-brand
    if 'id' in r and exact['tier'] == 'tier-2' and ebrand and \
            ebrand <= brand_toks:
        prod = T(BY_ID[r['id']].get('product') or '')
        if (prod & _MATERIAL_TOKENS) - toks and (toks - brand_toks) - prod:
            return True
    return False

def _cluster_exact_veto(f, v, outcomes, base_idx):
    """Apply the cluster-exact veto loop starting at outcomes[base_idx].
    Returns (result, vetoed). Ambiguities and exact/normalized hits are
    never vetoed; a veto re-selects from the remaining outcomes in tier
    order, recursively. Normalized-only lower claims do not trigger."""
    if not EXACT_CLUSTER_VETO_ENABLED or base_idx is None:
        r = outcomes[base_idx] if base_idx is not None else None
        return r, False
    if loose_match(v, LOOSE_INDEXES[f]):
        return outcomes[base_idx], False
    toks = T(v)
    vetoed = False
    i = base_idx
    while i < len(outcomes):
        r = outcomes[i]
        if not r:
            i += 1
            continue
        if r.get('inner') not in ('subset', 'subset-rev') or \
                ('id' not in r and r.get('inner') != 'subset-rev'):
            return r, vetoed
        exact = [o for o in outcomes[i + 1:]
                 if o and 'id' in o and o.get('inner') == 'exact'
                 and o['id'] != r.get('id')]
        if len({o['id'] for o in exact}) != 1:
            return r, vetoed
        exact = exact[0]
        if r['inner'] == 'subset-rev' and EXACT_VS_SUBSET_REV_ENABLED \
                and _exact_vs_subset_rev_clause(f, v, r, exact):
            vetoed = True
            i += 1
            continue
        if 'id' not in r:
            return r, vetoed
        winner = BY_ID[r['id']]
        brand_toks = T(winner.get('brand') or '')
        witness = _witness_tokens(r['id'], v, r['inner'])
        residual = toks - witness
        missing = witness - toks
        clause = False
        if r['inner'] == 'subset':
            # (a) dupe/clone marker in the residual, winner brand
            # absent from the head naming the actual maker.
            markers = residual & _VETO_MARKERS
            if markers:
                if ' - ' in v:
                    head = T(v.split(' - ', 1)[0])
                else:
                    seq = N(v).split()
                    cut = min(seq.index(mk) for mk in markers
                              if mk in seq)
                    head = frozenset(seq[:cut])
                if brand_toks and brand_toks.isdisjoint(head):
                    clause = True
                elif CLONE_PAREN_VETO_ENABLED and brand_toks:
                    # (a2) The winner brand reaches the head only via a
                    # parenthetical clone reference: strip parenthetical
                    # groups and recompute the head naming the actual
                    # maker. Require every winner-brand token to sit
                    # inside parentheses, so a brand named in the open
                    # string still blocks the veto.
                    paren_toks = frozenset().union(*(
                        T(g) for g in re.findall(r'\(([^)]*)\)', v))) \
                        if '(' in v else frozenset()
                    stripped = re.sub(r'\([^)]*\)', ' ', v)
                    if ' - ' in stripped:
                        shead = T(stripped.split(' - ', 1)[0])
                    else:
                        seq = N(stripped).split()
                        cuts = [seq.index(mk) for mk in markers
                                if mk in seq]
                        shead = frozenset(seq[:min(cuts)]) if cuts \
                            else frozenset(seq)
                    if brand_toks <= paren_toks and \
                            brand_toks.isdisjoint(shead) and shead:
                        clause = True
            # (d) prototype residual: the string names a prototype of
            # the subset-captured product; the unique exact lower-tier
            # cluster is the prototype's own line (P-23-adjacent: never
            # credit the production entry). 'prototype' must be in the
            # residual, i.e. not part of the witness the capture rests
            # on, so a product actually named Prototype is untouched.
            if not clause and PROTOTYPE_VETO_ENABLED and \
                    'prototype' in residual:
                clause = True
            # (a3) dupe/clone marker with a BRANDLESS winner (2026-12-15
            # mech6, Q297): the subset capture rests on a bare generic
            # token ('Brut') of a brandless cluster while the head names
            # a different maker ('Strike Gold Shave') and the residual
            # carries a dupe/clone marker. The winner has no brand to
            # be foreign to the head, so clause (a) can never fire; the
            # marker + a non-generic head is the same signal. Vetoes to
            # the unique exact lower-tier cluster (the string's own
            # line). Set DUPE_BRANDLESS_VETO_ENABLED = False to disable.
            if not clause and DUPE_BRANDLESS_VETO_ENABLED and \
                    markers and not brand_toks and head and any(
                        t not in _VETO_GENERIC and not t.isdigit()
                        for t in head):
                clause = True
            # (b) dash-brand foreign prefix: winner brand absent from
            # the whole string, first dash segment is a foreign brand
            # prefix, witness sits after it. Composite separators
            # excluded (those are P-25's job).
            if not clause and brand_toks and brand_toks.isdisjoint(toks) \
                    and not any(sep in v for sep in
                                (';', '|', ' + ', ' / ', ',')):
                parts = v.split(' - ')
                if len(parts) >= 2:
                    first = T(parts[0])
                    rest = T(' - '.join(parts[1:]))
                    if 1 <= len(first) <= 3 and witness <= rest and \
                            all(t in residual or _veto_generic(t)
                                for t in first) and \
                            any(t in residual and not _veto_generic(t)
                                for t in first):
                        clause = True
        elif f == 'fragrance':
            # (c) fragrance flanker subset-rev: a non-generic,
            # non-brand product token is missing, the string names the
            # product core, and tier-2 corroborates the exact claim
            # (attested exact, or tier-2 subset with generic-only
            # residual). Fragrance-only: other fields' rev pools are
            # finish/spec-descriptor demotions (P-17/P-22 attributes).
            prod_toks = T(winner.get('product') or '')
            core = prod_toks - brand_toks
            corroborated = exact['tier'] == 'tier-2'
            if not corroborated and len(outcomes) > 1:
                t2 = outcomes[1]
                if t2 and 'id' in t2 and t2.get('inner') == 'subset':
                    w2 = _witness_tokens(t2['id'], v, 'subset')
                    corroborated = all(
                        _veto_generic(t) for t in toks - w2)
            if corroborated and core & toks and any(
                    t in prod_toks and t not in brand_toks
                    and not _veto_generic(t) for t in missing):
                clause = True
        if not clause:
            return r, vetoed
        vetoed = True
        i += 1
    return None, vetoed

def _base_result(f, v):
    """Context-free (string-only) match result for a simple field,
    cached per string: {'id', 'method', 'tier'} | {'ambiguous', ...} |
    None."""
    if v not in CACHES[f]:
        outcomes = _tier_outcomes(f, v)
        # Strong-first selection (exact-across-tiers fix, 2026-10-28):
        # an exact/normalized claim at ANY tier beats a subset/
        # reverse-subset claim at a HIGHER tier -- but ONLY when the
        # strong claim is on a REAL (curated) entry. Clusters (ids
        # starting 'unverified/') are unprocessed harvest artifacts:
        # their verbatim strings must NOT outrank a higher-tier real
        # inference. The unrefined version of this rule (any strong
        # claim) was A/B'd the same day and REJECTED: 24,698 changed
        # resolutions, 23,359 of them demoting verified products to
        # their own clusters (e.g. verified Sea Spice Lime losing to
        # its cluster). Within a strength group, tier order still
        # decides, so same-method tier precedence (verified >
        # attested > unverified) is untouched. A strong ambiguity
        # counts only when every candidate is real.
        def _real_strong(r):
            if not r or r.get('inner') not in ('exact', 'normalized'):
                return False
            ids = [r['id']] if 'id' in r else (r.get('ambiguous') or [])
            return bool(ids) and all(
                not i.startswith('unverified/') for i in ids)
        base_idx = next((i for i, r in enumerate(outcomes)
                         if _real_strong(r)), None)
        if base_idx is None:
            base_idx = next((i for i, r in enumerate(outcomes) if r), None)
        base, vetoed = _cluster_exact_veto(f, v, outcomes, base_idx)
        if DISPOSABLE_GENERIC_VETO_ENABLED and not vetoed and base \
                and 'id' in base and base.get('inner') == 'subset-rev' \
                and 'disposable' in T(v):
            # (4e) brand+disposable only, variant discriminator
            # missing, generic disposable line below: demote to it.
            brand = T(BY_ID[base['id']].get('brand') or '')
            missing = _witness_tokens(base['id'], v, 'subset-rev') - T(v)
            if T(v) - brand <= {'disposable'} and any(
                    t not in _VETO_GENERIC and not t.isdigit()
                    for t in missing):
                for o in outcomes[base_idx + 1:]:
                    if o and 'id' in o and o.get('inner') == 'subset' \
                            and _witness_tokens(o['id'], v, 'subset') \
                            == frozenset({'disposable'}):
                        base, vetoed = o, True
                        break
        # 2026-12-15 mech6 (S2/S3): two whole-string guards that leave a
        # string uncredited (base = None) rather than crediting a guessed
        # product. Neither fires on exact/normalized hits or ambiguities,
        # and a declared loose alias still governs (checked below, since
        # vetoed stays False here).
        if not vetoed and base and 'id' in base:
            _btoks = T(v)
            if BARE_MATERIAL_DESCRIPTOR_VETO_ENABLED and \
                    base.get('inner') == 'subset' and len(_btoks) <= 2:
                # (S2) bare material descriptor (Q266 'Super Platinum'):
                # the whole capture rests on a single material token
                # ('Platinum') and the winner's brand is nowhere in the
                # string -- the descriptor alone identifies no product
                # (Gillette Platinum vs Zorrik Super Platinum, ...).
                _wit = _witness_tokens(base['id'], v, 'subset')
                _wbrand = T(BY_ID[base['id']].get('brand') or '')
                if len(_wit) == 1 and next(iter(_wit)) in _MATERIAL_TOKENS \
                        and _wbrand and _wbrand.isdisjoint(_btoks):
                    base = None
            elif SUBSET_REV_DESCRIPTOR_VETO_ENABLED and \
                    f == 'aftershave' and \
                    base.get('inner') == 'subset-rev':
                # (S3) brandless generic-descriptor subset-rev (Q317
                # 'Moisturizing sunscreen' -> CeraVe SPF lotion):
                # the winner's brand is nowhere in the string AND every
                # string token is a format/material/descriptor word --
                # the string names no brand and no product, only
                # descriptors. Digits and single-char tokens do NOT
                # count as descriptors: product codes ('D-503', '42',
                # 'Pre 63') and initialisms ('Y/R/P') tokenize that
                # way and are distinctive identifiers, not descriptors
                # (sim p1b caught all four). 'Matching Balm' does fire:
                # it is context-dependent ("the matching balm"), never
                # a specific product.
                _we = BY_ID[base['id']]
                _own_brand = T(_we.get('brand') or '')
                if _own_brand.isdisjoint(_btoks) and _btoks and all(
                        t in _S3_DESCRIPTOR for t in _btoks):
                    base = None
        eid = base.get('id') if base else None
        if vetoed:
            # Veto destination is final: no loose/bare-decisive
            # post-passes may resurrect the vetoed capture.
            result = base
        elif eid and explicit_certain_id(v, f) == eid:
            # Explicit exact/normalized identification: certain, final.
            result = base
        else:
            # P-15: a declared loose alias governs its string over
            # subset/reverse-subset inference, ambiguities, and misses.
            # Only an explicit certain identification (handled above)
            # outranks it.
            loose = loose_match(v, LOOSE_INDEXES[f])
            if loose: result = loose
            elif eid and _bare_decisive(f, v, eid):
                # Bare-decisive capture: the winning hit rests solely
                # on a bare-brand record. A specific identification of
                # the same string at a lower tier outranks it (the
                # tier-1 subset pre-emption behind "Kai Captain
                # Sharpblade" landing on the DE Kai entry). A specific
                # lower-tier HIT outranks a lower-tier ambiguity (the
                # "Sapphoo Red" strings: a tier-2 Kai-cluster ambiguity
                # must not shadow the Sapphoo cluster's own record).
                # The rescue scans tiers BELOW the selected base (not
                # merely positions after the first outcome): a weak
                # higher-tier outcome the new selection already passed
                # over must not rescue against the strong base.
                better = None
                held_amb = None
                for r in outcomes[base_idx + 1:]:
                    if not r: continue
                    if 'id' in r:
                        if _bare_decisive(f, v, r['id']): continue
                        better = r
                        break
                    # An ambiguity counts only if at least one
                    # candidate identifies the string specifically;
                    # an ambiguity composed solely of bare-brand
                    # records (e.g. the two Kai clusters' {kai} tie)
                    # is the same bare capture wearing a tie.
                    if held_amb is None and any(
                            not _bare_decisive(f, v, c)
                            for c in r['ambiguous']):
                        held_amb = r
                result = better if better is not None else \
                    (held_amb if held_amb is not None else base)
            elif base: result = base
            else: result = None
        # Strip the selection-only 'inner' key: output schema unchanged.
        CACHES[f][v] = ({k: val for k, val in result.items()
                         if k != 'inner'} if result else None)
    return CACHES[f][v]

# ---------------- P-25: composite split ----------------
# A field string joining two or more products ("Alum block; B&M
# Paganini's Violin", "Snake Bite; Stirling Unscented Balm") splits at
# match time so each part matches its own entry; dataset rows are never
# modified and each matched part counts as one use of its product.
# Separator set + guard G0-G6 per
# catalog/multi_item_field_analysis_2026-11-16.md §5/§8 (user-approved
# revised design, 2026-11-16). Nothing splits in brush. A row failing
# any guard clause stays whole (safe miss) and keeps its ordinary
# whole-string result. Set SPLIT_ENABLED = False to disable splitting
# without an edit.
SPLIT_ENABLED = True

# G0 demotion (2026-11-19, user-approved): a guard-passing split on the
# clean joins '|' and ';' may override a whole exact/normalized match
# (G0). G0 stays in force for ' / ' and ' + ', which occur inside
# brand/product names. The demotion applies when the string contains a
# demoted separator; G0 is then skipped for every separator in the
# string (the A/B'd form). Set G0_DEMOTION_ENABLED = False to disable
# the demotion without an edit (G0 then applies to every separator,
# as before).
G0_DEMOTION_ENABLED = True
_G0_DEMOTED_SEPS = frozenset((r'\|', r';'))

SPLIT_SEPARATORS = {
    # Per field, in try order: '|' and ';' are the cleanest joins (rarely
    # inside a product name); ' / ' and ' + ' occur inside brand/product
    # names (Barrister + Mann, Tallow + Steel, collab 'A / B'); ' then '
    # last. A value is split on ONE separator at a time -- splitting on
    # all of them at once would cut brand names apart ('Barrister + Mann
    # ... | ...' split on '+' yields the non-product part 'Barrister').
    # Among separators that pass the guard, the split with the most
    # resolved parts wins, then the strongest weakest method.
    'razor': [r'\|', r';', r'\s+then\s+'],
    'blade': [r'\|', r';', r'\s/\s', r'\s\+\s', r'\s+then\s+'],
    'soap': [r'\s/\s', r'\s\+\s'],
    'aftershave': [r'\|', r';', r'\s/\s', r'\s\+\s'],
    'fragrance': [r';', r'\s\+\s'],
}

_MD_LINK_RE = re.compile(r'\[([^\]]*)\]\([^)]*\)')
_URL_RE = re.compile(r'https?://\S+')
_STRIKE_RE = re.compile(r'~~.*?~~')

def _p25_preprocess(s):
    """Guard preprocessing, before any splitting: HTML-unescape, strip
    ~~strikethrough~~ segments (a retraction, not a product), reduce
    markdown links to their text, strip bare URLs (they carry / and //)."""
    if not s: return ''
    s = html.unescape(s)
    s = _STRIKE_RE.sub(' ', s)
    s = _MD_LINK_RE.sub(r'\1', s)
    s = _URL_RE.sub(' ', s)
    return re.sub(r'\s+', ' ', s).strip()

# G0b: trailing format words posters append from trythatsoap link text.
_G0B_FORMAT_WORDS = ('aftershave splash', 'aftershave balm', 'shaving soap',
                     'eau de toilette', 'eau de parfum', 'eau de cologne',
                     'shave soap', 'shaving cream', 'post shave',
                     'aftershave', 'soap', 'splash', 'balm', 'cologne',
                     'edt', 'edp', 'edc', 'cream', 'lotion', 'tonic',
                     'serum', 'oil', 'gel', 'milk', 'fragrance', 'parfum',
                     'perfume', 'toner')
_G0B_RE = re.compile(
    r'\s+-\s+(' + '|'.join(sorted(_G0B_FORMAT_WORDS, key=len, reverse=True)) +
    r')\s*$', re.IGNORECASE)

_P25_G0_CACHE = {}

def _p25_whole_is_product(f, s):
    """G0/G0b: the unsplit value exact- or normalized-matches a tier-1
    or tier-2 entry (hit or ambiguity), as-is or with a trailing format
    word stripped. True -> do not split."""
    key = (f, s)
    if key in _P25_G0_CACHE: return _P25_G0_CACHE[key]
    hit = False
    for cand in (s, _G0B_RE.sub('', s).strip()):
        if not cand: continue
        outcomes = _tier_outcomes(f, cand)
        for out in outcomes[:2]:
            if out and out.get('inner') in ('exact', 'normalized'):
                hit = True
                break
        if hit: break
    _P25_G0_CACHE[key] = hit
    return hit

# G5 routine-phrase junk (dropped, not counted as products) and G6
# additive junk. Normalized comparison; bare sizes (6/8) are junk too
# (a size fragment, never a product on its own).
_P25_JUNK = {
    'cold water rinse', 'cold water splash', 'cold rinse', 'cold water',
    'warm water rinse', 'hot water rinse', 'water rinse', 'rinse',
    'leftover lather', 'extra lather',
    'first pass', 'second pass', 'third pass', 'fourth pass',
    'touchup', 'touch up', 'cleanup', 'clean up',
    'pass 1', 'pass 2', 'pass 3', 'pass 4',
}
_P25_SIZE_RE = re.compile(r'^\d+/\d+$')
_P25_ADDITIVE_RE = re.compile(r'frost drops?|terrorade', re.IGNORECASE)

def _p25_is_junk(part):
    if not part: return True
    if _P25_ADDITIVE_RE.search(part): return True
    if _P25_SIZE_RE.match(part.strip()): return True
    return N(part) in _P25_JUNK

_P25_PART_CACHE = {}

def _p25_rev_via_composite(f, eid, var):
    """True when a part's subset-rev resolution on `eid` rests on a
    composite alias: the smallest alias/canonical key of the entry
    containing the part's tokens itself carries a separator. Composite
    aliases are harvested whole field strings (analysis §9); a part's
    tokens sitting inside one is not evidence the part IS that product
    (e.g. 'PAA - Tea Party 508 balm' reverse-matches the Spearhead
    Heather entry through its harvested alias 'Spearhead - Heather AS;
    PAA - Tea Party 508 balm'). Comma is NOT in the list: it is a
    legitimate product-name character ('Stirling - I, Rich Moose')."""
    toks = T(var)
    if not toks: return False
    e = BY_ID[eid]
    cands = list(e.get('aliases') or ())
    if e.get('brand') and e.get('product'):
        cands.append(f"{e['brand']} {e['product']}")
    best = None
    for a in cands:
        ta = T(a)
        if toks <= ta:
            if best is None or len(ta) < len(T(best)):
                best = a
    if best is None: return False
    return any(s in best for s in (';', '|', ' + ', ' / ', ' then '))

# G3 alum carve-out (2026-11-19, user-approved): waive the G3 3-token
# floor when the part names a specific alum brand and its subset-rev hit
# lands on that brand's alum-block entry. Bare 'Alum' never waives
# (P-24): with no brand token in the part there is nothing to waive on.
# Set G3_ALUM_CARVEOUT_ENABLED = False to disable without an edit.
G3_ALUM_CARVEOUT_ENABLED = True

def _p25_alum_carveout(eid, var):
    """True when a part variant names a specific alum brand (the hit
    entry's brand tokens are all in the part) and the subset-rev hit
    lands on that brand's alum-block entry (product names alum)."""
    if not G3_ALUM_CARVEOUT_ENABLED:
        return False
    e = BY_ID.get(eid)
    if not e or not e.get('brand'):
        return False
    if 'alum' not in T(var):
        return False
    if not set(T(e['brand'])) <= set(T(var)):
        return False
    return 'alum' in T(e.get('product') or '')

# G3 brand-missing waiver (2026-12-16 mech6 S2c, Jim ruled 2026-12-15):
# a 2-token subset-rev part whose witness is missing only brand/format
# words resolves (Q349 'Thayers lavender' -> Lavender Facial, missing
# 'facial'; Q316 'Indigo - Balm' -> HoM Indigo, missing 'hom' = brand
# acronym). Flag-gated; simulated 2026-12-16.
G3_BRAND_MISSING_WAIVER_ENABLED = True

def _g3_waiver_token(eid, t):
    """True when a witness token missing from a 2-token subset-rev part
    is not a discriminator. Always: generic/format tokens. When
    G3_BRAND_MISSING_WAIVER_ENABLED: winner brand tokens, brand acronym
    ('hom' for House of Mammoth, 'ftc' for Farvour Turn Craft), and
    'facial' (a format word, Thayers Facial Toner). A scent/model token
    missing from the part still blocks the waiver. 2026-12-16 mech6
    s2b: a digit-bearing token is a model/size/code discriminator
    ('6c', 'd503', '100ml'), never waivable -- the waiver let 'R2
    plate'/'plate R1' resolve to Rockwell 6C by waiving the model
    token '6c'."""
    if S2B_WAIVER_DIGIT_BLOCK_ENABLED and any(ch.isdigit() for ch in t):
        return False
    if _veto_generic(t):
        return True
    if not G3_BRAND_MISSING_WAIVER_ENABLED:
        return False
    if t == 'facial':
        return True
    e = BY_ID.get(eid) or {}
    if t in T(e.get('brand') or ''):
        return True
    return t in _brand_acronyms(e.get('brand') or '')

# Residue split fallback (2026-12-05, user-approved): split parts that
# fail the tier-1/2 walk get narrow additional routes -- alum ambiguity
# fallback ported from the comma path (Q006734 class), explicit-
# normalized preference inside a normalized ambiguity (synthesized
# canonical keys must not shadow a unique explicit alias), declared
# loose aliases, unverified-tier exact/normalized, generic-brand
# fallback for same-brand ambiguities (bare Thayer's / Nivea Balm ->
# the brand's generic line, never a guessed variant), trailing
# format-abbreviation strip (A/S, AS, EdT...), and a 2-token
# subset-rev waiver when the witness's missing tokens are generic only
# (DG Original -> DG Original AS). Plus partial split in
# _p25_try_split: >=2 resolved parts + product-like residue on a
# demoted separator ('|' / ';') splits with the residue recorded
# uncredited, instead of crediting one part as the whole string.
# Set RESIDUE_SPLIT_FALLBACK_ENABLED = False to disable without an edit.
RESIDUE_SPLIT_FALLBACK_ENABLED = True
# 2026-12-07 extensions (user-approved, simulation first): (e) guarded
# lotion rescue -- a 'lotion' part in the aftershave field cross-
# rescues to fragrance ONLY with no tier-1/2 aftershave hit or
# ambiguity and an exact/normalized-unique fragrance claim (the naive
# lotion token steals Clubman After Shave Lotion composites from the
# verified aftershave entry to its fragrance sibling; the guard is
# what makes it safe); (f) exact/normalized unverified part beats a
# composite-alias subset-rev -- the clean-miss gate on the unverified
# exact/normalized route also passes when every tier-1/2 outcome is a
# subset-rev resting on a harvested composite alias (Ginger's Garden
# unscented balm blocked by a Ghost Town Barber composite alias);
# (g) 'kolonia' format word -- cross-category rescue for exact/
# normalized-unique fragrance parts including the unverified tier
# (Agua de Kolonia 1800). Each separately flag-gated; set False to
# disable without an edit. Simulated 2026-12-07 over 178,722 distinct
# 2016-2026 field strings (candidate-restricted: lotion/kolonia token
# strings, and strings with a part passing the clause-(f) gate; every
# changed string read): lotion 29 distinct / 36 rows (Piver Pompeia/
# Reve d'Or/Heliotrope Blanc, Siete Machos, 1 Suave -- no Clubman
# theft), clause (f) 32 / 66 (30 Ginger's Garden unscented balm +
# 2 Tallow + Steel Root Beer parts, all to their own exact unverified
# entry), kolonia 4 / 5 (all Kolonia 1800); combined 65 / 107, traps
# single, previously fixed validator strings unchanged.
GUARDED_LOTION_RESCUE_ENABLED = True
UNVERIFIED_EXACT_VS_COMPOSITE_REV_ENABLED = True
KOLONIA_RESCUE_ENABLED = True
# 2026-12-09 extensions (user-approved, simulation first): partial-
# split gaps from the post-match validator. (3a) whole-credit-
# preserved partial: a pipe/semicolon partial split may proceed
# even when the whole string exact/tier-2 matches, provided that
# whole credit is itself one of the resolved parts (Thayer's
# Concoction + CeraVe pipes crediting generic CeraVe alone;
# aftershave field only);
# (3b) duplicate collapse: two parts resolving to the same entry
# (HAGS Megalodon splash + balm) collapse to one part instead of
# failing G2 when residue is present; (3c) comma partial split:
# comma composites with >=1 exact/normalized part and product-like
# residue split with residue recorded (Thayers Lavender + Zingari
# Sego Balm, whose bare Sego identity is unpinned; aftershave
# field and exactly two parts only, whole credit preserved); (3d) eau-phrase
# UV rescue: an 'eau de parfum/toilette' part cross-rescues to an
# exact unverified fragrance entry (345 Rabbit Hole EdP). Each
# separately flag-gated; set False to disable without an edit.
# Simulated 2026-12-09 (candidate restriction as above, every
# changed string read): (3a) 498 distinct / 1,083 rows, credit
# same-or-added only; (3b) 115 / 249; (3c) 701 / 974 (549 same-
# credit, 97 added, 55 composite-cluster-to-part); (3d) 3 / 3.
# 2026-12-16 mech6 (S2b, Jim ruled 2026-12-15): G4 exact/normalized
# relief -- a part over the 80-char prose cap that exact/normalized-
# resolves uniquely is a product name, not prose (Q331 Good Oleo part,
# 90 chars, resolves normalized to its UV cluster). Flag-gated;
# simulated 2026-12-16.
P25_G4_EXACT_RELIEF_ENABLED = True
# 2026-12-16 mech6 (S2f, Jim ruled 2026-12-15): '+' partial split -- the
# P-25 partial (one resolved part + product-like residue) also fires on
# the '+' separator (Q321 Clubman + Dove Hydra Cream residue). G0
# (whole-is-product) still protects '+' product names: 'Tallow + Steel'
# is an exact whole product, so it never reaches the partial. Flag-gated;
# simulated 2026-12-16.
P25_PLUS_PARTIAL_ENABLED = True
# 2026-12-16 mech6 (S2l, Jim ruled 2026-12-15): blade pipe partial --
# the whole-credit preservation extends to blade, so a pipe partial
# fires when the whole credit (Loi Titanium / Blue Bird) IS a resolved
# part (Q337-Q340). Flag-gated; simulated 2026-12-16.
BLADE_PIPE_PARTIAL_PRESERVED_ENABLED = True
# 2026-12-16 mech6 (S2a, Jim ruled 2026-12-15): same-entry dedupe also
# applies with NO residue (Q304 Leviathan, Q305 Seville, Q330 Timmermann:
# splash+toner+balm parts of one aftershave entry collapse to a single
# part, so G2 distinctness judges the rest). Previously the dedupe ran
# only when residue existed. Flag-gated; simulated 2026-12-16.
P25_SAME_ENTRY_DEDUPE_ENABLED = True
PARTIAL_WHOLE_PRESERVED_ENABLED = True
PARTIAL_DEDUPE_ENABLED = True
COMMA_PARTIAL_SPLIT_ENABLED = True
EAU_PHRASE_UV_RESCUE_ENABLED = True
# 2026-12-11 extensions (user-approved, simulation first):
# (5a) whole witness inside a RESOLVED part: a pipe/semicolon
# partial may proceed when the whole tier-2 credit's witness lies
# in a part that resolved to a different (more specific) entry --
# 'Clubman | DG liniment | CeraVe Daily Moisturizing' whole-credits
# generic CeraVe, the CeraVe part resolves to the moisturising
# lotion, the other parts stay visible residue. (5b) razor pipe
# partial: the Dec-9 whole-preserved partial was aftershave-only;
# razor pipe composites with the whole witness in a residue part
# split the same way (Bengall | Ti Efficient). (5c) comma/ampersand
# partial: aftershave two-part comma or ' & ' composite where both
# parts resolve via the residue routes and the whole subset
# witness spans both parts (Thayer's Witch Hazel + Stirling
# Unscented Balm whole-crediting Thayers Unscented, a variant
# neither part names). Each flag disables its clause.
PARTIAL_WHOLE_IN_RESOLVED_ENABLED = True
RAZOR_PIPE_PARTIAL_ENABLED = True
COMMA_AMP_PARTIAL_ENABLED = True
_GENERIC_ALUM_ID = 'unverified/aftershave/alum'
_FORMAT_STRIP_RE = re.compile(
    r'[\s\-]*(?:a/s|as|edt|edp|edc|splash|aftershave)\s*$', re.IGNORECASE)

_GENERIC_BRAND_INDEX = {}

def _generic_brand_index(f, toks):
    """Product-less brand entries for field f, indexed by each brand
    token; candidates are those sharing a token with the part."""
    if f not in _GENERIC_BRAND_INDEX:
        idx = {}
        for e in merged:
            if e.get('category') != f or e.get('product') \
                    or not e.get('brand'):
                continue
            if e.get('status') not in ('attested', 'corroborated',
                                       'unverified'):
                continue
            for t in T(e['brand']):
                idx.setdefault(t, []).append(e)
                idx.setdefault(t.rstrip('s'), []).append(e)
        _GENERIC_BRAND_INDEX[f] = idx
    seen, out = set(), []
    for t in toks:
        for e in _GENERIC_BRAND_INDEX[f].get(t, ()):
            if e['id'] not in seen:
                seen.add(e['id'])
                out.append(e)
    return out

def _residue_generic_brand(f, var):
    """Generic-brand fallback: a product-less brand entry (attested/
    corroborated/unverified) whose alias tokens sit inside the part
    with generic-only residue. Unique largest alias wins."""
    toks = frozenset(t.rstrip('s') for t in T(var) if t.rstrip('s'))
    if not toks:
        return None
    best = None
    for e in _generic_brand_index(f, toks):
        brand_toks = frozenset(t.rstrip('s') for t in T(e['brand']))
        if not brand_toks or not brand_toks <= toks:
            continue
        for a in list(e.get('aliases') or ()) + [e['brand']]:
            if any(sep in a for sep in (';', '|', ' + ', ' / ', ',')):
                continue
            ta = frozenset(t.rstrip('s') for t in T(a))
            if not ta or not ta <= toks:
                continue
            if not all(_veto_generic(t) or t == 'concoction'
                       for t in toks - ta):
                continue
            if not all(t in brand_toks or _veto_generic(t) for t in ta):
                continue
            tier = 'tier-2' if e['status'] in ('attested', 'corroborated') \
                else 'unverified'
            slug = frozenset(t.rstrip('s') for t in
                             e['id'].split('/')[-1].split('-'))
            # 2026-12-16 mech6 s2d: a composite ('... splash and balm')
            # or sample/tester entry is not a generic line -- its slug
            # passes the literal generic test only because conjunction
            # / sample words are generic. Brand-name 'and' (Barrister
            # and Mann) is exempted.
            if S2B_GENERIC_ROUTE_COMPOSITE_FILTER_ENABLED and (
                    ('and' in slug and 'and' not in brand_toks) or
                    slug & {'sample', 'tester'}):
                continue
            if slug <= brand_toks:
                slug_score = 2
            elif all(t in brand_toks or _slug_generic(t)
                     or t in ('witchazel', 'witch', 'hazel')
                     for t in slug):
                slug_score = 1
            else:
                continue  # composite/annotation cluster, not generic
            uses = (e.get('attestation') or {}).get('uses') or 0
            cand = (len(ta), slug_score, uses, e['id'], tier)
            if best is None or cand[:3] > best[:3]:
                best = cand
            elif cand[:3] == best[:3] and cand[3] != best[3]:
                best = (best[0], best[1], best[2], None, None)
    if best and best[3]:
        return {'id': best[3], 'method': 'subset', 'tier': best[4]}
    return None

def _only_composite_rev_block(f, var):
    """True when at least one tier-1/2 outcome for `var` is a
    subset-rev hit resting on a composite alias and there is no other
    tier-1/2 hit or ambiguity (clause (f) gate)."""
    seen = False
    for idx in (INDEXES[f], MID_INDEXES[f]):
        eid, method, amb = _match_with_index(var, idx)
        if amb:
            return False
        if eid:
            if method != 'subset-rev' or \
                    not _p25_rev_via_composite(f, eid, var):
                return False
            seen = True
    return seen

def _residue_resolve_part(f, part, variants, whole=None):
    """Narrow residue routes for a split part the tier-1/2 walk left
    unresolved. Returns {'id','method','tier'} or None. `whole` is the
    full field string the part came from (None fails open for the
    s2b whole-dependent checks)."""
    if not RESIDUE_SPLIT_FALLBACK_ENABLED:
        return None
    for var in variants:
        # Alum ambiguity fallback (P-24): tier-1 ambiguity composed
        # solely of branded alum blocks -> generic alum line.
        if 'alum' in T(var):
            eid, method, amb = _match_with_index(var, INDEXES[f])
            if amb and all('alum' in (BY_ID[a].get('product') or '').lower()
                           for a in amb):
                eid2, m2, amb2 = _match_with_index(var, MID_INDEXES[f])
                if eid2 == _GENERIC_ALUM_ID:
                    return {'id': eid2, 'method': m2, 'tier': 'tier-2'}
        # Explicit-normalized preference: a normalized ambiguity where
        # exactly one candidate carries the string as an explicit
        # normalized alias resolves to that candidate.
        for idx, label in ((INDEXES[f], 'tier-1'),
                           (MID_INDEXES[f], 'tier-2'),
                           (UV_INDEXES[f], 'unverified')):
            eid, method, amb = _match_with_index(var, idx)
            if amb and method == 'normalized':
                explicit = [a for a in amb
                            if a in idx['explicit_norm'].get(N(var), ())]
                if len(set(explicit)) == 1:
                    return {'id': explicit[0], 'method': 'normalized',
                            'tier': label}
        # Same-brand ambiguity -> the brand's generic line (never a
        # guessed variant): Thayers Rose Toner / bare Thayer's.
        eid, method, amb = _match_with_index(var, INDEXES[f])
        if amb:
            brands = {BY_ID[a].get('brand') for a in amb}
            if len(brands) == 1 and None not in brands:
                r = _residue_generic_brand(f, brands.pop())
                if r:
                    return r
        # Tier-1/2 subset hit with generic-only residual (comma path:
        # 'matching LGC balm' -> Le Grand Chypre).
        for idx, label in ((INDEXES[f], 'tier-1'),
                           (MID_INDEXES[f], 'tier-2')):
            eid, method, amb = _match_with_index(var, idx)
            if eid and method == 'subset':
                witness = _witness_tokens(eid, var, 'subset')
                if witness and any(not _veto_generic(t) for t in witness) \
                        and all(_veto_generic(t) for t in T(var) - witness):
                    return {'id': eid, 'method': method, 'tier': label}
            # 2026-12-16 mech6 s2d: a tier-1 subset-rev eid is a guess
            # the main walk already rejected (G3 floor / composite) --
            # it must not shadow a tier-2 subset claim ('CeraVe
            # Moisturizer' -> skincare/cerave). Any other tier-1 hit
            # or ambiguity still ends the walk.
            if amb or (eid and (method != 'subset-rev' or
                    not S2B_RESIDUE_SUBSET_T2_FALLTHROUGH_ENABLED)):
                break
        # Clean miss at tier-1/2 gates the weaker routes below: they
        # must never override a tier-1/2 ambiguity.
        clean_miss = all(
            not any(_match_with_index(var, idx))
            for idx in (INDEXES[f], MID_INDEXES[f]))
        # Declared loose alias (P-15) as a split part. Blade/razor
        # excluded: split parts have no P-14 pair context.
        if f not in ('blade', 'razor'):
            loose = loose_match(var, LOOSE_INDEXES[f])
            if loose and _split_part_token_ok(f, var, loose['id'], whole):
                return {'id': loose['id'], 'method': 'loose-alias',
                        'tier': loose['tier'], 'probabilistic': True}
        # Unverified-tier exact/normalized part (clean miss only, or
        # -- 2026-12-07 clause (f) -- when every tier-1/2 outcome is
        # a subset-rev resting on a composite alias: that capture is
        # a harvested whole-string artifact, not evidence the part
        # is that product, so it must not block the part's own exact
        # unverified claim. Any other tier-1/2 hit or ambiguity, and
        # any subset-rev on a genuine alias, still blocks).
        eid, method, amb = _match_with_index(var, UV_INDEXES[f])
        if eid and method in ('exact', 'normalized') and (
                clean_miss or (
                    UNVERIFIED_EXACT_VS_COMPOSITE_REV_ENABLED
                    and _only_composite_rev_block(f, var))) \
                and _split_part_token_ok(f, var, eid, whole):
            return {'id': eid, 'method': method, 'tier': 'unverified'}
        # Unverified subset part with brand/generic-only residual
        # ('Declaration Grooming - Liniment Balm' -> generic
        # Declaration line; scent unspecified, never guessed).
        if clean_miss and eid and method == 'subset':
            witness = _witness_tokens(eid, var, 'subset')
            brand_toks = T(BY_ID[eid].get('brand') or '')
            if witness and any(not _veto_generic(t) for t in witness) \
                    and T(var) & {'liniment', 'balm', 'splash', 'toner',
                                  'serum', 'oil', 'lotion', 'cream'} \
                    and all(t in brand_toks or _veto_generic(t)
                            for t in T(var) - witness):
                return {'id': eid, 'method': method, 'tier': 'unverified'}
        # Generic-brand fallback (same-brand ambiguity / bare brand).
        r = _residue_generic_brand(f, var)
        if r:
            return r
        # Trailing format-abbreviation strip, then tier-1/2 walk.
        stripped = _FORMAT_STRIP_RE.sub('', var).strip(' -')
        if clean_miss and stripped and stripped != var:
            for idx, label in ((INDEXES[f], 'tier-1'),
                               (MID_INDEXES[f], 'tier-2')):
                eid, method, amb = _match_with_index(stripped, idx)
                if eid:
                    if method == 'subset-rev' and (
                            len(T(stripped)) < 3
                            or _p25_rev_via_composite(f, eid, stripped)):
                        break
                    if method in ('exact', 'normalized') and \
                            not _split_part_token_ok(f, stripped, eid,
                                                     whole):
                        break
                    return {'id': eid, 'method': method, 'tier': label}
                if amb:
                    break
        # 2-token subset-rev waiver: witness missing generic only
        # (2026-12-16 mech6 S2c: extended by the G3 brand-missing
        # waiver -- _g3_waiver_token also accepts winner brand tokens,
        # brand acronym, and 'facial' when the flag is on).
        if len(T(var)) == 2:
            for idx, label in ((INDEXES[f], 'tier-1'),
                               (MID_INDEXES[f], 'tier-2')):
                eid, method, amb = _match_with_index(var, idx)
                if eid and method == 'subset-rev' and \
                        not _p25_rev_via_composite(f, eid, var):
                    witness = _witness_tokens(eid, var, 'subset-rev')
                    if witness and all(_g3_waiver_token(eid, t)
                                       for t in witness - T(var)) \
                            and _g3_waiver_corroborated(eid, whole) \
                            and _split_part_ident_ok(f, var, eid):
                        # 2026-12-16 mech6 s2d: the ident check is part
                        # of the waiver -- a bare descriptor ('Standard
                        # Head') whose missing witness tokens are
                        # waivable brand tokens still names no product.
                        return {'id': eid, 'method': method, 'tier': label}
                    break
                if amb or eid:
                    break
    return None

def _cross_category_part(f, part):
    """Cross-category rescue: an EdT/EdP/cologne part in the aftershave
    field (or splash/balm part in fragrance) that is exact/normalized
    unique in its home category resolves there, tagged by category.
    Exact/normalized only; format word required. 2026-12-07: clause
    (e) guarded 'lotion' trigger (no tier-1/2 aftershave hit or
    ambiguity; fragrance tier-1/2 only) and clause (g) 'kolonia'
    trigger (exact/normalized-unique fragrance part, unverified tier
    included)."""
    if not RESIDUE_SPLIT_FALLBACK_ENABLED:
        return None
    toks = T(part)
    guarded = False
    if f == 'aftershave' and toks & {'edt', 'edp', 'edc', 'cologne',
                                     'extrait', 'parfum'}:
        home = 'fragrance'
    elif f == 'aftershave' and KOLONIA_RESCUE_ENABLED and \
            'kolonia' in toks:
        home = 'fragrance'
    elif f == 'aftershave' and GUARDED_LOTION_RESCUE_ENABLED and \
            'lotion' in toks:
        home = 'fragrance'
        guarded = True
    elif f == 'fragrance' and toks & {'splash', 'balm', 'liniment'}:
        home = 'aftershave'
    else:
        return None
    if guarded and any(any(_match_with_index(part, idx))
                       for idx in (INDEXES[f], MID_INDEXES[f])):
        return None
    tiers = [(INDEXES[home], 'tier-1'), (MID_INDEXES[home], 'tier-2')]
    if home == 'fragrance' and KOLONIA_RESCUE_ENABLED and \
            'kolonia' in toks:
        tiers.append((UV_INDEXES[home], 'unverified'))
    if home == 'fragrance' and EAU_PHRASE_UV_RESCUE_ENABLED and \
            any(ph in N(part) for ph in
                ('eau de parfum', 'eau de toilette')):
        # (3d) full eau phrase names the format unambiguously; the
        # exact unverified fragrance line may claim the part.
        tiers.append((UV_INDEXES[home], 'unverified'))
    for idx, label in tiers:
        eid, method, amb = _match_with_index(part, idx)
        if eid and method in ('exact', 'normalized'):
            return {'id': eid, 'method': method, 'tier': label,
                    'category': home}
        if eid or amb:
            return None
    return None

def _p25_resolve_part(f, part, whole=None):
    """Resolve one split part through the tier-1/2 walk (match_field
    semantics: a tier-1 hit-or-ambiguity is final, else tier-2; no loose
    aliases, no P-14). Tries the part as-is, then with trailing
    parenthetical groups removed, then truncated at the first ' ('.
    Returns {'id','method','tier'} or None. G3: a part whose winning
    resolution is reverse-subset only needs >=3 tokens. `whole` is the
    full field string (None fails open for the s2b whole-dependent
    checks); it is part of the cache key because the token rule and
    the waiver corroboration depend on it."""
    key = (f, part, whole)
    if key in _P25_PART_CACHE: return _P25_PART_CACHE[key]
    result = _cross_category_part(f, part.strip())
    if result and not _split_part_token_ok(f, part.strip(),
                                           result['id'], whole):
        result = None
    if result:
        _P25_PART_CACHE[key] = result
        return result
    p = part.strip()
    variants = [p]
    no_paren = re.sub(r'\s*\([^)]*\)\s*$', '', p).strip()
    if no_paren and no_paren != p: variants.append(no_paren)
    trunc = p.split(' (', 1)[0].strip()
    if trunc and trunc != p and trunc not in variants: variants.append(trunc)
    for var in variants:
        for idx, label in ((INDEXES[f], 'tier-1'), (MID_INDEXES[f], 'tier-2')):
            eid, method, amb = _match_with_index(var, idx)
            if eid:
                # 2026-12-16 mech6 s2b: a subset/subset-rev guess at
                # tier-1 must not shadow an exact/normalized identity
                # at tier-2 ('Feather pro' -> featherbpro, not DE
                # Hi-Stainless via the bare 'Feather' alias).
                if method in ('subset', 'subset-rev') and \
                        S2B_CROSS_TIER_NORMALIZED_ENABLED:
                    _e2, _m2 = _dict_hit(var, MID_INDEXES[f])
                    if _e2 and _m2 in ('exact', 'normalized') and \
                            _split_part_token_ok(f, var, _e2, whole):
                        result = {'id': _e2, 'method': _m2,
                                  'tier': 'tier-2'}
                        break
                # 2026-12-16 mech6 s2b: an exact/normalized hit on a
                # bare scent/format word does not carry the split
                # (_split_part_token_ok); try the next variant.
                if method in ('exact', 'normalized') and \
                        not _split_part_token_ok(f, var, eid, whole):
                    break
                _floor = len(T(var)) < 3 and not _p25_alum_carveout(eid, var)
                if method == 'subset-rev' and (
                        _floor or _p25_rev_via_composite(f, eid, var)):
                    # G3 token floor (waived by the alum carve-out for a
                    # brand-named alum part), or the rev hit rests on a
                    # composite alias (§9): try the next variant.
                    break
                # 2026-12-16 mech6 s2d: a subset-rev part must retain
                # an identifying token of the winner (brand/acronym/
                # product); a bare descriptor ('Standard Head') names
                # no product and must not carry a split.
                if method == 'subset-rev' and \
                        not _split_part_ident_ok(f, var, eid):
                    break
                # 2026-12-16 mech6 s2e: a split part never resolves to
                # an unverified digit-only entry ('2', '16') -- a
                # stats-line count is not a product. Replaces the
                # s2d full-split quality check for this case (that
                # check demoted 3,147 legit credits and is disabled).
                if S2B_DIGIT_WINNER_BLOCK_ENABLED and \
                        _entry_is_digit_only(eid):
                    break
                result = {'id': eid, 'method': method, 'tier': label}
                break
            if amb:
                break  # ambiguity at this tier is final for this variant
        if result: break
    if not result:
        result = _residue_resolve_part(f, p, variants, whole)
    _P25_PART_CACHE[key] = result
    return result

def _p25_try_split(f, v, whole):
    """P-25 composite split for field `f`, value `v`. `whole` is the
    whole-string result already computed (or None). Returns a split
    result {'split': [{'id','method','tier','part'}, ...],
    'method': 'composite-split', 'tier': best part tier} or None.
    Guard G0-G6 in order; any failure leaves the string whole."""
    if not SPLIT_ENABLED or f not in SPLIT_SEPARATORS or not v:
        return None
    if whole and whole.get('method') in ('loose-alias', 'author-scoped'):
        return None  # whole string already identified as one product
    pv = _p25_preprocess(v)
    # G0 demotion: skip the G0 check when the string contains a demoted
    # separator ('|' or ';'). Otherwise G0/G0b applies as before.
    _demoted = G0_DEMOTION_ENABLED and any(
        sep in _G0_DEMOTED_SEPS and re.search(sep, pv, re.IGNORECASE)
        for sep in SPLIT_SEPARATORS[f])
    if not _demoted and _p25_whole_is_product(f, pv):  # G0/G0b
        return None
    # Try one separator at a time (a separator inside a brand name must
    # not cut the string -- see SPLIT_SEPARATORS). Among the separators
    # that pass the guard, prefer the most resolved parts, then the
    # strongest weakest method, then try order.
    strength = {'exact': 4, 'normalized': 3, 'subset': 2, 'subset-rev': 1,
                'loose-alias': 1, 'whole-preserved': 1}
    best = None
    for sep_pat in SPLIT_SEPARATORS[f]:
        if not re.search(sep_pat, pv, re.IGNORECASE):
            continue
        parts = [p.strip() for p in re.split(sep_pat, pv, flags=re.IGNORECASE)]
        parts = [p for p in parts if p]
        if len(parts) < 2:
            continue
        resolved = []
        residue = []
        ok = True
        for part in parts:
            if _p25_is_junk(part):  # G5/G6: dropped, not a product
                continue
            r = _p25_resolve_part(f, part, v)  # G1 + G3
            if len(part) > 80 and not (  # G4: prose cap; 2026-12-16
                    P25_G4_EXACT_RELIEF_ENABLED and r and  # mech6 S2b:
                    r['method'] in ('exact', 'normalized')):
                ok = False
                break
            if not r:
                residue.append(part)
                continue
            r = dict(r)
            r['part'] = part
            resolved.append(r)
        if not ok or not resolved:
            continue
        if (residue or S2B_TWOPASS_FULL_SPLIT_ENABLED) and (
                S2B_P25_PARTIAL_QUALITY_ENABLED or
                S2B_BRAND_CONFLICT_ENABLED):
            # 2026-12-16 mech6 s2b two-pass: a partial split's resolved
            # parts are re-checked before the partial gate -- a
            # subset/subset-rev part failing the shared quality guard
            # (a guessed variant: 'B&M *Nocturne* splash' -> b-m-l-l-c,
            # 'Declaration Grooming *Sellout* splash' -> the bare
            # Declaration line, '15' from '15/32') or a part sitting
            # inside a different brand named in the whole string
            # ('Duke Cannon Aftershave' -> Noble Otter) becomes residue
            # instead of credit. 2026-12-16 mech6 s2d: the check was
            # extended to full splits (no residue) -- the exemption
            # let the splash-and-balm generic capture ('Stirling Deep
            # Blue Sea'), the Noble Otter balm-sample capture, and the
            # stats-line number capture ('2'/'16') through as full
            # splits although their quality is False -- but the
            # extension demoted 3,147 legit credits vs 198 gained and
            # is DISABLED (S2B_TWOPASS_FULL_SPLIT_ENABLED = False).
            # The generic captures are fixed at the source by F1 and
            # the number capture by the digit-winner block (s2e).
            kept, moved = [], []
            for r in resolved:
                if S2B_BRAND_CONFLICT_ENABLED and \
                        _split_part_brand_conflict(f, r['part'], r, v):
                    moved.append(r['part'])
                    continue
                if S2B_P25_PARTIAL_QUALITY_ENABLED and \
                        r['method'] in ('subset', 'subset-rev') and \
                        not _split_part_quality_ok(f, r['part'], r):
                    moved.append(r['part'])
                    continue
                kept.append(r)
            resolved, residue = kept, residue + moved
            if not resolved:
                continue
        if residue:
            # Partial split (residue fallback): only on demoted
            # separators ('|' / ';'), product-like residue (short, not
            # prose), and the whole string is not itself an exact/
            # normalized product. Residue is recorded uncredited; the
            # resolved parts no longer credit one product as the whole
            # string. A single resolved part still splits: its credit
            # is unchanged from the whole-string subset capture, and
            # the residue becomes visible instead of absorbed.
            _wit = _witness_tokens(whole['id'], v, 'subset') \
                if whole and whole.get('id') else frozenset()
            _preserved = PARTIAL_WHOLE_PRESERVED_ENABLED \
                and whole and whole.get('id') and (
                    (f == 'aftershave' and (
                        whole['id'] in [r['id'] for r in resolved]
                        or (_wit and any(_wit <= T(rp)
                                         for rp in residue))
                        or (PARTIAL_WHOLE_IN_RESOLVED_ENABLED and _wit
                            and any(_wit <= T(r['part'])
                                    for r in resolved))))
                    or (f == 'razor' and RAZOR_PIPE_PARTIAL_ENABLED
                        and _wit
                        and any(_wit <= T(rp) for rp in residue))
                    or (f == 'blade'  # 2026-12-16 mech6 S2l: blade
                        and BLADE_PIPE_PARTIAL_PRESERVED_ENABLED  # pipe
                        and whole['id'] in [r['id'] for r in resolved]))
            # Partial split (S2f 2026-12-16 mech6): also fires on '+'
            # (P25_PLUS_PARTIAL_ENABLED) -- G0 still protects '+' product
            # names, so only genuine composites reach here.
            _demoted_sep = sep_pat in _G0_DEMOTED_SEPS or \
                (P25_PLUS_PARTIAL_ENABLED and sep_pat == r'\s\+\s')
            if not RESIDUE_SPLIT_FALLBACK_ENABLED or \
                    not _demoted_sep or \
                    any(len(T(p)) > 12 for p in residue) or \
                    (whole and whole.get('method')
                     in ('exact', 'normalized', 'tier-2')
                     and not _preserved):
                continue
        elif len(resolved) < 2:
            continue
        if residue and whole and whole.get('id') and \
                whole['id'] not in [r['id'] for r in resolved]:
            # Whole-credit preservation: the whole-string credit's
            # witness lies inside one residue part (or it is in that
            # part's ambiguity set) -- keep it as a resolved part
            # rather than losing status-quo credit to the split.
            witness = _witness_tokens(whole['id'], v, 'subset')
            for rp in list(residue):
                amb_ids = []
                for idx in (INDEXES[f], MID_INDEXES[f]):
                    amb_ids += _match_with_index(rp, idx)[2] or []
                if (witness and witness <= T(rp)) or \
                        whole['id'] in amb_ids:
                    resolved.append({'id': whole['id'],
                                     'method': 'whole-preserved',
                                     'tier': whole.get('tier', 'tier-1'),
                                     'part': rp})
                    residue.remove(rp)
                    break
        if residue and PARTIAL_DEDUPE_ENABLED and \
                len({r['id'] for r in resolved}) != len(resolved):
            # (3b) splash+balm parts of one entry collapse to a
            # single part; G2 distinctness then judges the rest.
            seen_ids, deduped = set(), []
            for r in resolved:
                if r['id'] not in seen_ids:
                    seen_ids.add(r['id'])
                    deduped.append(r)
            resolved = deduped
        elif not residue and P25_SAME_ENTRY_DEDUPE_ENABLED and \
                PARTIAL_DEDUPE_ENABLED and \
                len({r['id'] for r in resolved}) != len(resolved):
            # (3b2) 2026-12-16 mech6 S2a: same-entry dedupe with NO
            # residue (Q304/Q305/Q330 pipe strings: Leviathan/Seville/
            # Timmermann splash+toner+balm parts of one aftershave
            # entry collapse, so the split can fire with the other
            # products). Flag-gated; simulated 2026-12-16.
            seen_ids, deduped = set(), []
            for r in resolved:
                if r['id'] not in seen_ids:
                    seen_ids.add(r['id'])
                    deduped.append(r)
            resolved = deduped
        if not residue and len(resolved) < 2:
            # 2026-12-16 mech6 s2b: a same-entry dedupe that leaves a
            # single part with no residue is not a split -- it is a
            # wrapper around the whole-string credit ('Feather pro |
            # Feather Pro' collapsing to one featherbpro part). The
            # string stays whole; a one-part split is only a split
            # when residue stays visible.
            continue
        ids = [r['id'] for r in resolved]
        if len(set(ids)) != len(ids):  # G2: all entries distinct
            continue
        rank = (len(resolved), -len(residue),
                1 if sep_pat in _G0_DEMOTED_SEPS else 0,
                min(strength[r['method']] for r in resolved))
        if best is None or rank > best[0]:
            tier = 'tier-1' if any(r['tier'] == 'tier-1' for r in resolved) \
                else ('tier-2' if any(r['tier'] == 'tier-2'
                                      for r in resolved) else 'unverified')
            out = {'split': resolved, 'method': 'composite-split',
                   'tier': tier}
            if residue:
                out['residue'] = residue
            best = (rank, out)
    return best[1] if best else None

# ---------------- Comma carve-out (variant (e)) ----------------
# Comma-joined field strings split under the strict discipline of
# catalog/comma_carveout_scoping_2026-11-17.md, run 4 (user-approved
# 2026-11-17): parts resolve via exact/normalized ONLY, plus two narrow
# exemptions -- the alum fallback (O2, P-24-compliant) and the weak-only
# P5 paren rule. Fields: aftershave, blade, razor, fragrance. SOAP IS
# HELD (needs a descriptor guard first). The carve-out runs only when
# _p25_try_split returns None (incremental rows only). The alum
# fallback was ported into the P-25 path 2026-12-05 as part of the
# residue split fallback (Q006734); comma parts also get the narrow
# residue routes when variant (e) leaves them unresolved. Set
# COMMA_SPLIT_ENABLED = False to disable
# the carve-out without an edit; SPLIT_ENABLED = False disables all
# splitting. Ported from catalog/work/comma_carveout_harness.py run-4
# semantics (resolve_variant / resolve_part / comma_split); names are
# _comma_-prefixed so the two split paths never share state.
COMMA_SPLIT_ENABLED = True
# 2026-12-16 mech6 (S2i, Jim ruled 2026-12-15): comma strong-subset --
# a comma part resolving only via subset is accepted when the part's
# residual tokens (part - witness) are all explained by the winner's
# product/brand tokens, generic words, or the format words
# witch/hazel/witchhazel/after/face/facial (Q325/Q326/Q353 Thayers
# Original parts; 'witch hazel' is the product type, not a
# discriminator). Rejects guessed variants: 'Stirling Menthol Balm'
# -> Unscented (residual 'menthol' unexplained). Flag-gated;
# simulated 2026-12-16.
COMMA_STRONG_SUBSET_ENABLED = True
# 2026-12-16 mech6 (S2i, Jim ruled 2026-12-15): comma partial also
# fires with 3 parts total (2 resolved + 1 residue, Q353 alum +
# Thayers + olive oil) and accepts a strong-subset resolved part as
# the anchor (not only exact/normalized). Flag-gated; simulated
# 2026-12-16.
COMMA_PARTIAL_3PART_ENABLED = True
COMMA_FIELDS = {'aftershave', 'blade', 'razor', 'fragrance'}
_COMMA_ALLOWED = {'exact', 'normalized'}
_GENERIC_ALUM = 'unverified/aftershave/alum'
_COMMA_PART_CACHE = {}

def _comma_split_comma(s):
    """Split on commas at paren depth 0 only (a comma inside '(Green
    Tea, Oatmeal)' never splits)."""
    parts, cur, depth = [], [], 0
    for ch in s:
        if ch == '(':
            depth += 1
            cur.append(ch)
        elif ch == ')':
            depth = max(0, depth - 1)
            cur.append(ch)
        elif ch == ',' and depth == 0:
            parts.append(''.join(cur).strip())
            cur = []
        else:
            cur.append(ch)
    parts.append(''.join(cur).strip())
    return [p for p in parts if p]

def _comma_part_variants(p):
    """Part variants in order: as-is, paren-stripped (trailing group
    only), truncated at the first ' ('."""
    p = p.strip()
    vs = [p]
    no_paren = re.sub(r'\s*\([^)]*\)\s*$', '', p).strip()
    if no_paren and no_paren != p:
        vs.append(no_paren)
    trunc = p.split(' (', 1)[0].strip()
    if trunc and trunc != p and trunc not in vs:
        vs.append(trunc)
    return vs

def _comma_is_alum_block_entry(eid):
    e = BY_ID.get(eid) or {}
    return 'alum' in (e.get('product') or '').lower()

def _comma_paren_tokens(part):
    """Tokens appearing only inside (...) in the part."""
    inside = ' '.join(re.findall(r'\(([^)]*)\)', part))
    outside = re.sub(r'\([^)]*\)', ' ', part)
    ti, to = set(T(inside)), set(T(outside))
    return ti - to

def _comma_match_depends_on_parens(f, eid, var, part):
    """True when the entry's matching witness uses a token that appears
    in the part only inside a parenthetical."""
    e = BY_ID.get(eid)
    if not e:
        return False
    cands = list(e.get('aliases') or ())
    if e.get('brand') and e.get('product'):
        cands.append(f"{e['brand']} {e['product']}")
    tv, pt = set(T(var)), _comma_paren_tokens(part)
    if not pt:
        return False
    best = None
    for a in cands:
        ta = set(T(a))
        if ta <= tv or tv <= ta:  # subset or subset-rev witness
            if best is None or len(ta) < len(best):
                best = ta
    if best is None:
        return False
    return bool(best & pt)

def _comma_strip_exempt(r):
    if r is None:
        return None
    r = dict(r)
    r.pop('exempt', None)
    return r

def _comma_resolve_variant(f, var, allowed, alum_fallback,
                           exempt_fallback=False, whole=None):
    """Resolve one variant string through the tier-1/2 walk. Returns the
    raw {'id','method','tier'} or None; NO method filtering here (the
    caller applies the variant's allowed set). Mirrors _p25_resolve_part
    otherwise: G3 floor + rev-via-composite rejection, tier-1 ambiguity
    final (unless the alum fallback applies). The alum fallback fires
    when the tier-2 method is in `allowed` or exempt_fallback is set;
    its result carries 'exempt': True so the caller can let it through
    the method filter (justified by the P-24 rule, not by match
    strength). 2026-12-16 mech6 s2b: the cross-tier normalized
    preference and the token rule apply to the direct tier-walk hit
    (exact/normalized only); the alum-fallback return is exempt --
    bare 'Alum' names no brand and must still reach the generic alum
    line."""
    for idx, label in ((INDEXES[f], 'tier-1'), (MID_INDEXES[f], 'tier-2')):
        eid, method, amb = _match_with_index(var, idx)
        if eid:
            if method in ('subset', 'subset-rev') and \
                    S2B_CROSS_TIER_NORMALIZED_ENABLED:
                _e2, _m2 = _dict_hit(var, MID_INDEXES[f])
                if _e2 and _m2 in ('exact', 'normalized') and \
                        _split_part_token_ok(f, var, _e2, whole):
                    return {'id': _e2, 'method': _m2, 'tier': 'tier-2'}
            if method == 'subset-rev' and (
                    len(T(var)) < 3 or _p25_rev_via_composite(f, eid, var)):
                return None  # G3: try next variant (caller handles)
            if method in ('exact', 'normalized') and \
                    not _split_part_token_ok(f, var, eid, whole):
                return None  # bare scent/format word: try next variant
            return {'id': eid, 'method': method, 'tier': label}
        if amb:
            if label == 'tier-1' and alum_fallback:
                if all(_comma_is_alum_block_entry(a) for a in amb) \
                        and 'alum' in T(var):
                    eid2, m2, amb2 = _match_with_index(var, MID_INDEXES[f])
                    if eid2 == _GENERIC_ALUM and (m2 in allowed or exempt_fallback):
                        return {'id': eid2, 'method': m2, 'tier': 'tier-2',
                                'exempt': True}
            return None  # ambiguity final for this variant
    return None

def _comma_strong_subset(f, part):
    """Strong-subset route for a comma part (2026-12-16 mech6 S2i):
    a unique tier-1/2 subset hit whose residual tokens (part - witness)
    are all explained by the winner's product/brand tokens, generic
    words, or the format words witch/hazel/witchhazel/after/face/facial
    ('witch hazel' is the product type for Thayers, not a discriminator).
    Rejects guessed variants: 'Stirling Menthol Balm' -> Unscented
    (residual 'menthol' unexplained). Flag-gated; simulated 2026-12-16."""
    if not COMMA_STRONG_SUBSET_ENABLED:
        return None
    for idx, label in ((INDEXES[f], 'tier-1'), (MID_INDEXES[f], 'tier-2')):
        eid, method, amb = _match_with_index(part, idx)
        if eid and method == 'subset' and not amb:
            wit = _witness_tokens(eid, part, 'subset')
            if not wit:
                return None
            e = BY_ID[eid]
            explained = T(e.get('product') or '') | T(e.get('brand') or '') \
                | _VETO_GENERIC | {'witch', 'hazel', 'witchhazel',
                                   'after', 'face', 'facial'}
            if all(t in explained or t.isdigit()
                   for t in T(part) - wit):
                return {'id': eid, 'method': method, 'tier': label}
            return None
        if amb or eid:
            return None
    return None


def _comma_resolve_part(f, part, whole=None):
    """Resolve one split part under variant (e): allowed =
    {exact, normalized}, alum fallback on, weak-only P5 paren rule on,
    both exemptions let through the method filter. P5 is weak-only: it
    overrides the as-is resolution only when that resolution is
    subset/subset-rev (a strong as-is hit is never overridden).
    exempt_paren applies ONLY to the P5 override return below -- never
    to the stripped fallback after it (run-4 fix; the run-3 leak let any
    paren-bearing part whose stripped form resolved by a disallowed
    method through, e.g. 'Gillette Silver Blue (N)' in the razor field
    resolving subset-rev to Tatara Masamune via a composite alias).
    A variant resolving via a disallowed method is skipped and the next
    variant tried; results carrying 'exempt' (the alum fallback) pass
    the method filter. `whole` is the full field string (None fails
    open for the s2b whole-dependent checks); it is part of the cache
    key because the token rule and the waiver corroboration depend on
    it."""
    key = (f, part, whole)
    if key in _COMMA_PART_CACHE: return _COMMA_PART_CACHE[key]
    result = None
    vs = _comma_part_variants(part)
    if len(vs) > 1:
        r0 = _comma_resolve_variant(f, vs[0], _COMMA_ALLOWED, True, True,
                                    whole)
        r1 = None
        for v in vs[1:]:
            r1 = _comma_resolve_variant(f, v, _COMMA_ALLOWED, True, True,
                                        whole)
            if r1:
                break
        if (r0 and r1 and r0['id'] != r1['id']
                and r0['method'] in ('subset', 'subset-rev')
                and _comma_match_depends_on_parens(f, r0['id'], vs[0], part)):
            # P5 override fires: the stripped resolution wins. Under
            # (e) exempt_paren is True, so the override returns r1
            # even when its method is outside `allowed` (justified by
            # the paren analysis, not by match strength).
            result = _comma_strip_exempt(r1)
            _COMMA_PART_CACHE[key] = result
            return result
        if r0 and (r0['method'] in _COMMA_ALLOWED or r0.get('exempt')):
            result = _comma_strip_exempt(r0)
        elif r1 and (r1['method'] in _COMMA_ALLOWED or r1.get('exempt')):
            result = _comma_strip_exempt(r1)
        if not result:
            result = _residue_resolve_part(f, part, vs, whole)
        if not result:
            result = _comma_strong_subset(f, part)
        _COMMA_PART_CACHE[key] = result
        return result
    for v in vs:
        r = _comma_resolve_variant(f, v, _COMMA_ALLOWED, True, True, whole)
        if r and (r['method'] in _COMMA_ALLOWED or r.get('exempt')):
            result = _comma_strip_exempt(r)
            break
    if not result:
        result = _residue_resolve_part(f, part, vs, whole)
    if not result:
        result = _comma_strong_subset(f, part)
    _COMMA_PART_CACHE[key] = result
    return result

def _comma_try_split(f, v, whole):
    """Comma carve-out (variant (e), user-approved 2026-11-17): a field
    string joining two or more products with paren-aware commas splits
    so each part matches its own entry. Runs only when the P-25 split
    did not fire (incremental rows only). Parts resolve via
    exact/normalized ONLY, plus the alum fallback (O2) and the weak-only
    P5 paren rule (both exempt from the method filter). Soap is held.
    A part matching nothing keeps the string whole (safe miss). Output
    schema is the same as P-25."""
    if not SPLIT_ENABLED or not COMMA_SPLIT_ENABLED or f not in COMMA_FIELDS or not v:
        return None
    if whole and whole.get('method') in ('loose-alias', 'author-scoped'):
        return None  # whole string already identified as one product
    pv = _p25_preprocess(v)
    if _p25_whole_is_product(f, pv):  # G0/G0b
        return None
    parts = _comma_split_comma(pv)
    if len(parts) < 2:
        return None
    if whole and whole.get('id'):
        # Scent-note guard: comma parts that are merely the whole
        # product's scent notes (tokens inside its product name, same
        # brand anchor) are not a composite (the LLC pattern).
        we = BY_ID.get(whole['id']) or {}
        prod_toks = T(we.get('product') or '')
        brand_toks = T(we.get('brand') or '')
        if prod_toks and any(T(p) and T(p) <= prod_toks for p in parts) \
                and any(brand_toks and brand_toks <= T(p) for p in parts):
            return None
        # 2026-12-16 mech6 s2b: single-product guard, alias-extended --
        # when every comma part's tokens sit inside the whole capture's
        # brand + product + non-composite aliases, the commas are
        # inside one product name, not a join.
        if S2B_SINGLE_PRODUCT_GUARD_ALIAS_ENABLED:
            wtoks = _whole_guard_toks(we)
            if wtoks and any(_guard_toks(p) for p in parts) and \
                    all(_guard_toks(p) <= wtoks for p in parts):
                return None
    resolved = []
    residue = []
    for part in parts:
        if _p25_is_junk(part):  # G5/G6: dropped, not a product
            continue
        if len(part) > 80:  # G4: prose cap
            return None
        r = _comma_resolve_part(f, part, v)  # G1 + G3
        if not r:
            residue.append(part)
            continue
        # 2026-12-16 mech6 s2b: a part sitting inside a different brand
        # named in the whole string is not a product of its winner.
        if _split_part_brand_conflict(f, part, r, v):
            residue.append(part)
            continue
        r = dict(r)
        r['part'] = part
        resolved.append(r)
    # 2026-12-16 mech6 s2b: whole-product guard -- the whole credit is
    # itself a resolved part and another part's tokens sit inside the
    # whole entry's brand/product/aliases ('Lavender, Interrupted -
    # Interrupted Lavender' double-crediting the Lavender line): the
    # commas are inside one product, not a join.
    if S2B_COMMA_WHOLE_PRODUCT_GUARD_ENABLED and whole \
            and whole.get('id') \
            and whole['id'] in [r['id'] for r in resolved]:
        _we = BY_ID.get(whole['id']) or {}
        _wtoks = _whole_guard_toks(_we)
        for r in resolved:
            if r['id'] != whole['id'] and _guard_toks(r['part']) and \
                    _guard_toks(r['part']) <= _wtoks:
                return None
    if residue:
        # (3c) comma partial split: at least one part resolved
        # exact/normalized (comma discipline), residue product-like
        # and short; residue recorded uncredited instead of the
        # whole string subset-crediting the resolved part alone.
        # 2026-12-16 mech6 S2i: also fires with 3 parts total and
        # accepts a strong-subset resolved part as the anchor
        # (Q353 alum + Thayers + olive oil; Q326 Thayers + Pearl
        # residue). Flag-gated; simulated 2026-12-16.
        _nparts = len(resolved) + len(residue)
        _anchor = any(r['method'] in ('exact', 'normalized')
                      for r in resolved) or (
            COMMA_PARTIAL_3PART_ENABLED and any(
                r['method'] == 'subset' for r in resolved))
        _count_ok = _nparts == 2 or (
            COMMA_PARTIAL_3PART_ENABLED and _nparts == 3)
        if not COMMA_PARTIAL_SPLIT_ENABLED or f != 'aftershave' or \
                not resolved or not _count_ok or \
                any(len(T(p)) > 12 for p in residue) or not _anchor:
            return None
        if whole and whole.get('id') and \
                whole['id'] not in [r['id'] for r in resolved]:
            # Whole-credit preservation (as in the pipe partial):
            # the whole credit's witness lies in the residue part;
            # keep it rather than losing status-quo credit.
            witness = _witness_tokens(whole['id'], v, 'subset')
            for rp in list(residue):
                if witness and witness <= T(rp):
                    resolved.append({'id': whole['id'],
                                     'method': 'whole-preserved',
                                     'tier': whole.get('tier', 'tier-1'),
                                     'part': rp})
                    residue.remove(rp)
                    break
    elif len(resolved) < 2:
        return None
    ids = [r['id'] for r in resolved]
    if len(set(ids)) != len(ids):  # G2: all entries distinct
        return None
    tier = 'tier-1' if any(r['tier'] == 'tier-1' for r in resolved) \
        else ('tier-2' if any(r['tier'] == 'tier-2' for r in resolved)
              else 'unverified')
    out = {'split': resolved, 'method': 'composite-split', 'tier': tier}
    if residue:
        out['residue'] = residue
    return out

# And-join split (2026-12-06, user-approved, simulation first): 'and'
# is deliberately not a P-25 separator because it occurs inside brand
# and product names (Barrister and Mann, Tallow and Steel). This
# narrow path splits on ONE ' and ' occurrence only when BOTH sides
# resolve strictly -- exact/normalized unique at some tier, or the
# Dec-5 generic-brand route for a bare brand+format side ('Nivea
# Balm' -> the generic Nivea line, never a guessed variant; that side
# is a tier-1 subset-rev ambiguity, so exact/normalized alone would
# never split the motivating string) -- to DISTINCT entries, and the
# whole string is not itself an exact/normalized tier-1/2 product
# (G0). Brand-internal 'and' fails because at least one side does not
# strictly resolve. Runs only when P-25 and the comma carve-out did
# not fire. Set AND_JOIN_SPLIT_ENABLED = False to disable.
# Simulated 2026-12-06 over 178,688 distinct 2016-2026 field strings:
# 236 distinct / 334 rows changed, every changed string read; the
# descriptor-side and single-product guards above came out of that
# simulation ('witch hazel and aloe' alone was 76 wrong rows before
# them). One questionable 1-row split remains: fragrance 'Tobacco
# and Oud wood' (scent-note pair, no whole entry to guard on).
AND_JOIN_SPLIT_ENABLED = True
AND_JOIN_FIELDS = {'aftershave', 'blade', 'razor', 'fragrance', 'soap'}
_AND_JOIN_RE = re.compile(r'\s+and\s+', re.IGNORECASE)
# Descriptor-only sides are format/ingredient words, not products
# ('witch hazel and aloe', 'Aftershave and Toner', 'Matching splash
# and toner' -- simulation 2026-12-06).
_AND_DESCRIPTOR = _VETO_GENERIC | {'aloe', 'witch', 'hazel', 'matching'}
_AND_PART_CACHE = {}

def _and_resolve_part(f, part, whole=None):
    """Strict part resolution for the and-join: exact/normalized
    unique at any tier, else the generic-brand fallback. Subset and
    subset-rev inference never qualify a side. `whole` is the full
    field string (None fails open for the s2b token rule); it is part
    of the cache key because the token rule depends on it."""
    key = (f, part, whole)
    if key in _AND_PART_CACHE: return _AND_PART_CACHE[key]
    result = None
    p = part.strip()
    variants = [p]
    no_paren = re.sub(r'\s*\([^)]*\)\s*$', '', p).strip()
    if no_paren and no_paren != p: variants.append(no_paren)
    for var in variants:
        # Dict-only exact/normalized lookup (mirrors _match_with_index's
        # first two phases; the subset phases must never qualify a
        # side, so they are not run at all).
        for idx, label in ((INDEXES[f], 'tier-1'),
                           (MID_INDEXES[f], 'tier-2'),
                           (UV_INDEXES[f], 'unverified')):
            ids = idx['exact'].get(var)
            method = 'exact'
            if not ids:
                ids = idx['norm'].get(N(var))
                method = 'normalized'
            if ids:
                if len(ids) == 1 and _split_part_token_ok(
                        f, var, next(iter(ids)), whole):
                    result = {'id': next(iter(ids)), 'method': method,
                              'tier': label}
                break  # unique hit or strict ambiguity: tier decides
        if result: break
    if not result:
        result = _residue_generic_brand(f, p)
    _AND_PART_CACHE[key] = result
    return result

def _whole_is_product_strict(f, s):
    """Dict-only mirror of _p25_whole_is_product (G0/G0b): exact or
    normalized tier-1/2 claim, as-is or trailing-format-stripped."""
    for cand in (s, _G0B_RE.sub('', s).strip()):
        if not cand: continue
        for idx in (INDEXES[f], MID_INDEXES[f]):
            if idx['exact'].get(cand) or idx['norm'].get(N(cand)):
                return True
    return False

def _and_try_split(f, v, whole):
    """And-join composite split; see AND_JOIN_SPLIT_ENABLED comment.
    Every ' and ' occurrence is tried as the split point (so a
    brand-internal 'and' earlier in the string does not block a later
    genuine join); if two split points pass with different entry
    pairs, the string stays whole (never forced)."""
    if not SPLIT_ENABLED or not AND_JOIN_SPLIT_ENABLED or \
            f not in AND_JOIN_FIELDS or not v:
        return None
    if whole and whole.get('method') in ('loose-alias', 'author-scoped'):
        return None
    pv = _p25_preprocess(v)
    if _whole_is_product_strict(f, pv):  # G0/G0b
        return None
    passes = []
    for m in _AND_JOIN_RE.finditer(pv):
        left, right = pv[:m.start()].strip(), pv[m.end():].strip()
        if not left or not right or len(left) > 80 or len(right) > 80:
            continue
        if _p25_is_junk(left) or _p25_is_junk(right):
            continue
        if all(t in _AND_DESCRIPTOR for t in T(left)) or \
                all(t in _AND_DESCRIPTOR for t in T(right)):
            continue
        if whole and whole.get('id'):
            # Single-product guard (comma scent-note analogue): both
            # sides' tokens inside the whole capture's brand+product
            # means the 'and' is inside one product/brand name
            # ('Ogallala - Bay Rum and Sandalwood', 'Declaration
            # Grooming and Chatillon Lux - Weinstrasse'). 2026-12-16
            # mech6 s2b: the guard now uses brand + product + ALL
            # non-composite aliases, stemmed, with single-letter and
            # joiner tokens dropped ('Maggard Lime's and Bergamot',
            # 'Barrister and Mann - Seville (Excelsior)', 'Art of
            # Shaving Sandalwood and Cypress Cologne', 'Mario Badescu
            # - Facial Spray w/ Aloe, Cucumber, and Green Tea.').
            we = BY_ID.get(whole['id']) or {}
            if S2B_SINGLE_PRODUCT_GUARD_ALIAS_ENABLED:
                whole_toks = _whole_guard_toks(we)
                if whole_toks and _guard_toks(left) and \
                        _guard_toks(left) <= whole_toks and \
                        _guard_toks(right) and \
                        _guard_toks(right) <= whole_toks:
                    continue
            else:
                whole_toks = T(we.get('brand') or '') | \
                    T(we.get('product') or '')
                if whole_toks and T(left) <= whole_toks and \
                        T(right) <= whole_toks:
                    continue
        lr = _and_resolve_part(f, left, v)
        rr = _and_resolve_part(f, right, v)
        if not lr or not rr or lr['id'] == rr['id']:
            continue
        # 2026-12-16 mech6 s2b: a side sitting inside a different
        # brand named in the whole string is not its winner's product.
        if _split_part_brand_conflict(f, left, lr, v) or \
                _split_part_brand_conflict(f, right, rr, v):
            continue
        resolved = [dict(lr, part=left), dict(rr, part=right)]
        if tuple(r['id'] for r in resolved) not in \
                [tuple(r['id'] for r in p) for p in passes]:
            passes.append(resolved)
    if len(passes) != 1:
        # 2026-12-16 mech6 (S2e, Jim ruled 2026-12-15): and-join with
        # P-25 part resolution -- the strict path fails when a side is
        # ambiguous (Thayers Witch Hazel) or resolves only via subset/
        # loose (Clubman Pinaud, CeraVe lotion). Fall back to resolving
        # both sides via _p25_resolve_part; see _and_try_split_p25.
        if not AND_JOIN_P25_PARTS_ENABLED:
            return None
        return _and_try_split_p25(f, v, whole)
    resolved = passes[0]
    tier = 'tier-1' if any(r['tier'] == 'tier-1' for r in resolved) \
        else ('tier-2' if any(r['tier'] == 'tier-2' for r in resolved)
              else 'unverified')
    return {'split': resolved, 'method': 'composite-split', 'tier': tier}


# And-join P-25 fallback (2026-12-16 mech6 S2e, Jim ruled 2026-12-15):
# the strict and-join needs exact/normalized both sides, so it fails
# when a side is ambiguous or resolves only via subset/loose/generic
# (Q309 Clubman Pinaud + CeraVe lotion; Q323 Thayers Witch Hazel +
# Stirling Unscented balm; Q324 Thayers + CeraVe PM lotion). This
# fallback resolves both sides via _p25_resolve_part (subset/loose/
# generic allowed) to distinct entries; the shared part-quality guard
# rejects guessed-variant resolutions, and a side failing the guard (or
# resolving to nothing) becomes visible residue when the other side
# resolves strongly (partial split). The strict path runs first, so
# this only fires where it did not. Flag-gated; simulated 2026-12-16.
AND_JOIN_P25_PARTS_ENABLED = True

def _and_try_split_p25(f, v, whole):
    """And-join fallback with P-25 part resolution; see
    AND_JOIN_P25_PARTS_ENABLED comment. Output schema is the same as
    P-25, with 'residue' when one side is unresolvable."""
    if not SPLIT_ENABLED or not AND_JOIN_P25_PARTS_ENABLED or \
            f not in AND_JOIN_FIELDS or not v:
        return None
    if whole and whole.get('method') in ('loose-alias', 'author-scoped'):
        return None
    pv = _p25_preprocess(v)
    if _whole_is_product_strict(f, pv):  # G0/G0b
        return None
    passes = []
    for m in _AND_JOIN_RE.finditer(pv):
        left, right = pv[:m.start()].strip(), pv[m.end():].strip()
        if not left or not right or len(left) > 80 or len(right) > 80:
            continue
        if _p25_is_junk(left) or _p25_is_junk(right):
            continue
        if all(t in _AND_DESCRIPTOR for t in T(left)) or \
                all(t in _AND_DESCRIPTOR for t in T(right)):
            continue
        if whole and whole.get('id'):
            we = BY_ID.get(whole['id']) or {}
            if S2B_SINGLE_PRODUCT_GUARD_ALIAS_ENABLED:
                whole_toks = _whole_guard_toks(we)
                if whole_toks and _guard_toks(left) and \
                        _guard_toks(left) <= whole_toks and \
                        _guard_toks(right) and \
                        _guard_toks(right) <= whole_toks:
                    continue
            else:
                whole_toks = T(we.get('brand') or '') | \
                    T(we.get('product') or '')
                if whole_toks and T(left) <= whole_toks and \
                        T(right) <= whole_toks:
                    continue
        resolved = []
        residue = []
        for part in (left, right):
            r = _p25_resolve_part(f, part, v)
            if r and _split_part_quality_ok(f, part, r) and \
                    not _split_part_brand_conflict(f, part, r, v):
                resolved.append(dict(r, part=part))
            elif len(T(part)) <= 12:
                # Unresolved or guessed-variant side: visible residue,
                # never silently absorbed.
                residue.append(part)
            else:
                resolved = []
                residue = []
                break
        if not resolved:
            continue
        if len(resolved) == 2 and \
                resolved[0]['id'] == resolved[1]['id']:
            continue
        if len(resolved) + len(residue) != 2:
            continue
        key = (tuple(r['id'] for r in resolved), tuple(residue))
        if key not in [(tuple(r['id'] for r in pr), tuple(pres))
                       for pr, pres in passes]:
            passes.append((resolved, residue))
    if len(passes) != 1:
        return None
    resolved, residue = passes[0]
    # 2026-12-16 mech6 s2b: whole-credit preservation, mirroring the
    # P-25/comma partials -- the whole-string credit's witness lies
    # inside a residue part, or the residue part itself resolves to
    # the whole credit ('nacet, silver blue, 7 o'clock sharpedge, And
    # 7 o'clock super stainless.' kept its sharpedge credit instead
    # of losing it to the super-stainless part). Ambiguous wholes
    # cannot be preserved (Kai Captain Mild + Wizamet stays a
    # borderline partial).
    if S2B_AND_P25_WHOLE_PRESERVED_ENABLED and whole \
            and whole.get('id') \
            and whole['id'] not in [r['id'] for r in resolved]:
        _wit = _witness_tokens(whole['id'], v, 'subset')
        for rp in list(residue):
            _rp_r = _p25_resolve_part(f, rp, v)
            if (_wit and _wit <= T(rp)) or \
                    (_rp_r and _rp_r.get('id') == whole['id']):
                resolved.append({'id': whole['id'],
                                 'method': 'whole-preserved',
                                 'tier': whole.get('tier', 'tier-1'),
                                 'part': rp})
                residue.remove(rp)
                break
    tier = 'tier-1' if any(r['tier'] == 'tier-1' for r in resolved) \
        else ('tier-2' if any(r['tier'] == 'tier-2' for r in resolved)
              else 'unverified')
    out = {'split': resolved, 'method': 'composite-split', 'tier': tier}
    if residue:
        out['residue'] = residue
    return out

def _comma_amp_partial_split(f, v, whole):
    """(5c) Comma/ampersand partial split, aftershave only: exactly
    two parts, both resolve via the P-25/residue routes to distinct
    entries, neither is the whole-string credit, and the whole
    subset witness spans both parts -- the whole credit is a
    variant assembled from tokens of two different products
    (Thayer's Witch Hazel + Stirling Unscented Balm crediting
    Thayers Unscented). Runs only when P-25, comma, and and-join
    did not fire. Brand-internal '&' (Tallow & Steel) fails because
    a side does not resolve or the witness does not span."""
    if not SPLIT_ENABLED or not COMMA_AMP_PARTIAL_ENABLED \
            or f != 'aftershave' or not v or not whole \
            or whole.get('method') != 'subset' or not whole.get('id'):
        return None
    pv = _p25_preprocess(v)
    if _p25_whole_is_product(f, pv):
        return None
    parts = _comma_split_comma(pv)
    if len(parts) != 2:
        parts = [p.strip() for p in pv.split(' & ') if p.strip()]
    if len(parts) != 2 or any(len(p) > 80 or _p25_is_junk(p)
                              for p in parts):
        return None
    witness = _witness_tokens(whole['id'], v, 'subset')
    if not witness or any(witness <= T(p) for p in parts) \
            or not all(witness & T(p) for p in parts):
        return None
    whole_brand = T(BY_ID[whole['id']].get('brand') or '')
    resolved = []
    for part in parts:
        r = _p25_resolve_part(f, part, v)
        if not r or r['id'] == whole['id']:
            return None
        # 2026-12-16 mech6 s2b: a part sitting inside a different brand
        # named in the whole string is not its winner's product.
        if _split_part_brand_conflict(f, part, r, v):
            return None
        # Part-quality guard (simulation narrowing 2026-12-11): a
        # brand fragment ("Barrister's" of "Barrister's & Mann
        # Hallows") is not a product, and a part resolution resting
        # on a guessed variant (subset residual / subset-rev missing
        # a non-generic discriminator, e.g. Stirling Menthol Balm
        # -> Unscented, B&M Spice -> Stirling Spice) cannot carry
        # the split.
        ptoks = T(part)
        spec = {t for t in ptoks if not _veto_generic(t)}
        if spec and spec <= whole_brand:
            return None
        brand = T(BY_ID[r['id']].get('brand') or '')
        extra = _VETO_GENERIC | {'after', 'face', 'witch', 'hazel',
                                 'witchhazel', 'salve'} | brand
        if r['method'] == 'subset-rev':
            wit = _witness_tokens(r['id'], part, 'subset-rev')
            if not wit or not (wit - ptoks) <= extra:
                return None
        elif r['method'] == 'subset':
            wit = _witness_tokens(r['id'], part, 'subset')
            if wit:
                if not all(t in extra or t.isdigit()
                           for t in ptoks - wit):
                    return None
            else:  # residue generic-brand route: brand+generic only
                stem = {t.rstrip('s') for t in brand}
                if not all(t in extra or t.rstrip('s') in stem
                           or t.isdigit() for t in ptoks):
                    return None
        resolved.append(dict(r, part=part))
    if resolved[0]['id'] == resolved[1]['id']:
        return None
    tier = 'tier-1' if any(r['tier'] == 'tier-1' for r in resolved) \
        else ('tier-2' if any(r['tier'] == 'tier-2' for r in resolved)
              else 'unverified')
    return {'split': resolved, 'method': 'composite-split', 'tier': tier}


# ---------------- mech6 s2b restrictions (2026-12-16, Jim ruled
# 2026-12-15) ----------------
# The s2 simulation (5,064 distinct / 10,945 rows changed) was read in
# full: the split clauses are correct in mass but systematically wrong
# in the patterns below. Each restriction is separately flag-gated;
# set False to disable without an edit. Simulated 2026-12-16 over
# 2016-2026 distinct field strings (work/mech6_sim.py tag s2b, OLD =
# the 10 split flags off); every changed string read.
S2B_GENERIC_SLUG_LITERAL_ENABLED = True
S2B_WAIVER_DIGIT_BLOCK_ENABLED = True
S2B_WAIVER_BRAND_CORROBORATION_ENABLED = True
S2B_P25_PARTIAL_QUALITY_ENABLED = True
S2B_SPLIT_TOKEN_OK_ENABLED = True
S2B_BRAND_CONFLICT_ENABLED = True
S2B_DASH_BRAND_PRODUCT_BLOCK_ENABLED = True
S2B_SINGLE_PRODUCT_GUARD_ALIAS_ENABLED = True
S2B_COMMA_WHOLE_PRODUCT_GUARD_ENABLED = True
S2B_AND_P25_WHOLE_PRESERVED_ENABLED = True
S2B_CROSS_TIER_NORMALIZED_ENABLED = True
# 2026-12-16 mech6 s2c alum fix (validator-loop 22:04 batch,
# Q007149/Q007429): the s2b token rule and part-quality gate reject
# the generic alum line (P-24, no brand) in all its forms -- bare
# 'Alum' fails the token rule, 'Alum block'/'alum stick' fail quality
# on the format residual -- emptying alum-led semicolon/comma partial
# splits. The alum line IS the product in those forms; this flag
# restores it. Simulated 2026-12-16 (tag s2c).
S2B_ALUM_PART_FIX_ENABLED = True
# 2026-12-16 mech6 s2d fixes for the s2b/s2c wrong-split families
# (splash-and-balm 27 strings, balm-sample 5, DE3P1S double-credit,
# stats-line number capture, CeraVe Moisturizer loss). Each separately
# flag-gated. Final state after s2e/s2f/s2g simulations (tag s2f diff:
# 3,561 distinct / 6,775 rows changed, 0 traps, 3/179 previously-fixed
# changed -- the same LGC trio, judged a method-label false alarm):
# F1/F3'/F4/F6/F7 live; F5 (two-pass on full splits) DISABLED -- it
# demoted 3,147 legit credits vs 198 gained in s2d. F3' ident rule
# refined in s2f (stemmed tokens, >=5-char containment -- a 4-char
# floor let an accent truncation 'foug' pass Houbigant -> B&M
# Fougere); F4 digit check moved after the brand check in s2f (a
# digit-named product '4711' must pass). See work/mech6_s2d_design.md.
S2B_GENERIC_ROUTE_COMPOSITE_FILTER_ENABLED = True
S2B_SUBSET_REV_IDENT_ENABLED = True
S2B_DIGIT_VARIANT_BLOCK_ENABLED = True
# 2026-12-16 mech6 s2d measurement: extending the two-pass to full
# splits demoted 3,147 legit credits vs 198 gained (blade-pipe second
# halves, Stirling Unscented, Zingari Sego, HoM Z balm, Nivea, Thayers
# -- the shared quality guard rejects model/scent residuals on subset
# parts). DISABLED; the splash-and-balm/balm-sample cases it was
# meant to catch are already fixed at the source by F1, and the
# stats-line case by the digit-winner block below.
S2B_TWOPASS_FULL_SPLIT_ENABLED = False
S2B_RESIDUE_SUBSET_T2_FALLTHROUGH_ENABLED = True
S2B_DIGIT_WINNER_BLOCK_ENABLED = True

def _slug_generic(t):
    """Generic-token test for the generic-brand slug score: the literal
    _VETO_GENERIC set when S2B_GENERIC_SLUG_LITERAL_ENABLED, the
    lenient _veto_generic otherwise. The lenient test let digit and
    single-letter slug tokens ('d503', 'b','m','l','c') pass, routing
    bare-brand parts to junk composite clusters (Stirling -> d503,
    B&M -> b-m-l-l-c)."""
    if S2B_GENERIC_SLUG_LITERAL_ENABLED:
        return t in _VETO_GENERIC
    return _veto_generic(t)

def _brand_acronym_present(brand, whole):
    """True when a brand acronym appears in the whole string: as a
    token ('hom', 'dg', 'cl') or spelled by consecutive single-letter
    tokens ('B&M' -> 'b','m' spells 'bm'). Substring matching is NOT
    used: 'cl' is a substring of 'clubman'."""
    acros = _brand_acronyms(brand or '')
    if not acros:
        return False
    if acros & T(whole):
        return True
    toks = N(whole).split()
    for ac in acros:
        if len(ac) < 2:
            continue
        for i in range(len(toks) - len(ac) + 1):
            if all(len(toks[i + j]) == 1 for j in range(len(ac))) \
                    and ''.join(toks[i + j] for j in range(len(ac))) == ac:
                return True
    return False

def _g3_waiver_corroborated(eid, whole):
    """Brand corroboration for the 2-token subset-rev waiver: the
    winner's brand must be named in the whole string (a non-generic
    brand token, or the brand acronym). The waiver exists for parts
    whose own tokens omit only brand/format words ('Thayers lavender'
    missing 'facial'; 'Indigo - Balm' missing 'hom' with 'House of
    Mammoth' in the whole); without corroboration it guessed variants
    from bare ingredient/scent words ('Hyaluronic Acid' -> Gerovital,
    'Lime splash' -> Stirling). whole=None fails open (callers that
    cannot supply a whole string keep the old behavior)."""
    if not S2B_WAIVER_BRAND_CORROBORATION_ENABLED or whole is None:
        return True
    e = BY_ID.get(eid) or {}
    brand = e.get('brand') or ''
    non_generic = {t for t in T(brand)
                   if t not in _VETO_GENERIC and len(t) > 1}
    if non_generic & T(whole):
        return True
    return _brand_acronym_present(brand, whole)

def _guard_toks(s):
    """Stemmed non-generic tokens of a string, for the single-product
    guards: format words, single letters (possessive 's', 'B&M' ->
    'b','m'), and joiners ('vs', 'with') carry no product identity."""
    return {t.rstrip('s') for t in T(s)
            if t not in _VETO_GENERIC and len(t) > 1
            and t not in {'vs', 'with'}}

_GUARD_COMPOSITE_SEPS = (';', '|', ' + ', ' / ', ',')

def _whole_guard_toks(e):
    """Tokens identifying the whole-string capture as ONE product:
    brand + product + non-composite aliases (aliases carrying a
    separator are themselves composites and must not identify the
    whole; ' and ' is NOT excluded -- a composite alias IS the
    whole-string claim for and-joined strings like Art of Shaving
    Sandalwood and Cypress Cologne)."""
    toks = _guard_toks(e.get('brand') or '') | \
        _guard_toks(e.get('product') or '')
    for a in (e.get('aliases') or ()):
        if any(sep in a for sep in _GUARD_COMPOSITE_SEPS):
            continue
        toks |= _guard_toks(a)
    return toks

def _variant_brand_distinctive(f, var):
    """True when every entry that exact/normalized-matches `var` in
    field f (all three tiers) shares one brand, or a single entry
    matches at all. A variant spanning brands ('Green Tea.',
    'Bergamot', 'Rose') is not distinctive; a line name unique to one
    maker ('7 o'clock super stainless.' is Gillette-only) is."""
    ids = set()
    for idx in (INDEXES[f], MID_INDEXES[f], UV_INDEXES[f]):
        got = idx['exact'].get(var)
        if not got:
            got = idx['norm'].get(N(var))
        if got:
            ids |= set(got)
    if len(ids) <= 1:
        return True
    brands = {N(BY_ID[i].get('brand') or '') for i in ids}
    brands.discard('')
    return len(brands) == 1

def _split_part_token_ok(f, var, eid, whole=None):
    """Token rule for exact/normalized split-part hits (mech6 s2b).
    Rule 1: a variant with <2 non-generic tokens must name the
    winner's brand -- a winner-brand token or acronym in the variant,
    or the winner's brand named elsewhere in the whole string. A
    brand-less winner fails rule 1 outright ('B)', 'tester)').
    Rule 2: a variant with >=2 non-generic tokens passes when it
    names the winner's brand, the whole names it, or the variant is
    brand-distinctive in the catalog (rule: '7 o'clock super
    stainless.' is Gillette-only and passes; 'Green Tea.' spans
    brands and fails without the brand named). Bare scent/format
    words ('Bergamot', 'Rose', 'Cologne', 'leather') never carry a
    split. Subset/subset-rev hits are NOT checked here -- they have
    their own quality guards."""
    if not S2B_SPLIT_TOKEN_OK_ENABLED:
        return True
    e = BY_ID.get(eid) or {}
    vtoks = T(var)
    brand = e.get('brand') or ''
    nongeneric = {t for t in vtoks if t not in _VETO_GENERIC}
    # 2026-12-16 mech6 s2c alum fix: the generic alum line (P-24)
    # has no brand, so rule 1 fails bare 'Alum' outright although
    # 'Alum' IS the line's own name. A brand-less/product-less winner
    # whose variant names alum passes -- the variant is the line
    # itself, not a bare scent/format word.
    if S2B_ALUM_PART_FIX_ENABLED and not brand \
            and not (e.get('product') or '') and 'alum' in vtoks:
        return True
    if brand:
        if (T(brand) | _brand_acronyms(brand)) & vtoks:
            return True
        if whole:
            non_generic = {t for t in T(brand)
                           if t not in _VETO_GENERIC and len(t) > 1}
            if non_generic & T(whole):
                return True
            if _brand_acronym_present(brand, whole):
                return True
    # 2026-12-16 mech6 s2d: a digit-only variant ('2', '16', '15')
    # never carries a split -- stats-line counts are not products.
    # Placed AFTER the brand check: a digit-named product whose
    # variant names its brand ('4711', brand '4711') passes above.
    if S2B_DIGIT_VARIANT_BLOCK_ENABLED and vtoks and \
            all(t.isdigit() for t in vtoks):
        return False
    if len(nongeneric) < 2:
        return False
    return _variant_brand_distinctive(f, var)

def _split_part_ident_ok(f, var, eid):
    """2026-12-16 mech6 s2d: a subset-rev split part must retain a
    non-generic identifying token of the winner -- a brand token,
    brand acronym, product token, or product acronym (len >= 2).
    A bare descriptor part ('Standard Head', 'R2 plate') names no
    product and must not carry a split, however clean the alias
    witness looks. 'LGC balm' passes via the product acronym
    ('Le Grand Chypre' -> lgc); 'Indigo - Balm' passes via the
    product token; 'Alum Osma' passes via the brand token.
    Tokens are stemmed (possessive "Thayer's" -> 'thayer' must match
    brand 'Thayers'), and a part token containing an identifying
    token of length >= 5 (or vice versa) counts -- a concatenated
    misspelling ('Zingariman' for 'Zingari Man') still names the
    winner. The floor is 5, not 4: N() splits accented words
    ('Fougère' -> 'foug re'), and a 4-char truncation ('foug' in
    'fougere') is not an identifying match."""
    if not S2B_SUBSET_REV_IDENT_ENABLED:
        return True
    e = BY_ID.get(eid) or {}
    ident = {t.rstrip('s') for t in T(e.get('brand') or '')}
    ident |= {a.rstrip('s') for a in _brand_acronyms(e.get('brand') or '')
              if len(a) >= 2}
    ident |= {t.rstrip('s') for t in T(e.get('product') or '')}
    ident |= {a.rstrip('s') for a in _brand_acronyms(e.get('product') or '')
              if len(a) >= 2}
    ident = {t for t in ident if t not in _VETO_GENERIC}
    ptoks = {t.rstrip('s') for t in T(var)}
    if ident & ptoks:
        return True
    return any(min(len(it), len(pt)) >= 5 and (it in pt or pt in it)
               for it in ident for pt in ptoks)

def _entry_is_digit_only(eid):
    """2026-12-16 mech6 s2e: True for an entry whose id slug is all
    digits ('unverified/soap/2', 'unverified/soap/16') -- a harvested
    stats-line count, not a product. A real digit-named product keeps
    its brand/model in the slug ('barrister-and-mann-42'), so a bare
    digit slug is only ever the count cluster itself."""
    slug = (eid or '').rsplit('/', 1)[-1]
    return bool(slug) and slug.isdigit()

_BRAND_TOKEN_INDEX = None

def _brand_token_index():
    """Distinct catalog brand names, indexed by stemmed brand token."""
    global _BRAND_TOKEN_INDEX
    if _BRAND_TOKEN_INDEX is None:
        idx = defaultdict(list)
        seen = set()
        for e in merged:
            b = e.get('brand')
            if not b or b in seen:
                continue
            seen.add(b)
            btoks = [t.rstrip('s') for t in N(b).split()]
            if not btoks:
                continue
            for t in set(btoks):
                idx[t].append((b, btoks))
        _BRAND_TOKEN_INDEX = idx
    return _BRAND_TOKEN_INDEX

def _split_part_brand_conflict(f, part, r, whole):
    """True when the part's non-generic tokens sit inside a different
    catalog brand name that appears as a contiguous token subsequence
    in the whole string, and the winner's brand is not that brand
    ('Phoenix' in a 'Phoenix and Beau' string resolving to PAA;
    'Duke Cannon Aftershave' resolving to Noble Otter Northern Elixir
    through a composite alias). Brand-name containment either way
    ('Stirling' vs 'Stirling Soap Co.', 'Pinaud' vs 'Clubman Pinaud')
    is the same family, never a conflict."""
    if not S2B_BRAND_CONFLICT_ENABLED or not whole:
        return False
    e = BY_ID.get(r['id']) or {}
    winner_brand = e.get('brand') or ''
    wbtoks = {t.rstrip('s') for t in N(winner_brand).split()} \
        if winner_brand else set()
    core = {t.rstrip('s') for t in T(part) if t not in _VETO_GENERIC}
    if not core:
        return False
    wtoks = [t.rstrip('s') for t in N(whole).split()]
    cands = {}
    for t in core:
        for b, btoks in _brand_token_index().get(t, ()):
            cands[b] = btoks
    for b, btoks in cands.items():
        bset = set(btoks)
        if not core <= bset:
            continue
        if wbtoks and (bset <= wbtoks or wbtoks <= bset):
            continue
        if N(b) == N(winner_brand):
            continue
        n = len(btoks)
        for i in range(len(wtoks) - n + 1):
            if wtoks[i:i + n] == btoks:
                return True
    return False

def _dict_hit(var, idx):
    """Exact/normalized dict lookup only (no subset scan): (eid,
    method) for a unique hit, else (None, None). Used by the s2b
    cross-tier normalized preference."""
    ids = idx['exact'].get(var)
    if ids:
        return (next(iter(ids)), 'exact') if len(ids) == 1 \
            else (None, None)
    ids = idx['norm'].get(N(var))
    if ids:
        return (next(iter(ids)), 'normalized') if len(ids) == 1 \
            else (None, None)
    return (None, None)


def _split_part_quality_ok(f, part, r):
    """Shared part-quality guard for the mech6 split paths (dash,
    amp, and-join p25), extracted from _comma_amp_partial_split
    (2026-12-11 narrowing): a part resolution resting on a guessed
    variant cannot carry a split. Exact/normalized/loose resolutions
    always pass. A subset/subset-rev passes only when its residual is
    explained by the winner's brand, generic words, or the format
    words after/face/facial/witch/hazel/witchhazel/salve/block. 'facial' is an
    explained format word (Thayers Facial Toner, Q349); 'salve' likewise
    (Chatillon Lux salve, 2026-12-16 s2c alum fix); 'block' likewise (Osma
    alum block: 'Alum Osma' omits the format word, same fix)."""
    if r['method'] in ('exact', 'normalized', 'loose-alias'):
        return True
    ptoks = T(part)
    # 2026-12-16 mech6 s2c alum fix: 'Alum block' / 'alum stick' /
    # 'Alum bar' subset to the generic alum line with an unexplained
    # format residual, which demoted the alum part and emptied
    # alum-led semicolon partials (Q007149/Q007429). The generic alum
    # line (P-24, no brand/product) IS the product in all its forms;
    # its quality passes when the part names alum.
    if S2B_ALUM_PART_FIX_ENABLED:
        _e = BY_ID.get(r['id']) or {}
        if not (_e.get('brand') or '') and not (_e.get('product') or '') \
                and 'alum' in ptoks:
            return True
    brand = T(BY_ID[r['id']].get('brand') or '')
    # 'unscented' is a scent descriptor (the Z line IS unscented); the
    # winner's brand acronym ('hom' for House of Mammoth) is the brand.
    # 'little'/'some' are routine quantifiers, not product words
    # (Q309 'a little cerave lotion'). 'aloe' is an ingredient word
    # like witch/hazel (Thayers Witch Hazel and Aloe parts; the s2
    # 'Witch Hazel & Aloe -> aloe' capture was an exact hit on the
    # generic aloe entry, not a quality residual -- 2026-12-16 s2f).
    extra = _VETO_GENERIC | {'after', 'face', 'facial', 'witch',
                             'hazel', 'witchhazel', 'unscented',
                             'little', 'some', 'salve', 'block',
                             'aloe'} | brand \
        | _brand_acronyms(BY_ID[r['id']].get('brand') or '')
    if r['method'] == 'subset-rev':
        wit = _witness_tokens(r['id'], part, 'subset-rev')
        return bool(wit) and bool((wit - ptoks) <= extra)
    if r['method'] == 'subset':
        wit = _witness_tokens(r['id'], part, 'subset')
        if wit:
            return all(t in extra or t.isdigit() for t in ptoks - wit)
        stem = {t.rstrip('s') for t in brand}
        return all(t in extra or t.rstrip('s') in stem or t.isdigit()
                   for t in ptoks)
    return True


# Em-dash split (2026-12-16 mech6 S2d, Jim ruled 2026-12-15): aftershave
# only, exactly two parts on an em-dash/en-dash (Q349/Q371/Q372/Q374
# 'X — Oil of Olay Complete'). Both parts resolve via _p25_resolve_part
# to distinct entries; the shared part-quality guard rejects
# guessed-variant resolutions. The whole credit may equal one part
# (it IS a part, e.g. Olay Complete). Hyphens are NOT split (too common
# in product names). Runs after _comma_amp_partial_split. Flag-gated;
# simulated 2026-12-16.
DASH_SPLIT_ENABLED = True
_DASH_RE = re.compile(r'\s*[—–]\s*')

def _dash_try_split(f, v, whole):
    """Em-dash/en-dash composite split for aftershave; see
    DASH_SPLIT_ENABLED comment. Output schema is the same as P-25."""
    if not SPLIT_ENABLED or not DASH_SPLIT_ENABLED or f != 'aftershave' \
            or not v:
        return None
    if whole and whole.get('method') in ('loose-alias', 'author-scoped'):
        return None
    pv = _p25_preprocess(v)
    if _p25_whole_is_product(f, pv):  # G0/G0b
        return None
    parts = [p.strip() for p in _DASH_RE.split(pv) if p.strip()]
    if len(parts) != 2 or any(len(p) > 80 or _p25_is_junk(p)
                              for p in parts):
        return None
    # 2026-12-16 mech6 s2b: single-product guard -- both dash parts
    # inside the whole capture's brand/product/aliases means the dash
    # is inside one product name ('Stirling Soap Co. — Bakerstreet').
    if S2B_SINGLE_PRODUCT_GUARD_ALIAS_ENABLED and whole \
            and whole.get('id'):
        _we = BY_ID.get(whole['id']) or {}
        _wtoks = _whole_guard_toks(_we)
        if _wtoks and _guard_toks(parts[0]) and \
                _guard_toks(parts[0]) <= _wtoks and \
                _guard_toks(parts[1]) and \
                _guard_toks(parts[1]) <= _wtoks:
            return None
    resolved = []
    for part in parts:
        r = _p25_resolve_part(f, part, v)
        if not r or not _split_part_quality_ok(f, part, r):
            return None
        # 2026-12-16 mech6 s2b: a part sitting inside a different brand
        # named in the whole string is not its winner's product.
        if _split_part_brand_conflict(f, part, r, v):
            return None
        resolved.append(dict(r, part=part))
    if resolved[0]['id'] == resolved[1]['id']:  # G2
        return None
    # 2026-12-16 mech6 s2b: brand-product dash block -- (a) either
    # part's tokens sit inside the other winner's brand/product/alias
    # tokens (the dash joins a brand to its own product: 'Pinaud –
    # Citrus Musk EDC', 'Proraso – Menthol and Eucalyptus', 'RazoRock
    # – XXX', 'Zingari – Merchant', 'Summer Break – Picture Day'); or
    # (b) a part resolves to a product-less generic-brand entry whose
    # brand differs from the other winner's ('House of Mammoth –
    # Cerberus' guessing Noble Otter Cerberus). Olay routines survive:
    # both parts are product-bearing and cross-brand.
    if S2B_DASH_BRAND_PRODUCT_BLOCK_ENABLED:
        for i in (0, 1):
            j = 1 - i
            _oj = BY_ID.get(resolved[j]['id']) or {}
            _otoks = {t.rstrip('s') for t in
                      T(_oj.get('brand') or '') |
                      T(_oj.get('product') or '')}
            for _a in (_oj.get('aliases') or ()):
                _otoks |= {t.rstrip('s') for t in T(_a)}
            _otoks |= _brand_acronyms(_oj.get('brand') or '')
            if T(parts[i]) and \
                    {t.rstrip('s') for t in T(parts[i])} <= _otoks:
                return None
            _ei = BY_ID.get(resolved[i]['id']) or {}
            if not _ei.get('product') and _ei.get('brand') \
                    and _oj.get('brand') \
                    and N(_ei.get('brand')) != N(_oj.get('brand')):
                return None
    tier = 'tier-1' if any(r['tier'] == 'tier-1' for r in resolved) \
        else ('tier-2' if any(r['tier'] == 'tier-2' for r in resolved)
              else 'unverified')
    return {'split': resolved, 'method': 'composite-split', 'tier': tier}


# Ampersand split (2026-12-16 mech6 S2m, Jim ruled 2026-12-15): aftershave
# only, exactly two parts on ' & ' (Q290/Q316 HoM 'Splash & Balm' /
# 'Splash & Indigo - Balm'). G0 is bypassed ONLY when the whole-string
# exact/normalized alias itself contains '&' (a composite alias, e.g.
# the Z splash entry's only alias IS the 'Splash & Balm' string) --
# otherwise a whole product name blocks the split as usual. Both parts
# resolve via _p25_resolve_part (with the S2c G3 waiver for 2-token
# subset-rev parts); a bare format-word part ('Balm') resolves via
# same-brand/same-line reconstruction from the other part's entry
# (brand + line tokens + format word, looked up via _p25_resolve_part).
# The whole credit may equal one part (it IS a part). The shared
# part-quality guard rejects guessed-variant resolutions. Runs after
# _comma_amp_partial_split. Flag-gated; simulated 2026-12-16.
AMP_SPLIT_ENABLED = True
_AMP_FORMAT = frozenset({'splash', 'balm', 'toner', 'lotion', 'serum',
                         'oil', 'gel', 'cream', 'liniment', 'aftershave',
                         'edt', 'edp', 'cologne', 'tonic'})

def _amp_bare_format_part(f, part, other, whole=None):
    """Resolve a bare format-word part ('Balm') from the sibling part's
    resolved entry: brand + line tokens (the sibling's product tokens
    minus format/generic words, in order) + the format word, looked up
    via _p25_resolve_part. 'House of Mammoth Z (unscented) Splash' +
    'Balm' -> 'House of Mammoth z unscented Balm' -> Z balm
    (normalized). Returns {'id','method','tier'} or None."""
    if T(part) != {part.lower()} or part.lower() not in _AMP_FORMAT:
        return None
    e = BY_ID.get(other['id']) or {}
    brand = e.get('brand') or ''
    prod_toks = N(e.get('product') or '').split()
    line = [t for t in prod_toks
            if t not in _AMP_FORMAT and t not in _VETO_GENERIC]
    if not brand or not line:
        return None
    cand = (brand + ' ' + ' '.join(line) + ' ' + part).strip()
    return _p25_resolve_part(f, cand, whole)

def _amp_try_split(f, v, whole):
    """Ampersand composite split for aftershave; see AMP_SPLIT_ENABLED
    comment. Output schema is the same as P-25."""
    if not SPLIT_ENABLED or not AMP_SPLIT_ENABLED or f != 'aftershave' \
            or not v:
        return None
    if whole and whole.get('method') in ('loose-alias', 'author-scoped'):
        return None
    pv = _p25_preprocess(v)
    # G0 bypass: the whole-string claim rests on a composite alias
    # (the alias itself contains '&'), so the whole is not one product.
    # The alias is HTML-unescaped before comparing: the catalog stores
    # '&amp;' while _p25_preprocess unescapes pv to '&'.
    _composite_alias = False
    if whole and whole.get('id'):
        e = BY_ID.get(whole['id']) or {}
        cands = list(e.get('aliases') or ())
        if e.get('brand') and e.get('product'):
            cands.append(f"{e['brand']} {e['product']}")
        for a in cands:
            au = html.unescape(a)
            if '&' in au and (au == pv or N(au) == N(pv)):
                _composite_alias = True
                break
    if not _composite_alias and _p25_whole_is_product(f, pv):  # G0/G0b
        return None
    parts = [p.strip() for p in pv.split(' & ') if p.strip()]
    if len(parts) != 2 or any(len(p) > 80 or _p25_is_junk(p)
                              for p in parts):
        return None
    # 2026-12-16 mech6 s2b: single-product guard -- both '&' parts
    # inside the whole capture's brand/product/aliases means the '&'
    # is inside one product name ('Stirling Gin & Tonic balm',
    # 'Lucky Tiger Aftershave & Face Tonic').
    if S2B_SINGLE_PRODUCT_GUARD_ALIAS_ENABLED and whole \
            and whole.get('id'):
        _we = BY_ID.get(whole['id']) or {}
        _wtoks = _whole_guard_toks(_we)
        if _wtoks and _guard_toks(parts[0]) and \
                _guard_toks(parts[0]) <= _wtoks and \
                _guard_toks(parts[1]) and \
                _guard_toks(parts[1]) <= _wtoks:
            return None
    # Resolve both parts; a bare format-word part uses the sibling's
    # entry for reconstruction (tried after the direct resolution).
    direct = [_p25_resolve_part(f, p, v) for p in parts]
    resolved = [None, None]
    for i, (part, r) in enumerate(zip(parts, direct)):
        if r and _split_part_quality_ok(f, part, r):
            resolved[i] = dict(r, part=part)
    for i, part in enumerate(parts):
        if resolved[i] is None and len(T(part)) == 1:
            j = 1 - i
            if resolved[j] is not None:
                r = _amp_bare_format_part(f, part, resolved[j], v)
                if r and _split_part_quality_ok(f, part, r):
                    resolved[i] = dict(r, part=part)
    if any(r is None for r in resolved):
        return None
    # 2026-12-16 mech6 s2b: a part sitting inside a different brand
    # named in the whole string is not its winner's product.
    for i, part in enumerate(parts):
        if _split_part_brand_conflict(f, part, resolved[i], v):
            return None
    if resolved[0]['id'] == resolved[1]['id']:  # G2
        return None
    tier = 'tier-1' if any(r['tier'] == 'tier-1' for r in resolved) \
        else ('tier-2' if any(r['tier'] == 'tier-2' for r in resolved)
              else 'unverified')
    return {'split': resolved, 'method': 'composite-split', 'tier': tier}


def build_derived_razor_formats(years):
    """Phase 0 for P-14: derive each razor entry's blade format from
    this run's unambiguous pairings with specific (non-bare) blade
    strings. A razor entry earns a format with >=3 tally posts and
    >=90% purity. Populates DERIVED_RAZOR_FORMAT."""
    tally = defaultdict(Counter)
    for year in years:
        try:
            data = json.load(open(f'{SOTD}sotd_{year}_full.json'))
        except FileNotFoundError:
            continue
        for e in data:
            rv, bv = e.get('razor'), e.get('blade')
            if not rv or not bv: continue
            rb = _base_result('razor', rv)
            bb = _base_result('blade', bv)
            if not rb or 'id' not in rb or not bb or 'id' not in bb: continue
            if bb.get('probabilistic'): continue  # P-15 picks are not format evidence
            if bare_brand_key(bv): continue
            be = BY_ID[bb['id']]
            if (be.get('product') or '') == 'Unspecified': continue
            f = entry_format(be)
            if f: tally[rb['id']][f] += 1
    DERIVED_RAZOR_FORMAT.clear()
    for rid, c in tally.items():
        top, n = c.most_common(1)[0]
        tot = sum(c.values())
        if n >= 3 and tot >= 3 and n >= 0.9 * tot:
            DERIVED_RAZOR_FORMAT[rid] = top
    print(f'derived razor formats: {len(DERIVED_RAZOR_FORMAT)} razor entries')

def run_year(year):
    data = json.load(open(f'{SOTD}sotd_{year}_full.json'))
    stats = {}
    p14_counter = {'blade': 0, 'razor': 0}
    ffilter_counter = {'blade': 0, 'razor': 0}
    for e in data:
        m = {}
        # P-14: contextual blade/razor resolution for this post.
        finals = {}
        if e.get('blade') or e.get('razor'):
            rb = _base_result('razor', e['razor']) if e.get('razor') else None
            bb = _base_result('blade', e['blade']) if e.get('blade') else None
            r_fmt = _result_format(rb, 'razor')
            # A P-15 loose blade pick is probabilistic; do not use it as
            # a format signal for resolving the paired razor.
            b_fmt = None if (bb and bb.get('probabilistic')) else \
                _result_format(bb, 'blade')
            bf = _p14_blade(e.get('blade'), bb, r_fmt, p14_counter) \
                if e.get('blade') else None
            # Hard P-14 constraint: void a default blade hit that
            # resolves against the razor's format (fallback chain
            # inside). The blade format signal for the razor pass is
            # then taken from the filtered result.
            bf = _format_filter('blade', e.get('blade'), bf, r_fmt,
                                ffilter_counter)
            b_fmt = _result_format(bf, 'blade')
            rf = _p14_razor(e.get('razor'), rb, b_fmt, p14_counter) \
                if e.get('razor') else None
            # Symmetrically, void a default razor hit that resolves
            # against the (filtered) blade format.
            rf = _format_filter('razor', e.get('razor'), rf, b_fmt,
                                ffilter_counter)
            finals = {'blade': bf, 'razor': rf}
        for f in SIMPLE_FIELDS:
            v = e.get(f)
            st = stats.setdefault(f, {'fields': 0, 'matched': 0, 'ambiguous': 0,
                                      'matched_t1': 0, 'matched_t2': 0,
                                      'matched_uv': 0, 'matched_loose': 0,
                                      'split_rows': 0, 'split_parts': 0,
                                      'unmatched': Counter()})
            if v:
                st['fields'] += 1
                r = finals[f] if f in finals else _base_result(f, v)
                # §B4: author-scoped aliases apply per post, after the
                # string-only and P-14 contextual passes, and only to an
                # ambiguous/missed result (checked inside).
                scoped = author_scoped_match(f, v, e.get('author'), r)
                if scoped: r = scoped
                # P-25: composite split -- a field string joining two or
                # more products splits so each part matches its own
                # entry. Failing any guard clause leaves the
                # whole-string result untouched.
                split = _p25_try_split(f, v, r)
                if not split:
                    # Comma carve-out (variant (e), 2026-11-17): paren-
                    # aware comma splits, strict exact/normalized-only
                    # part resolution + alum fallback + weak-only P5.
                    # Runs only when P-25 did not fire (incremental
                    # rows only); soap is held.
                    split = _comma_try_split(f, v, r)
                if not split:
                    # And-join split (2026-12-06): strict both-sides
                    # resolution only; brand-internal 'and' never
                    # splits. Runs last, incremental rows only.
                    split = _and_try_split(f, v, r)
                if not split:
                    split = _comma_amp_partial_split(f, v, r)
                if not split:
                    # Em-dash split (2026-12-16 mech6 S2d) and
                    # ampersand split (2026-12-16 mech6 S2m).
                    split = _dash_try_split(f, v, r)
                if not split:
                    split = _amp_try_split(f, v, r)
                if split: r = split
                if r and 'split' in r:
                    # A split row counts once in coverage (best part
                    # tier); each part is one use of its product in
                    # the stored match. Split rows/parts are tallied
                    # separately below.
                    st['matched'] += 1
                    if r['tier'] == 'tier-2':
                        st['matched_t2'] += 1
                    else:
                        st['matched_t1'] += 1
                    st['split_rows'] += 1
                    st['split_parts'] += len(r['split'])
                elif r and 'id' in r:
                    st['matched'] += 1
                    if r.get('probabilistic') or r.get('method') == 'loose-alias':
                        # P-15: resolved, but probable -- its own sub-line,
                        # never folded into the certain tier counts.
                        st['matched_loose'] += 1
                    elif r.get('tier') == 'tier-2':
                        st['matched_t2'] += 1
                    elif r.get('tier') == 'unverified':
                        st['matched_uv'] += 1
                    else:
                        st['matched_t1'] += 1
                elif r and 'ambiguous' in r: st['ambiguous'] += 1
                else: st['unmatched'][v] += 1
                m[f] = r
            else:
                m[f] = None
        v = e.get('brush')
        st = stats.setdefault('brush', {'fields': 0, 'matched': 0, 'ambiguous': 0,
                                        'matched_t1': 0, 'matched_t2': 0,
                                        'matched_uv': 0, 'matched_loose': 0,
                                        'unmatched': Counter(), 'kinds': Counter()})
        if v:
            st['fields'] += 1
            if v not in BRUSH_CACHE: BRUSH_CACHE[v] = match_brush(v)
            r = BRUSH_CACHE[v]
            st['kinds'][r['kind']] += 1
            if r['kind'] == 'ambiguous': st['ambiguous'] += 1
            elif r['kind'] == 'unmatched': st['unmatched'][v] += 1
            else:
                st['matched'] += 1
                if r.get('tier') == 'tier-2':
                    st['matched_t2'] += 1
                elif r.get('tier') == 'unverified':
                    st['matched_uv'] += 1
                else:
                    st['matched_t1'] += 1
            m['brush'] = r
        else:
            m['brush'] = None
        e['matches'] = m
    for f in ('blade', 'razor'):
        st = stats.setdefault(f, {'fields': 0, 'matched': 0, 'ambiguous': 0,
                                  'matched_t1': 0, 'matched_t2': 0,
                                  'matched_uv': 0, 'matched_loose': 0,
                                  'unmatched': Counter()})
        st['p14'] = p14_counter[f]
        st['ffilter'] = ffilter_counter[f]
    with open(f'{SOTD}matched_{year}.json', 'w') as f:
        json.dump(data, f, ensure_ascii=False)
    return stats

def main():
    years = [int(x) for x in sys.argv[1:]] or [2026, 2025, 2024, 2022]
    build_derived_razor_formats(years)
    all_stats = {}
    for y in years:
        all_stats[y] = run_year(y)
        print('done', y)
    n_uv = sum(1 for e in merged if e.get('status') == 'unverified')
    n_mid = sum(1 for e in merged if e.get('status') in MID_STATUSES)
    lines = ['# Coverage report — central merge matcher (match_all.py)',
             f'Catalog: catalog_merged/ shards ({len(merged)} entries, of which {n_mid} tier-2 '
             f'(attested/corroborated) and {n_uv} unverified-tier). '
             'Match order: exact alias -> normalized -> token-subset -> reverse-subset; ambiguous never forced.',
             'Three tiers (P-13): tier-1 = matched to a verified or needs-review entry; tier-2 = matched to an '
             'attested or corroborated entry (match_method "tier-2"); unverified = matched to an '
             'unverified-tier entry (match_method "unverified"); addressable = tier-1 + tier-2 + unverified + probable. '
             'Resolution precedence is tier-1 > tier-2 > unverified, and every stored match records its tier. '
             'Probable (P-15): a declared loose alias governs its string unless an explicit exact/normalized '
             'certain alias uniquely identifies it; subset inference, ambiguities, and misses all yield to it. '
             'Its stored match has method "loose-alias", probabilistic=true, and the alias basis_share. '
             'Author-scoped (§B4): a declared author_scoped_alias resolves an ambiguous/missed string for '
             'that one author only, on documentary proof (method "author-scoped"); it counts in its certain tier. '
             'Probable counts form their own sub-line and are included in addressable, but never in certain tier-1/tier-2/unverified counts. '
             'Format agreement (P-14): cross-format blade/razor ambiguities and bare multi-format brand strings '
             'are decided by the paired razor/blade format in the same post (method suffix "+razor-format" / '
             '"+blade-format", or method "razor-format" for bare-brand picks). '
             'Hard constraint (P-14): no default (popularity, P-15 loose, bare-brand, or bare-decisive subset '
             'capture) resolves a blade against the paired razor\'s format, or a razor against the paired blade\'s '
             'format; voided defaults fall back to a format-scoped loose alias, the certain match within the '
             'format, a brand-pool ambiguity in the format, or unresolved. '
             'Still-unmatched strings are documented non-products/parser artifacts and parked candidate-alias clusters.',
             'Brush kinds: complete / composite / knot_only / handle_only / series all count as matched. '
             'P-25 composite splits: a field string joining two or more products (per-field separators; guard G0-G6) '
             'splits at match time so each part matches its own entry; each part counts as one use of its product. '
             'Split rows count once in the coverage table (best part tier); the per-year P-25 line gives rows split '
             'and part attributions.', '']
    tot = {}
    for y in years:
        lines.append(f'## {y}')
        lines.append('| category | fields | tier-1 | tier-2 | unverified | probable | ambiguous | unmatched | % tier-1 | % tier-2 | % probable | % addressable |')
        lines.append('|---|---|---|---|---|---|---|---|---|---|---|---|')
        for f in ['blade', 'razor', 'soap', 'aftershave', 'fragrance', 'brush']:
            st = all_stats[y][f]
            p1 = 100.0 * st['matched_t1'] / st['fields'] if st['fields'] else 0
            p2 = 100.0 * st['matched_t2'] / st['fields'] if st['fields'] else 0
            pp = 100.0 * st['matched_loose'] / st['fields'] if st['fields'] else 0
            pa = 100.0 * st['matched'] / st['fields'] if st['fields'] else 0
            lines.append(f"| {f} | {st['fields']} | {st['matched_t1']} | {st['matched_t2']} | {st['matched_uv']} | {st['matched_loose']} | {st['ambiguous']} | "
                         f"{sum(st['unmatched'].values())} | {p1:.1f}% | {p2:.1f}% | {pp:.1f}% | {pa:.1f}% |")
            t = tot.setdefault(f, {'fields': 0, 'matched': 0, 'matched_t1': 0,
                                   'matched_t2': 0, 'matched_loose': 0,
                                   'matched_uv': 0, 'ambiguous': 0, 'unmatched': 0,
                                   'split_rows': 0, 'split_parts': 0})
            t['fields'] += st['fields']; t['matched'] += st['matched']
            t['matched_t1'] += st['matched_t1']; t['matched_t2'] += st['matched_t2']
            t['matched_uv'] += st['matched_uv']; t['matched_loose'] += st['matched_loose']
            t['ambiguous'] += st['ambiguous']; t['unmatched'] += sum(st['unmatched'].values())
            t['split_rows'] += st.get('split_rows', 0); t['split_parts'] += st.get('split_parts', 0)
        bk = all_stats[y]['brush'].get('kinds', {})
        if bk:
            lines.append('')
            lines.append('Brush kinds: ' + ', '.join(f'{k} {v}' for k, v in sorted(bk.items())))
        p14b = all_stats[y]['blade'].get('p14', 0)
        p14r = all_stats[y]['razor'].get('p14', 0)
        if p14b or p14r:
            lines.append(f'P-14 format-agreement resolutions: blade {p14b} (decided by razor format), razor {p14r} (decided by blade format).')
        ffb = all_stats[y]['blade'].get('ffilter', 0)
        ffr = all_stats[y]['razor'].get('ffilter', 0)
        if ffb or ffr:
            lines.append(f'P-14 hard filter: defaults voided by the paired format — blade {ffb}, razor {ffr} (fallback: scoped loose alias, certain match within format, brand-pool ambiguity, unresolved).')
        srows = {f: (all_stats[y][f].get('split_rows', 0), all_stats[y][f].get('split_parts', 0))
                 for f in ['blade', 'razor', 'soap', 'aftershave', 'fragrance']}
        if any(n for n, _p in srows.values()):
            lines.append('P-25 composite splits (rows split / part attributions): ' +
                         ', '.join(f'{f} {n}/{p}' for f, (n, p) in srows.items() if n) + '.')
        lines.append('')
    lines.append('## All years combined')
    lines.append('| category | fields | tier-1 | tier-2 | unverified | probable | ambiguous | unmatched | % tier-1 | % tier-2 | % probable | % addressable |')
    lines.append('|---|---|---|---|---|---|---|---|---|---|---|---|')
    for f in ['blade', 'razor', 'soap', 'aftershave', 'fragrance', 'brush']:
        t = tot[f]
        p1 = 100.0 * t['matched_t1'] / t['fields'] if t['fields'] else 0
        p2 = 100.0 * t['matched_t2'] / t['fields'] if t['fields'] else 0
        pp = 100.0 * t['matched_loose'] / t['fields'] if t['fields'] else 0
        pa = 100.0 * t['matched'] / t['fields'] if t['fields'] else 0
        lines.append(f"| {f} | {t['fields']} | {t['matched_t1']} | {t['matched_t2']} | {t['matched_uv']} | {t['matched_loose']} | {t['ambiguous']} | {t['unmatched']} | {p1:.1f}% | {p2:.1f}% | {pp:.1f}% | {pa:.1f}% |")
    if any(tot[f].get('split_rows', 0) for f in tot):
        lines.append('P-25 composite splits, all years (rows split / part attributions): ' +
                     ', '.join(f"{f} {tot[f]['split_rows']}/{tot[f]['split_parts']}"
                               for f in ['blade', 'razor', 'soap', 'aftershave', 'fragrance']
                               if tot[f].get('split_rows', 0)) + '.')
    lines.append('')
    for y in years:
        for f in ['blade', 'razor', 'soap', 'aftershave', 'fragrance', 'brush']:
            st = all_stats[y][f]
            lines.append(f'## Top unmatched — {y} {f}')
            for s, n in st['unmatched'].most_common(20):
                lines.append(f'- ({n}) {s}')
            lines.append('')
    with open(CAT + 'coverage_report.md', 'w') as f:
        f.write('\n'.join(lines))
    print('wrote coverage_report.md')

if __name__ == '__main__':
    main()
