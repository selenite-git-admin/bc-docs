#!/usr/bin/env python3
"""Writing rules RL-103 and RL-111 to RL-121 (mechanical parts): a shrink-only gate over reference text.

Each rule below is checked only in the part a machine can judge; the judgement remainder stays a reviewer step beside it.
  RL-103  a prohibited form from the locked Glossary export (docs/governance/glossary/prohibited-forms-export.json) outside
          code, quotations, and exempt business terms; context-dependent forms emit WARNING RL-103-review and never fail
  RL-111  "contract version" in a sentence with no cue that it is about one particular version (heuristic)
  RL-112  the bare word "contract" not preceded by a contract kind (heuristic)
  RL-113  a sentence that starts with a filler opener ("This rule requires that", "It should be noted that", "In order to", ...)
  RL-114  a descriptive sentence over 25 words, a numbered procedure step over 20 words, or a semicolon chain
  RL-115  a passive-voice sentence without a refusal or state cue (heuristic)
  RL-116  a contraction, or the words you, we, I, outside code and quotations
  RL-117  a forbidden word (pipeline, ingest, transform, materialize, flow, stage, job, downstream, upstream, refresh,
          recompute, process, with their inflections) outside code and quotations
  RL-118  a phrase that docs/reference/vocabulary.md lists as not approved, outside quotations and code
  RL-119  a number of things with no read date or limit cue in the sentence (heuristic)
  RL-120  a bare state word standing alone as a table cell, heading or list item
  RL-121  no mechanical check: whether a word is a "new status word" is judgement; the check of RL-118 covers the listed words.

Scope: markdown under the section folders listed in SCOPE_DIRS (plus docs/governance/adrs/ for RL-103 only). Generated
references, the archive, evidence, other governance files, and the vocabulary and glossary pages are out of scope (they quote
the words the rules forbid).
Shrink-only baseline: docs-control/writing-rules-baseline.json holds the count per rule and file. A count above its baseline
is NEW and fails; a count below is STALE and fails until the baseline is lowered with --write-baseline (which refuses a raise).
A scan that reads fewer than MIN_FILES files fails (RL-65), and a missing, unparsable, or empty RL-103 export fails at once.
Pure stdlib.

Usage: check_writing_rules.py [--write-baseline] [--self-test] [--list RULE] [--against-base REF] [--check FILE ...] [--warnings]
--against-base REF compares the committed baseline with the one at REF and fails on any raised or new count, so a hand edit of the JSON cannot raise it.
"""
import json
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
BASELINE = ROOT / 'docs-control' / 'writing-rules-baseline.json'
PROHIBITED_EXPORT = ROOT / 'docs' / 'governance' / 'glossary' / 'prohibited-forms-export.json'
BUSINESS_EXEMPT = ROOT / 'docs-control' / 'rl103-business-exempt.txt'
SCOPE_DIRS = ['overview', 'foundation', 'operating-model', 'implementation', 'ai', 'development', 'onboarding',
              'operations', 'compliance']
EXTRA_SCOPE = ['reference/runbooks']
MIN_FILES = 50
RULES = ['RL-103', 'RL-111', 'RL-112', 'RL-113', 'RL-114', 'RL-115', 'RL-116', 'RL-117', 'RL-118', 'RL-119', 'RL-120']
TRAILING_PAREN = re.compile(r'\s*\([^)]*\)\s*$')
_RL103_CACHE = {}


class ProhibitedExportError(RuntimeError):
    """Raised when the RL-103 prohibited-forms export is missing, unparsable, or empty."""


def clear_rl103_cache():
    _RL103_CACHE.clear()

KINDS = r'(?:source|admission|observation|canonical|metric|intervention|ai|action|alert|reader)'
FORBIDDEN = r'(?:pipelines?|ingest(?:s|ed|ing|ion)?|transform(?:s|ed|ing|ation|ations)?|materializ(?:e|es|ed|ing|ation)|flows?|stages?|jobs?|downstream|upstream|refresh(?:es|ed|ing)?|recomput(?:e|es|ed|ing|ation)|process(?:es|ed|ing)?)'
OPENERS = [r'this rule (?:requires|states|says|ensures|specifies) that', r'it should be noted that', r'it is (?:important|worth noting|worth mentioning) (?:to note )?that',
           r'note that', r'please note that', r'in order to', r'it is worth noting that', r'it goes without saying that']
CONTRACTION = re.compile(r"\b(?:can't|cannot've|don't|doesn't|didn't|won't|wouldn't|shouldn't|couldn't|isn't|aren't|wasn't|weren't|hasn't|haven't|hadn't|it's|that's|there's|here's|what's|let's|he's|she's|they're|we're|you're|we've|you've|they've|we'll|you'll|they'll|i'm|i've|i'll|i'd|we'd|you'd|they'd)\b", re.I)
PRONOUN = re.compile(r"\b(?:you|your|yours|we)\b", re.I)
# "I" alone is also a roman numeral and a label; only the lowercase-after form "I <verb>" counts.
PRONOUN_I = re.compile(r"(?:(?<=[.!?]\s)|(?<=^))I\s+(?:am|have|will|would|can|should|think|need|want|ruled|decide|approve|do|did|was|read|use|see|agree|propose|recommend)\b|\bI'm\b")
# Phrases vocabulary.md section 4 and S2.5 list as not approved, each unambiguous enough to flag as plain text.
NOT_APPROVED = ['activated', 'entitled', 'onboarded', 'enrolled', 'seeded', 'runtime-live', 'snapshot-backed', 'runtime-ready',
                'platform ready', 'chain complete', 'un-realized', 'de-realized', 'second tenant', 'first customer', 'customer tenant']
STATE_WORDS = {'available', 'unavailable', 'enabled', 'disabled', 'archived', 'active', 'inactive', 'ready', 'blocked', 'live'}
PASSIVE = re.compile(r'\b(?:is|are|was|were|been|being)\s+(?:\w+ly\s+)?(?:\w{3,}ed|made|done|shown|given|bound|chosen|drawn|known|sent|held|kept|built|written|seen|taken|found|left|put|run|set|read)\b', re.I)
PASSIVE_OK = re.compile(r'\b(?:refused|rejected|blocked|failed|superseded|archived|retired|withdrawn|expired|denied|stopped)\b', re.I)
COUNT = re.compile(r'\b(?:[2-9]|[1-9]\d+)\s+(?:[A-Za-z-]+\s+)?(?:rules|repos|repositories|tables|columns|files|metrics|contracts|versions|tenants|chapters|checks|ADRs|decisions|rows|services|routes|endpoints|steps|gaps|tasks|workflows|actors|states|fields)\b')
COUNT_OK = re.compile(r'\b(?:at most|at least|up to|limit|more than|fewer than|no more than|maximum|minimum|per|exactly)\b|\b\d{4}-\d{2}-\d{2}\b|\bread (?:at|on|from)\b|\bfirst \d|\bnext \d', re.I)
VERSION_CUE = re.compile(r'\b(?:pin|pins|pinned|pinning|activat\w*|active version|immutab\w*|supersed\w*|evidence|cite\w*|citation|particular|this version|that version|one version|each version|the version|a version|latest|current version|approved version|draft version|certif\w*|retire\w*|new version|next version|prior version|previous version|older version)\b', re.I)
WORD = re.compile(r"[A-Za-z0-9][A-Za-z0-9'_./-]*")


def in_scope(path):
    if not path.endswith('.md'):
        return False
    rel = path[len('docs/'):] if path.startswith('docs/') else None
    if rel is None:
        return False
    if rel in ('reference/vocabulary.md',) or rel.startswith('reference/glossary'):
        return False
    return any(rel.startswith(d + '/') for d in SCOPE_DIRS + EXTRA_SCOPE)


def in_rl103_scope(path):
    if not path.endswith('.md'):
        return False
    if in_scope(path):
        return True
    rel = path[len('docs/'):] if path.startswith('docs/') else None
    if rel is None:
        return False
    if rel in ('reference/vocabulary.md',) or rel.startswith('reference/glossary') or rel.startswith('governance/glossary'):
        return False
    return rel.startswith('governance/adrs/')


def tracked_files():
    out = subprocess.check_output(['git', 'ls-files', '-z', 'docs'], cwd=ROOT)
    paths = [p for p in out.decode('utf-8', 'surrogateescape').split('\0') if p]
    return [p for p in paths if in_rl103_scope(p)]


def _compile_phrase_regex(phrases):
    ordered = sorted({p for p in phrases if p}, key=lambda s: (-len(s), s.lower()))
    if not ordered:
        return None
    parts = [r'\s+'.join(re.escape(w) for w in p.split()) for p in ordered]
    return re.compile(r'\b(?:' + '|'.join(parts) + r')\b', re.I)


def load_business_exemptions(exempt_path=None):
    path = Path(exempt_path) if exempt_path is not None else BUSINESS_EXEMPT
    if not path.exists():
        return []
    out = []
    for raw in path.read_text(encoding='utf-8').splitlines():
        line = raw.strip()
        if line and not line.startswith('#'):
            out.append(line)
    return out


_BUSINESS_TERM_RE = []


def without_business_terms(text):
    """RL-117 business-term exemption (owner ruling 2026-12-14, TSK-880689): a forbidden word that is part of
    a Glossary business term (docs-control/rl103-business-exempt.txt, the list RL-103 uses), such as the
    "flow" of "cash flow", is not a breach. The term's span, with an optional plural s, is blanked first."""
    if not _BUSINESS_TERM_RE:
        terms = load_business_exemptions()
        parts = [r'\s+'.join(re.escape(w) for w in term.split()) + r's?' for term in sorted(set(terms), key=lambda s: -len(s))]
        _BUSINESS_TERM_RE.append(re.compile(r'\b(?:' + '|'.join(parts) + r')\b', re.I) if parts else None)
    rx = _BUSINESS_TERM_RE[0]
    return rx.sub(' ', text) if rx else text


def _merge_rule_meta(bucket, key, base, replacement):
    if key not in bucket:
        bucket[key] = {'phrase': base, 'replacement': replacement, '_repls': [replacement] if replacement else []}
        return
    if replacement and replacement not in bucket[key]['_repls']:
        bucket[key]['_repls'].append(replacement)
        bucket[key]['replacement'] = ' | '.join(bucket[key]['_repls'])


def load_rl103_rules(export_path=None, exempt_path=None):
    exp = Path(export_path) if export_path is not None else PROHIBITED_EXPORT
    exm = Path(exempt_path) if exempt_path is not None else BUSINESS_EXEMPT
    cache_key = (str(exp), str(exm))
    if cache_key in _RL103_CACHE:
        return _RL103_CACHE[cache_key]
    try:
        raw_text = exp.read_text(encoding='utf-8')
    except OSError as exc:
        raise ProhibitedExportError(f'check_writing_rules: RL-103 export missing or unreadable: {exp} ({exc})') from exc
    try:
        data = json.loads(raw_text)
    except json.JSONDecodeError as exc:
        raise ProhibitedExportError(f'check_writing_rules: RL-103 export is unparsable JSON: {exp}: {exc}') from exc
    items = data.get('items') if isinstance(data, dict) else None
    if not isinstance(items, list):
        raise ProhibitedExportError(f'check_writing_rules: RL-103 export missing "items" list: {exp}')
    if not items:
        raise ProhibitedExportError(f'check_writing_rules: RL-103 export has zero items (RL-65): {exp}')
    hard_meta, ctx_meta, business_terms = {}, {}, list(load_business_exemptions(exm))
    for item in items:
        if not isinstance(item, dict):
            continue
        if item.get('term_kind') == 'business' and item.get('term_name'):
            business_terms.append(str(item['term_name']).strip())
        phrase = str(item.get('phrase') or '').strip()
        if not phrase:
            continue
        had_paren = bool(TRAILING_PAREN.search(phrase))
        base = TRAILING_PAREN.sub('', phrase).strip()
        if not base:
            continue
        is_ctx = bool(item.get('context_rule')) or had_paren
        key = ' '.join(base.split()).lower()
        repl = str(item.get('replacement') or '').strip()
        _merge_rule_meta(ctx_meta if is_ctx else hard_meta, key, base, repl)
    for key in hard_meta:
        ctx_meta.pop(key, None)
    if not hard_meta and not ctx_meta:
        raise ProhibitedExportError(f'check_writing_rules: RL-103 export yielded zero matchable phrases (RL-65): {exp}')
    bundle = {
        'hard_meta': hard_meta,
        'ctx_meta': ctx_meta,
        'hard_re': _compile_phrase_regex(m['phrase'] for m in hard_meta.values()),
        'ctx_re': _compile_phrase_regex(m['phrase'] for m in ctx_meta.values()),
        'exempt_re': _compile_phrase_regex(business_terms),
    }
    _RL103_CACHE[cache_key] = bundle
    return bundle


def _keep_newlines(match):
    return '\n' * match.group(0).count('\n') + ' '


def strip_inline_lines(text):
    """Same inline exclusions as strip_inline(quotes=True), preserving newline offsets for line numbers."""
    text = re.sub(r'`[^`]*`', _keep_newlines, text)
    text = re.sub(r'\]\([^)]*\)', lambda m: ']' + '\n' * m.group(0).count('\n'), text)
    text = re.sub(r'<[^>]+>', _keep_newlines, text)
    text = re.sub(r'[*_]{1,3}(?=\S)', '', text)
    text = re.sub(r'"[^"]*"|“[^”]*”', _keep_newlines, text)
    return text


def blocks_with_lines(source):
    """Yield (kind, start_line, text) tuples preserving 1-based line numbers and paragraph line breaks."""
    lines = source.split('\n')
    offset = 0
    if lines and lines[0].strip() == '---':
        for i in range(1, len(lines)):
            if lines[i].strip() == '---':
                lines = lines[i + 1:]
                offset = i + 1
                break
    fence = False
    para, para_start, kind, out = [], 0, 'para', []

    def flush():
        nonlocal para, para_start, kind
        if para:
            out.append((kind, para_start, '\n'.join(para)))
        para, para_start, kind = [], 0, 'para'

    for idx, raw in enumerate(lines, start=offset + 1):
        line = raw.rstrip()
        if line.lstrip().startswith('```') or line.lstrip().startswith('~~~'):
            flush()
            fence = not fence
            continue
        if fence:
            continue
        s = line.strip()
        if not s or s.startswith('>') or s.startswith('<!--'):
            flush()
            continue
        if s.startswith('#'):
            flush()
            out.append(('heading', idx, s.lstrip('#').strip()))
            continue
        if s.startswith('|'):
            flush()
            cells = [c.strip() for c in s.strip('|').split('|')]
            if not all(re.fullmatch(r':?-{3,}:?', c) for c in cells if c):
                out.extend(('cell', idx, c) for c in cells if c)
            continue
        m = re.match(r'^(\s*)(\d+[.)]|[-*+])\s+(.*)$', line)
        if m:
            flush()
            kind = 'step' if m.group(2)[0].isdigit() else 'item'
            para_start = idx
            para.append(m.group(3))
            continue
        if not para:
            para_start = idx
        para.append(s)
    flush()
    return out


def rl103_findings_for(source, path='<input>'):
    """Return (hits, warnings) for RL-103 in one markdown source."""
    rules = load_rl103_rules()
    hard_re, ctx_re, exempt_re = rules['hard_re'], rules['ctx_re'], rules['exempt_re']
    hard_meta, ctx_meta = rules['hard_meta'], rules['ctx_meta']
    hits, warnings = [], []
    for _, start_line, text in blocks_with_lines(source):
        prose = strip_inline_lines(text)
        exempt_spans = [(m.start(), m.end()) for m in exempt_re.finditer(prose)] if exempt_re else []
        hard_spans = []
        if hard_re:
            for m in hard_re.finditer(prose):
                if any(a <= m.start() and m.end() <= b for a, b in exempt_spans):
                    continue
                hard_spans.append((m.start(), m.end()))
                key = ' '.join(m.group(0).split()).lower()
                meta = hard_meta[key]
                hits.append({
                    'rule': 'RL-103',
                    'file': path,
                    'line': start_line + prose.count('\n', 0, m.start()),
                    'phrase': meta['phrase'],
                    'matched': m.group(0),
                    'replacement': meta['replacement'],
                })
        if ctx_re:
            for m in ctx_re.finditer(prose):
                if any(a <= m.start() and m.end() <= b for a, b in exempt_spans):
                    continue
                if any(a < m.end() and m.start() < b for a, b in hard_spans):
                    continue
                key = ' '.join(m.group(0).split()).lower()
                meta = ctx_meta[key]
                warnings.append({
                    'rule': 'RL-103-review',
                    'file': path,
                    'line': start_line + prose.count('\n', 0, m.start()),
                    'phrase': meta['phrase'],
                    'matched': m.group(0),
                    'replacement': meta['replacement'],
                })
    return hits, warnings


def format_rl103_hit(hit):
    return f"RL-103 {hit['file']}:{hit['line']}: \"{hit['phrase']}\" -> {hit['replacement']}"


def format_rl103_warning(warn):
    return f"WARNING RL-103-review {warn['file']}:{warn['line']}: \"{warn['phrase']}\" -> {warn['replacement']}"


def strip_inline(text, quotes=True):
    """Remove inline code, link targets and markup; optionally the text inside double quotes."""
    text = re.sub(r'`[^`]*`', ' ', text)
    text = re.sub(r'\]\([^)]*\)', ']', text)
    text = re.sub(r'<[^>]+>', ' ', text)
    text = re.sub(r'[*_]{1,3}(?=\S)', '', text)
    if quotes:
        text = re.sub(r'"[^"]*"|“[^”]*”', ' ', text)
    return text


def blocks(source):
    """Yield (kind, text) blocks of prose from a markdown source: 'step' (numbered item), 'item', 'para', 'cell', 'heading'."""
    lines = source.split('\n')
    if lines and lines[0].strip() == '---':
        for i in range(1, len(lines)):
            if lines[i].strip() == '---':
                lines = lines[i + 1:]
                break
    fence = False
    para = []
    kind = 'para'
    out = []

    def flush():
        nonlocal para, kind
        if para:
            out.append((kind, ' '.join(para)))
        para, kind = [], 'para'

    for raw in lines:
        line = raw.rstrip()
        if line.lstrip().startswith('```') or line.lstrip().startswith('~~~'):
            flush()
            fence = not fence
            continue
        if fence:
            continue
        s = line.strip()
        if not s or s.startswith('>') or s.startswith('<!--'):
            flush()
            continue
        if s.startswith('#'):
            flush()
            out.append(('heading', s.lstrip('#').strip()))
            continue
        if s.startswith('|'):
            flush()
            cells = [c.strip() for c in s.strip('|').split('|')]
            if not all(re.fullmatch(r':?-{3,}:?', c) for c in cells if c):
                out.extend(('cell', c) for c in cells if c)
            continue
        m = re.match(r'^(\s*)(\d+[.)]|[-*+])\s+(.*)$', line)
        if m:
            flush()
            kind = 'step' if m.group(2)[0].isdigit() else 'item'
            para.append(m.group(3))
            continue
        para.append(s)
    flush()
    return out


ABBREV = re.compile(r'\b(?:e\.g|i\.e|etc|vs|no|fig|approx|cf|al)\.$', re.I)


def sentences(text):
    parts = re.split(r'(?<=[.!?])\s+(?=[A-Z0-9"(\[])', text)
    out, buf = [], ''
    for p in parts:
        buf = (buf + ' ' + p).strip() if buf else p
        if ABBREV.search(buf):
            continue
        out.append(buf)
        buf = ''
    if buf:
        out.append(buf)
    return [s.strip() for s in out if s.strip()]


def wordcount(sentence):
    return len(WORD.findall(sentence))


GENERIC_CUE = re.compile(r'\b(?:every|each|any|all|kinds?|famil(?:y|ies)|whichever|of any kind)\b', re.I)


def bare_contract(sent):
    """True when the sentence uses the word contract with no kind before it and no cue that it applies to every kind."""
    if GENERIC_CUE.search(sent):
        return False
    for m in re.finditer(r'\bcontracts?\b', sent, re.I):
        before = re.findall(r"[A-Za-z]+", sent[:m.start()])
        prev = before[-1].lower() if before else ''
        if not re.fullmatch(KINDS, prev) and prev not in ('canonical', 'source-canonical'):
            return True
    return False


def _prose_findings_for(source):
    """Returns a list of (rule, line_text) for RL-111..RL-120 on one markdown source."""
    found = []
    for kind, text in blocks(source):
        if kind == 'heading':
            if text.strip(' *`').lower() in STATE_WORDS:
                found.append(('RL-120', text))
            continue
        if kind == 'cell':
            plain = text.strip()
            if re.fullmatch(r'\*{0,2}[A-Za-z]+\*{0,2}', plain) and plain.strip('*').lower() in STATE_WORDS:
                found.append(('RL-120', text))
            continue
        if kind == 'item' and re.fullmatch(r'\*{0,2}[A-Za-z]+\*{0,2}\.?', text.strip()) and text.strip(' *.').lower() in STATE_WORDS:
            found.append(('RL-120', text))
        raw_prose = strip_inline(text, quotes=False)
        prose = strip_inline(text, quotes=True)
        for sent_raw, sent in zip(sentences(raw_prose), sentences(prose)) if len(sentences(raw_prose)) == len(sentences(prose)) else [(s, s) for s in sentences(prose)]:
            low = sent.lower().strip()
            if any(re.match(o, low) for o in OPENERS):
                found.append(('RL-113', sent))
            n = wordcount(sent_raw)
            limit = 20 if kind == 'step' else 25
            if n > limit:
                found.append(('RL-114', sent_raw))
            elif ';' in sent_raw:
                found.append(('RL-114', sent_raw))
            if CONTRACTION.search(sent) or PRONOUN.search(sent) or PRONOUN_I.search(sent):
                found.append(('RL-116', sent))
            if re.search(r'\b' + FORBIDDEN + r'\b', without_business_terms(sent), re.I):
                found.append(('RL-117', sent))
            if any(re.search(r'\b' + re.escape(w) + r'\b', sent, re.I) for w in NOT_APPROVED):
                found.append(('RL-118', sent))
            if COUNT.search(sent) and not COUNT_OK.search(sent):
                found.append(('RL-119', sent))
            if re.search(r'\bcontract versions?\b', sent, re.I) and not VERSION_CUE.search(sent):
                found.append(('RL-111', sent))
            if bare_contract(sent):
                found.append(('RL-112', sent))
            if PASSIVE.search(sent) and not PASSIVE_OK.search(sent):
                found.append(('RL-115', sent))
    return found


def findings_for(source, path='<input>'):
    """Returns a list of (rule, line_text) for one markdown source (RL-103 and RL-111..RL-120)."""
    found = _prose_findings_for(source)
    hits, _ = rl103_findings_for(source, path)
    for hit in hits:
        found.append(('RL-103', format_rl103_hit(hit)))
    return found


def scan_detailed(files):
    counts = {r: {} for r in RULES}
    rl103_hits, rl103_warnings = {}, {}
    read = 0
    for rel in files:
        try:
            src = (ROOT / rel).read_text(encoding='utf-8', errors='replace')
        except OSError:
            continue
        read += 1
        if in_scope(rel):
            for rule, _ in _prose_findings_for(src):
                counts[rule][rel] = counts[rule].get(rel, 0) + 1
        if in_rl103_scope(rel):
            hits, warnings = rl103_findings_for(src, rel)
            if hits:
                counts['RL-103'][rel] = len(hits)
                rl103_hits[rel] = hits
            if warnings:
                rl103_warnings[rel] = warnings
    return counts, read, rl103_hits, rl103_warnings


def scan(files):
    counts, read, _, _ = scan_detailed(files)
    return counts, read


def load_baseline():
    if not BASELINE.exists():
        return {r: {} for r in RULES}
    return json.loads(BASELINE.read_text())['counts']


def baseline_raises(head, base):
    """Counts in the head baseline that are above (or absent from) the base baseline; a raise is refused.

    A rule key absent from base (first landing of a new rule) is skipped, matching base_baseline() returning None
    when the baseline file itself did not exist yet.
    """
    out = []
    for rule in RULES:
        if rule not in base:
            continue
        h, b = head.get(rule, {}), base.get(rule, {})
        for path, n in sorted(h.items()):
            if n > b.get(path, 0):
                out.append(f'RAISED {rule} {path}: {n} (base {b.get(path, 0)})')
    return out


def base_baseline(ref):
    """The baseline counts at REF, or None when REF holds no baseline file (the gate's first landing)."""
    try:
        raw = subprocess.check_output(['git', 'show', f'{ref}:docs-control/writing-rules-baseline.json'], cwd=ROOT, stderr=subprocess.DEVNULL)
    except subprocess.CalledProcessError:
        return None
    return json.loads(raw)['counts']


def diff(counts, base):
    new, stale = [], []
    for rule in RULES:
        cur, old = counts.get(rule, {}), base.get(rule, {})
        for path in sorted(set(cur) | set(old)):
            a, b = cur.get(path, 0), old.get(path, 0)
            if a > b:
                new.append(f'NEW   {rule} {path}: {a} (baseline {b})')
            elif a < b:
                stale.append(f'STALE {rule} {path}: {a} (baseline {b}); lower it with --write-baseline')
    return new, stale


# ---- probes: each rule has a sample that must be refused and the nearest valid sample that must pass ----
PROBES = {
    'RL-103': ('The operator authored an Action Contract for the tenant.', 'The operator authored an Intervention Contract for the tenant.'),
    'RL-111': ('A contract version declares the grain.', 'A contract declares the grain.'),
    'RL-112': ('The contract declares the grain of its entity.', 'The canonical contract declares the grain of its entity.'),
    'RL-113': ('In order to bind the key, the resolver reads the pin.', 'The resolver reads the pin to bind the key.'),
    'RL-114': ('The resolver reads the pin and the grain and the key and the date and the entity and the schedule and the calendar and the policy and the source.',
               'The resolver reads the pin and the grain.'),
    'RL-115': ('The key is bound to the pin by the resolver in a later step.', 'The resolver binds the key to the pin.'),
    'RL-116': ("You can't read the pin here.", 'The resolver reads the pin here.'),
    'RL-117': ('The resolver runs a pipeline over the rows.', 'The resolver evaluates the rows.'),
    'RL-118': ('The metric is activated for the tenant.', 'The metric is certified for the tenant.'),
    'RL-119': ('The platform holds 47 rules for the resolver.', 'The platform holds 47 rules, read on 2026-12-02 from the rule register.'),
    'RL-120': ('| Available |\n|---|', '| Metric available |\n|---|'),
}


def self_test():
    load_rl103_rules()
    bad = []
    for rule, (refused, valid) in PROBES.items():
        r = [x for x in findings_for(refused) if x[0] == rule]
        v = [x for x in findings_for(valid) if x[0] == rule]
        if not r:
            bad.append(f'{rule}: the refusing probe was not refused: {refused!r}')
        if v:
            bad.append(f'{rule}: the nearest valid probe was refused: {valid!r}')
    ctx_hits, ctx_warns = rl103_findings_for('The metric is activated for the tenant.')
    if ctx_hits or not ctx_warns:
        bad.append('RL-103: context-flagged probe must warn (RL-103-review) and not fail')
    biz_hits, biz_warns = rl103_findings_for('Free cash flow improved across the quarter.')
    if biz_hits or biz_warns:
        bad.append('RL-103: business-term probe ("cash flow") must pass without hits or warnings')
    return bad


def _check_files(paths):
    load_rl103_rules()
    total_hits = 0
    for raw_path in paths:
        p = Path(raw_path)
        src = p.read_text(encoding='utf-8', errors='replace')
        hits, warnings = rl103_findings_for(src, raw_path)
        for hit in hits:
            print(format_rl103_hit(hit))
        for warn in warnings:
            print(format_rl103_warning(warn))
        total_hits += len(hits)
    return 1 if total_hits else 0


def _emit_rl103_warnings(rl103_warnings, show_all):
    total = sum(len(v) for v in rl103_warnings.values())
    if not total:
        return 0
    if show_all or total <= 50:
        for path in sorted(rl103_warnings):
            for warn in rl103_warnings[path]:
                print(format_rl103_warning(warn))
    else:
        print(f'WARNING RL-103-review: {total} context-dependent occurrence(s) across {len(rl103_warnings)} file(s) (pass --warnings to list all)')
    return total


def main(argv):
    try:
        if '--self-test' in argv:
            bad = self_test()
            for b in bad:
                print(b, file=sys.stderr)
            print(f'check_writing_rules self-test: {len(PROBES)} rule probes, {len(bad)} failure(s)')
            return 1 if bad else 0
        if '--against-base' in argv:
            ref = argv[argv.index('--against-base') + 1]
            if not ref:
                print('check_writing_rules: --against-base given an empty ref; nothing was compared', file=sys.stderr)
                return 2
            base = base_baseline(ref)
            if base is None:
                print(f'check_writing_rules: {ref} holds no baseline; the baseline is new, nothing to compare')
                return 0
            raises = baseline_raises(load_baseline(), base)
            for line in raises:
                print(line)
            print(f'check_writing_rules: baseline compared with {ref}; {len(raises)} raised count(s)')
            return 1 if raises else 0
        if '--check' in argv:
            idx = argv.index('--check')
            targets = [a for a in argv[idx + 1:] if not a.startswith('--')]
            if not targets:
                print('check_writing_rules: --check requires at least one file path', file=sys.stderr)
                return 2
            return _check_files(targets)
        load_rl103_rules()
        files = tracked_files()
        counts, read, rl103_hits, rl103_warnings = scan_detailed(files)
        if read < MIN_FILES:
            print(f'check_writing_rules: read {read} file(s), fewer than {MIN_FILES}; a scan of nothing fails (RL-65)', file=sys.stderr)
            return 2
        if '--list' in argv:
            rule = argv[argv.index('--list') + 1]
            table = {p: len(v) for p, v in rl103_warnings.items()} if rule == 'RL-103-review' else counts[rule]
            for path, n in sorted(table.items(), key=lambda x: -x[1])[:40]:
                print(n, path)
            return 0
        if '--write-baseline' in argv:
            old = load_baseline()
            raises = [f'{r} {p}' for r in RULES if r in old for p, n in counts[r].items() if n > old[r].get(p, 0)] if BASELINE.exists() else []
            if raises:
                print('refused: the baseline may only shrink; these counts would rise:\n  ' + '\n  '.join(raises[:20]), file=sys.stderr)
                return 1
            BASELINE.write_text(json.dumps({'_comment': 'Shrink-only baseline of writing-rule findings per rule and file (check_writing_rules.py). Counts may only fall.',
                                            'counts': {r: dict(sorted(counts[r].items())) for r in RULES}}, indent=1) + '\n')
            print('baseline written:', {r: sum(counts[r].values()) for r in RULES})
            return 0
        new, stale = diff(counts, load_baseline())
        for line in new:
            print(line)
            if line.startswith('NEW   RL-103 '):
                path = line[len('NEW   RL-103 '):].split(':', 1)[0]
                for hit in rl103_hits.get(path, []):
                    print('  ' + format_rl103_hit(hit))
        for line in stale:
            print(line)
        warn_total = _emit_rl103_warnings(rl103_warnings, '--warnings' in argv)
        print(f'check_writing_rules: {read} files read; {sum(sum(c.values()) for c in counts.values())} findings; {len(new)} new, {len(stale)} stale; {warn_total} RL-103-review warning(s)')
        return 1 if new or stale else 0
    except ProhibitedExportError as exc:
        print(str(exc), file=sys.stderr)
        return 1


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
