#!/usr/bin/env python3
"""Writing rules RL-103, RL-113, RL-114, RL-116, RL-117 and RL-119 (mechanical parts): a shrink-only gate over reference text.

Each rule below is checked only in the part a machine can judge; the judgement remainder stays a reviewer step beside it.
  RL-103  a prohibited form from the locked Glossary export (docs/governance/glossary/prohibited-forms-export.json) outside
          code, quotations, and exempt business terms; context-dependent forms emit WARNING RL-103-review and never fail
  RL-113  a sentence that starts with a filler opener ("This rule requires that", "It should be noted that", "In order to", ...)
  RL-114  a descriptive sentence over 25 words, a numbered procedure step over 20 words, or a semicolon chain; a table
          cell is read, and a code identifier or a quotation counts as one word. A step is judged whole: a step of several
          sentences over 20 words is tracked under its own key (STEP_KEY)
  RL-116  a contraction, or the words you, we, our, I, outside code and quotations; a curly apostrophe reads as a straight one
  RL-117  a forbidden word (pipeline, ingest, transform, materialize, flow, stage, job, downstream, upstream, refresh,
          recompute, process, with their inflections) outside code and quotations
  RL-119  a number of things with no read date or limit cue in the sentence (heuristic)
RL-111, RL-112, RL-115, RL-118, RL-120 and RL-121 are no longer checked: the owner moved them to the DevHub Guidelines
(RL-121 on 2026-12-10; the other five on 2026-12-23, owner ruling item 18, desk grant 2026-12-23T10-17-13-495Z-33ad329d),
because no machine can refuse their judgement. Their heuristic branches and baseline counts are removed.

Scope: markdown under the section folders listed in SCOPE_DIRS (plus docs/governance/adrs/ for RL-103, RL-116 and RL-117;
their Architecture Decision Record counts are kept apart in the baseline as RL-116/adr and RL-117/adr). Generated
references, the archive, evidence, other governance files, and the vocabulary and glossary pages are out of scope (they quote
the words the rules forbid).
Shrink-only baseline: docs-control/writing-rules-baseline.json holds counts per rule and file, plus RL-103 hit ids
under "rl103_hits" (<form>|<sha1(source-line)[:10]>|<occurrence>, stable across unrelated line shifts).
For RL-103, any live id absent from the baseline is NEW and fails, and any baseline id no longer live is STALE and
fails until lowered with --write-baseline; swapping one hit for another in the same file yields both NEW and STALE.
RL-113 to RL-119 track each finding by identity (rule, file, sha1 of the sentence, occurrence), so a new
breach is refused even when an old one leaves the same file; editing a sentence that holds a baselined finding makes it new.
RL-113 and RL-114 read chapters and Architecture Decision Records.
For RL-116 to RL-119 a count is kept too: above its baseline is NEW and fails; below is STALE and fails until lowered.
--write-baseline refuses any raised count or unbaselined RL-103 hit id (a legacy baseline without "rl103_hits"
migrates only when no live count exceeds the old count). A scan that reads fewer than MIN_FILES files fails (RL-65),
and a missing, unparsable, or empty RL-103 export fails at once.
Pure stdlib.

Usage: check_writing_rules.py [--write-baseline] [--self-test] [--list RULE] [--against-base REF] [--check FILE ...] [--warnings]
--against-base REF compares the committed baseline with the one at REF and fails on any raised or new count, or any
RL-103 hit id absent from REF when REF tracks "rl103_hits", so a hand edit of the JSON cannot raise or swap it.
"""
import hashlib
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
# Generated files inside a section folder: their words are rendered from their sources, like a generated reference (RL-61).
GENERATED_IN_SCOPE_DIRS = ('foundation/foundation-facts.md',)
MIN_FILES = 50
RULES = ['RL-103', 'RL-113', 'RL-114', 'RL-116', 'RL-117', 'RL-119']
RL103_EXTRA_PROBES = 5
# RL-116 and RL-117 also read Architecture Decision Records; those counts have their own baseline keys.
ADR_KEYS = {'RL-116': 'RL-116/adr', 'RL-117': 'RL-117/adr'}
SENTENCE_RULES = ['RL-113', 'RL-114']
COUNT_KEYS = [r for r in RULES if r not in SENTENCE_RULES] + list(ADR_KEYS.values())
# The ids of the counted rules are stored under "finding_ids" by rule uid, never by rule code (RL-127).
UID_KEYS = dict(zip([k for k in COUNT_KEYS if k != RULES[0]],
                    ['RUL-f77784', 'RUL-2060cc', 'RUL-570652', 'RUL-f77784/adr', 'RUL-2060cc/adr']))
# A numbered step of two or more sentences whose words together pass the step limit (RL-114), tracked by the whole step.
STEP_KEY = 'RL-114/step'
UID_KEYS[STEP_KEY] = 'RUL-4f482f/step'
# Rules tracked by finding identity: every rule but RL-103, which has its own ids.
ID_KEYS = SENTENCE_RULES + list(UID_KEYS)
TRAILING_PAREN = re.compile(r'\s*\([^)]*\)\s*$')
_RL103_CACHE = {}


class ProhibitedExportError(RuntimeError):
    """Raised when the RL-103 prohibited-forms export is missing, unparsable, or empty."""


def clear_rl103_cache():
    _RL103_CACHE.clear()

FORBIDDEN = r'(?:pipelines?|ingest(?:s|ed|ing|ions?)?|transform(?:s|ed|ing|ation|ations)?|materializ(?:e|es|ed|ing|ations?)|flows?|stages?|jobs?|downstream|upstream|refresh(?:es|ed|ing)?|recomput(?:e|es|ed|ing|ations?)|process(?:es|ed|ing)?)'
OPENERS = [r'this rule (?:requires|states|says|ensures|specifies) that', r'it should be noted that', r'it is (?:important|worth noting|worth mentioning) (?:to note )?that',
           r'note that', r'please note that', r'in order to', r'it is worth noting that', r'it goes without saying that']
CONTRACTION = re.compile(r"\b(?:can't|cannot've|don't|doesn't|didn't|won't|wouldn't|shouldn't|couldn't|isn't|aren't|wasn't|weren't|hasn't|haven't|hadn't|it's|that's|there's|here's|what's|let's|he's|she's|they're|we're|you're|we've|you've|they've|we'll|you'll|they'll|i'm|i've|i'll|i'd|we'd|you'd|they'd)\b", re.I)
PRONOUN = re.compile(r"\b(?:you|your|yours|we|our|ours)\b", re.I)
# "I" alone is also a roman numeral and a label; only the lowercase-after form "I <verb>" counts.
PRONOUN_I = re.compile(r"(?:(?<=[.!?]\s)|(?<=^))I\s+(?:am|have|will|would|can|should|think|need|want|ruled|decide|approve|do|did|was|read|use|see|agree|propose|recommend|\w+ed)\b|\bI'm\b")
COUNT = re.compile(r'\b(?:[2-9]|[1-9]\d+)\s+(?:[A-Za-z-]+\s+)?(?:rules|repos|repositories|tables|columns|files|metrics|contracts|versions|tenants|chapters|checks|ADRs|decisions|rows|services|routes|endpoints|steps|gaps|tasks|workflows|actors|states|fields)\b')
COUNT_OK = re.compile(r'\b(?:at most|at least|up to|limit|more than|fewer than|no more than|maximum|minimum|per|exactly)\b|\b\d{4}-\d{2}-\d{2}\b|\bread (?:at|on|from)\b|\bfirst \d|\bnext \d', re.I)
WORD = re.compile(r"[A-Za-z0-9][A-Za-z0-9'_./-]*")


def in_scope(path):
    if not path.endswith('.md'):
        return False
    rel = path[len('docs/'):] if path.startswith('docs/') else None
    if rel is None:
        return False
    if rel in ('reference/vocabulary.md',) or rel.startswith('reference/glossary'):
        return False
    if rel in GENERATED_IN_SCOPE_DIRS:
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


def _norm_key(text):
    return ' '.join(str(text).split()).lower()


def _hash_source_line(line_text):
    return hashlib.sha1(_norm_key(line_text).encode('utf-8')).hexdigest()[:10]


def assign_rl103_hit_ids(hits, source):
    """Attach stable hit ids (<form>|<sha1(source-line)[:10]>|<occurrence>) in source order."""
    source_lines = source.split('\n')
    seen = {}
    for hit in hits:
        line_no = hit['line']
        line_text = source_lines[line_no - 1] if 1 <= line_no <= len(source_lines) else ''
        base = f"{_norm_key(hit['phrase'])}|{_hash_source_line(line_text)}"
        occ = seen.get(base, 0)
        seen[base] = occ + 1
        hit['id'] = f'{base}|{occ}'
    return hits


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
                key = _norm_key(m.group(0))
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
                key = _norm_key(m.group(0))
                meta = ctx_meta[key]
                warnings.append({
                    'rule': 'RL-103-review',
                    'file': path,
                    'line': start_line + prose.count('\n', 0, m.start()),
                    'phrase': meta['phrase'],
                    'matched': m.group(0),
                    'replacement': meta['replacement'],
                })
    assign_rl103_hit_ids(hits, source)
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


def _one_word(match):
    """Code and quotations are one word each; a quotation that ends a sentence still ends it."""
    return 'X.' if match.group(0)[-2:-1] in ('.', '!', '?') else 'X'


def sentence_findings_for(source):
    """Returns a list of (rule, sentence) for RL-113 and RL-114 on one markdown source."""
    found = []
    for kind, text in blocks(source):
        if kind == 'heading':
            continue
        prose = re.sub(r'`[^`]*`', 'X', text)
        prose = re.sub(r'"[^"]*"|\u201c[^\u201d]*\u201d', _one_word, prose)
        parts = sentences(strip_inline(prose, quotes=False))
        if kind == 'step' and len(parts) > 1:
            whole = ' '.join(parts)
            if wordcount(whole) > 20:
                found.append((STEP_KEY, whole))
        for sent in parts:
            if any(re.match(o, sent.lower().lstrip('([ ')) for o in OPENERS):
                found.append(('RL-113', sent))
            if wordcount(sent) > (20 if kind == 'step' else 25) or ';' in re.sub(r'&#?\w+;', ' ', sent):
                found.append(('RL-114', sent))
    return found


def sentence_hit_ids(source, rel=None, texts=None):
    """{key: [sha1(sentence)[:10]|occurrence]} for one source, sorted. A `rel` outside the chapters is read as an
    Architecture Decision Record. `texts`, when given, is filled with {(key, rel, id): sentence}."""
    found = list(sentence_findings_for(source))
    for rule, sent in _prose_findings_for(source):
        key = rule if rel is None or in_scope(rel) else ADR_KEYS.get(rule)
        if key:
            found.append((key, sent))
    out, seen = {}, {}
    for key, sent in found:
        base = _hash_source_line(sent)
        seen[(key, base)] = seen.get((key, base), -1) + 1
        hit_id = f'{base}|{seen[(key, base)]}'
        out.setdefault(key, []).append(hit_id)
        if texts is not None:
            texts[(key, rel, hit_id)] = sent
    return {k: sorted(ids) for k, ids in out.items()}


def scan_sentences(files, texts=None):
    """{key: {path: [hit id]}} over every file in the RL-103 scope (chapters and Architecture Decision Records)."""
    hits = {k: {} for k in ID_KEYS}
    for rel in files:
        path = ROOT / rel
        if not in_rl103_scope(rel) or not path.is_file():
            continue
        for key, ids in sentence_hit_ids(path.read_text(encoding='utf-8', errors='replace'), rel, texts).items():
            hits[key][rel] = ids
    return hits


def _unmatched(head, base, keys):
    """(key, path, id) of every hit in head that base does not hold, over the given keys."""
    return [(k, path, hit_id) for k in keys
            for path, ids in sorted(head.get(k, {}).items())
            for hit_id in sorted(set(ids) - set(base.get(k, {}).get(path, [])))]


def sentence_raises(head, base):
    """Hit ids in head that base does not hold. A key absent from base is new to the baseline and is not compared."""
    return [f'RAISED {k} {path}: id {hit_id} not in base'
            for k, path, hit_id in _unmatched(head, base, [k for k in ID_KEYS if k in base])]


def diff_sentences(live, base, texts=None):
    """(new, stale) lines by identity; a new finding is named with its sentence when `texts` holds it."""
    new = []
    for key in _unmatched(live, base, ID_KEYS):
        sent = (texts or {}).get(key)
        new.append(f'NEW   {key[0]} {key[1]}: id {key[2]} not in the baseline' + (f': "{sent[:200]}"' if sent else ''))
    stale = [f'STALE {k} {path}: id {hit_id} gone; lower it with --write-baseline'
             for k, path, hit_id in _unmatched(base, live, ID_KEYS)]
    return new, stale


def _stored_hits(doc):
    """{rule: {path: [hit id]}} of one baseline document, or None when it holds no "sentence_hits"."""
    hits = doc.get('sentence_hits')
    if not isinstance(hits, dict):
        return None
    by_uid = doc.get('finding_ids', {})
    return {**hits, **{k: by_uid[uid] for k, uid in UID_KEYS.items() if uid in by_uid}}


def load_sentence_hits():
    if not BASELINE.exists():
        return {}
    hits = _stored_hits(_read_baseline_doc(BASELINE))
    if hits is None or any(not isinstance(hits.get(k), dict) for k in ID_KEYS):
        raise ProhibitedExportError(f'check_writing_rules: baseline is missing "sentence_hits" or "finding_ids"; run --write-baseline: {BASELINE}')
    return hits


def base_sentence_hits(ref):
    """The "sentence_hits" of the baseline at REF, or None when it holds none (base_baseline has already refused a bad REF)."""
    try:
        raw = subprocess.check_output(['git', 'show', f'{ref}:docs-control/writing-rules-baseline.json'], cwd=ROOT, stderr=subprocess.DEVNULL)
    except subprocess.CalledProcessError:
        return None
    return _stored_hits(json.loads(raw))


def _prose_findings_for(source):
    """Returns a list of (rule, line_text) for RL-116 to RL-119 on one markdown source."""
    found = []
    for kind, text in blocks(source):
        if kind in ('heading', 'cell'):
            continue
        prose = strip_inline(text, quotes=True)
        for sent in sentences(prose):
            straight = sent.replace('\u2019', "'")
            if CONTRACTION.search(straight) or PRONOUN.search(straight) or PRONOUN_I.search(straight):
                found.append(('RL-116', sent))
            if re.search(r'\b' + FORBIDDEN + r'\b', without_business_terms(sent), re.I):
                found.append(('RL-117', sent))
            if COUNT.search(sent) and not COUNT_OK.search(sent):
                found.append(('RL-119', sent))
    return found


def findings_for(source, path='<input>'):
    """Returns a list of (rule, line_text) for one markdown source (RL-103 and RL-113 to RL-119)."""
    found = sentence_findings_for(source) + _prose_findings_for(source)
    hits, _ = rl103_findings_for(source, path)
    for hit in hits:
        found.append(('RL-103', format_rl103_hit(hit)))
    return found


def _count_prose(counts, rel, src):
    """Add the RL-116 to RL-119 findings of one chapter, or the RL-116 and RL-117 findings of one Architecture Decision Record."""
    chapter = in_scope(rel)
    for rule, _ in _prose_findings_for(src):
        key = rule if chapter else ADR_KEYS.get(rule)
        if key:
            counts[key][rel] = counts[key].get(rel, 0) + 1


def scan_detailed(files):
    counts = {r: {} for r in COUNT_KEYS}
    rl103_hits, rl103_warnings = {}, {}
    read = 0
    for rel in files:
        try:
            src = (ROOT / rel).read_text(encoding='utf-8', errors='replace')
        except OSError:
            continue
        read += 1
        if in_rl103_scope(rel):
            _count_prose(counts, rel, src)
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


def _read_baseline_doc(path=None):
    target = Path(path) if path is not None else BASELINE
    try:
        raw = target.read_text(encoding='utf-8')
    except OSError as exc:
        raise ProhibitedExportError(f'check_writing_rules: baseline missing or unreadable: {target} ({exc})') from exc
    try:
        doc = json.loads(raw)
    except json.JSONDecodeError as exc:
        raise ProhibitedExportError(f'check_writing_rules: baseline is unparsable JSON: {target}: {exc}') from exc
    if not isinstance(doc, dict) or not isinstance(doc.get('counts'), dict):
        raise ProhibitedExportError(f'check_writing_rules: baseline must contain a "counts" object: {target}')
    return doc


def _validate_file_hit_ids(path, ids):
    if not isinstance(ids, list):
        raise ProhibitedExportError(f'check_writing_rules: baseline rl103_hits for {path} must be a list of strings')
    seen = set()
    for hit_id in ids:
        if not isinstance(hit_id, str) or not hit_id:
            raise ProhibitedExportError(f'check_writing_rules: baseline rl103_hits for {path} must contain non-empty strings')
        if hit_id in seen:
            raise ProhibitedExportError(f'check_writing_rules: baseline rl103_hits for {path} contains duplicate id: {hit_id}')
        seen.add(hit_id)


def _validate_rl103_hits(doc, source_label):
    if 'rl103_hits' not in doc:
        raise ProhibitedExportError(
            f'check_writing_rules: baseline is missing "rl103_hits" (legacy counts-only format); run --write-baseline to migrate: {source_label}'
        )
    hits = doc['rl103_hits']
    if not isinstance(hits, dict):
        raise ProhibitedExportError(f'check_writing_rules: baseline must contain an "rl103_hits" object: {source_label}')
    for path, ids in hits.items():
        _validate_file_hit_ids(path, ids)
    rl103_counts = doc['counts'].get('RL-103', {})
    if not isinstance(rl103_counts, dict):
        raise ProhibitedExportError(f'check_writing_rules: baseline counts["RL-103"] must be an object: {source_label}')
    for path in sorted(set(rl103_counts) | set(hits)):
        count = rl103_counts.get(path)
        ids = hits.get(path)
        if ids is None or not isinstance(count, int) or isinstance(count, bool) or count != len(ids):
            hit_len = len(ids) if isinstance(ids, list) else 'missing'
            raise ProhibitedExportError(
                f'check_writing_rules: baseline counts["RL-103"] and rl103_hits disagree for {path} (count={count}, hits={hit_len})'
            )
    return hits


def load_baseline():
    if not BASELINE.exists():
        return {r: {} for r in COUNT_KEYS}
    return _read_baseline_doc(BASELINE)['counts']


def load_rl103_hits():
    if not BASELINE.exists():
        return {}
    doc = _read_baseline_doc(BASELINE)
    return _validate_rl103_hits(doc, BASELINE)


def rl103_hit_ids_by_file(rl103_hits):
    """Map each file path with RL-103 hits to its sorted list of hit ids."""
    return {path: sorted(h['id'] for h in hits) for path, hits in sorted(rl103_hits.items()) if hits}


def baseline_raises(head, base):
    """Counts in the head baseline that are above (or absent from) the base baseline; a raise is refused.

    A rule key absent from base (first landing of a new rule) is skipped, matching base_baseline() returning None
    when the baseline file itself did not exist yet.
    """
    out = []
    for rule in COUNT_KEYS:
        if rule not in base:
            continue
        h, b = head.get(rule, {}), base.get(rule, {})
        for path, n in sorted(h.items()):
            if n > b.get(path, 0):
                out.append(f'RAISED {rule} {path}: {n} (base {b.get(path, 0)})')
    return out


def baseline_rl103_id_raises(head_hits, base_hits):
    """RL-103 hit ids in head that are absent from base; returns [] when base is legacy (None)."""
    if base_hits is None:
        return []
    out = []
    for path, ids in sorted(head_hits.items()):
        base_set = set(base_hits.get(path, []))
        for hit_id in sorted(ids):
            if hit_id not in base_set:
                out.append(f'RAISED RL-103 {path}: id {hit_id} not in base')
    return out


def base_baseline(ref):
    """Return (counts, rl103_hits_or_none) at REF, or None when REF holds no baseline file. A REF that cannot be read raises."""
    rel = 'docs-control/writing-rules-baseline.json'
    try:
        listed = subprocess.check_output(['git', 'ls-tree', '--name-only', f'{ref}^{{commit}}', '--', rel], cwd=ROOT, stderr=subprocess.DEVNULL)
        if not listed.strip():
            return None
        raw = subprocess.check_output(['git', 'show', f'{ref}:{rel}'], cwd=ROOT, stderr=subprocess.DEVNULL)
    except subprocess.CalledProcessError as exc:
        raise ProhibitedExportError(f'check_writing_rules: the base ref {ref} cannot be read; nothing was compared') from exc
    doc = json.loads(raw)
    rl103_hits = _validate_rl103_hits(doc, f'{ref}:docs-control/writing-rules-baseline.json') if 'rl103_hits' in doc else None
    return doc['counts'], rl103_hits


def diff(counts, base, rules=None):
    new, stale = [], []
    for rule in (COUNT_KEYS if rules is None else rules):
        cur, old = counts.get(rule, {}), base.get(rule, {})
        for path in sorted(set(cur) | set(old)):
            a, b = cur.get(path, 0), old.get(path, 0)
            if a > b:
                new.append(f'NEW   {rule} {path}: {a} (baseline {b})')
            elif a < b:
                stale.append(f'STALE {rule} {path}: {a} (baseline {b}); lower it with --write-baseline')
    return new, stale


def diff_rl103_hits(live_ids, base_ids):
    """Compare live and baseline RL-103 hit id lists per file, returning (new_items, stale_items)."""
    new_items, stale_items = [], []
    for path in sorted(set(live_ids) | set(base_ids)):
        cur = live_ids.get(path, [])
        old = base_ids.get(path, [])
        cur_set, old_set = set(cur), set(old)
        new_ids = sorted(i for i in cur if i not in old_set)
        stale_ids = sorted(i for i in old if i not in cur_set)
        if new_ids:
            new_items.append({
                'path': path,
                'live': len(cur),
                'base': len(old),
                'ids': new_ids,
                'line': f'NEW   RL-103 {path}: {len(cur)} (baseline {len(old)})',
            })
        if stale_ids:
            stale_items.append({
                'path': path,
                'live': len(cur),
                'base': len(old),
                'ids': stale_ids,
                'line': f'STALE RL-103 {path}: {len(cur)} (baseline {len(old)}); lower it with --write-baseline',
            })
    return new_items, stale_items


# ---- probes: each rule has a sample that must be refused and the nearest valid sample that must pass ----
PROBES = {
    'RL-103': ('The operator authored an Action Contract for the tenant.', 'The operator authored an Intervention Contract for the tenant.'),
    'RL-113': ('In order to bind the key, the resolver reads the pin.', 'The resolver reads the pin to bind the key.'),
    'RL-114': ('The resolver reads the pin and the grain and the key and the date and the entity and the schedule and the calendar and the policy and the source.',
               'The resolver reads the pin and the grain.'),
    'RL-116': ("You can't read the pin here.", 'The resolver reads the pin here.'),
    'RL-117': ('The resolver runs a pipeline over the rows.', 'The resolver evaluates the rows.'),
    'RL-119': ('The platform holds 47 rules for the resolver.', 'The platform holds 47 rules, read on 2026-12-02 from the rule register.'),
}


def _rl103_identity_probes():
    bad = []
    swap_a, _ = rl103_findings_for('The operator authored an Action Contract.', 'docs/probe.md')
    swap_b, _ = rl103_findings_for('The operator authored a business object.', 'docs/probe.md')
    if len(swap_a) != 1 or len(swap_b) != 1 or swap_a[0]['id'] == swap_b[0]['id']:
        bad.append('RL-103: swap probe must yield distinct hit ids for different prohibited forms')
    else:
        swap_new, swap_stale = diff_rl103_hits({'docs/probe.md': [swap_b[0]['id']]}, {'docs/probe.md': [swap_a[0]['id']]})
        if len(swap_new) != 1 or len(swap_stale) != 1:
            bad.append('RL-103: swap probe must yield both NEW and STALE')
    unshifted, _ = rl103_findings_for('The operator authored an Action Contract.', '<probe>')
    shifted, _ = rl103_findings_for('\n\nThe operator authored an Action Contract.', '<probe>')
    if len(unshifted) != 1 or len(shifted) != 1 or unshifted[0]['id'] != shifted[0]['id']:
        bad.append('RL-103: hit id must stay stable when blank lines are prepended')
    dup, _ = rl103_findings_for('The operator authored an Action Contract.\nThe operator authored an Action Contract.', '<probe>')
    dup_ok = (
        len(dup) == 2
        and dup[0]['id'].endswith('|0')
        and dup[1]['id'].endswith('|1')
        and dup[0]['id'][:-1] == dup[1]['id'][:-1]
    )
    if not dup_ok:
        bad.append('RL-103: two identical lines must receive occurrence indexes 0 and 1')
    return bad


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
    bad.extend(_rl103_identity_probes())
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


def _write_raises(counts, live_rl103_ids):
    if not BASELINE.exists():
        return []
    doc = _read_baseline_doc(BASELINE)
    old_counts = doc['counts']
    raises = []
    if 'rl103_hits' in doc:
        old_hits = _validate_rl103_hits(doc, BASELINE)
        for path, ids in sorted(live_rl103_ids.items()):
            old_set = set(old_hits.get(path, []))
            for hit_id in ids:
                if hit_id not in old_set:
                    raises.append(f'RL-103 {path}: {hit_id}')
        count_rules = [r for r in COUNT_KEYS if r != 'RL-103']
    else:
        count_rules = COUNT_KEYS
    for rule in count_rules:
        if rule not in old_counts:
            continue
        for path, n in sorted(counts[rule].items()):
            old_n = old_counts[rule].get(path, 0)
            if n > old_n:
                raises.append(f'{rule} {path}: {n} (baseline {old_n})')
    return raises


def _write_baseline(counts, rl103_hits, sentence_hits):
    live_rl103_ids = rl103_hit_ids_by_file(rl103_hits)
    raises = _write_raises(counts, live_rl103_ids)
    old = _stored_hits(_read_baseline_doc(BASELINE)) if BASELINE.exists() else None
    if old is not None:
        raises.extend(sentence_raises(sentence_hits, old))
    if raises:
        print('refused: the baseline may only shrink; these items would raise it:\n  ' + '\n  '.join(raises[:20]), file=sys.stderr)
        return 1
    payload = {
        '_comment': 'Shrink-only baseline of writing-rule findings per rule and file (check_writing_rules.py). Every finding is tracked by identity; RL-103 and RL-116 to RL-119 also keep counts. Findings may only shrink.',
        'counts': {r: dict(sorted(counts[r].items())) for r in COUNT_KEYS},
        'rl103_hits': {path: list(ids) for path, ids in sorted(live_rl103_ids.items())},
        'sentence_hits': {r: dict(sorted(sentence_hits[r].items())) for r in SENTENCE_RULES},
        'finding_ids': {uid: dict(sorted(sentence_hits[k].items())) for k, uid in UID_KEYS.items()},
    }
    BASELINE.parent.mkdir(parents=True, exist_ok=True)
    BASELINE.write_text(json.dumps(payload, indent=1) + '\n', encoding='utf-8')
    totals = {r: sum(counts[r].values()) for r in COUNT_KEYS}
    totals.update({r: sum(len(v) for v in sentence_hits[r].values()) for r in SENTENCE_RULES})
    print('baseline written:', totals)
    return 0


def _run_against_base(ref):
    if not ref:
        print('check_writing_rules: --against-base given an empty ref; nothing was compared', file=sys.stderr)
        return 2
    base = base_baseline(ref)
    if base is None:
        print(f'check_writing_rules: {ref} holds no baseline; the baseline is new, nothing to compare')
        return 0
    base_counts, base_rl103_hits = base
    raises = baseline_raises(load_baseline(), base_counts)
    if base_rl103_hits is not None:
        raises.extend(baseline_rl103_id_raises(load_rl103_hits(), base_rl103_hits))
    elif BASELINE.exists() and 'rl103_hits' in _read_baseline_doc(BASELINE):
        load_rl103_hits()
    base_sentences = base_sentence_hits(ref)
    if base_sentences is not None:
        raises.extend(sentence_raises(load_sentence_hits(), base_sentences))
    for line in raises:
        print(line)
    print(f'check_writing_rules: baseline compared with {ref}; {len(raises)} raised item(s)')
    return 1 if raises else 0


def _run_check_diff(counts, read, rl103_hits, rl103_warnings, show_warnings, sentence_hits, texts):
    base_counts = load_baseline()
    base_rl103_ids = load_rl103_hits()
    sentence_new, sentence_stale = diff_sentences(sentence_hits, load_sentence_hits(), texts)
    for line in sentence_new + sentence_stale:
        print(line)
    live_rl103_ids = rl103_hit_ids_by_file(rl103_hits)
    rl103_new, rl103_stale = diff_rl103_hits(live_rl103_ids, base_rl103_ids)
    other_new, other_stale = diff(counts, base_counts, rules=[r for r in COUNT_KEYS if r != 'RL-103'])
    for item in rl103_new:
        print(item['line'])
        new_set = set(item['ids'])
        for hit in rl103_hits.get(item['path'], []):
            if hit['id'] in new_set:
                print(f"  new id: {hit['id']}  {format_rl103_hit(hit)}")
    for line in other_new:
        print(line)
    for item in rl103_stale:
        print(item['line'])
        for hit_id in item['ids']:
            print(f'  gone id: {hit_id}')
    for line in other_stale:
        print(line)
    total_new = len(rl103_new) + len(other_new) + len(sentence_new)
    total_stale = len(rl103_stale) + len(other_stale) + len(sentence_stale)
    warn_total = _emit_rl103_warnings(rl103_warnings, show_warnings)
    print(f'check_writing_rules: {read} files read; {sum(sum(c.values()) for c in counts.values()) + sum(len(v) for r in SENTENCE_RULES for v in sentence_hits[r].values())} findings; {total_new} new, {total_stale} stale; {warn_total} RL-103-review warning(s)')
    return 1 if total_new or total_stale else 0


def main(argv):
    try:
        if '--self-test' in argv:
            bad = self_test()
            for b in bad:
                print(b, file=sys.stderr)
            print(f'check_writing_rules self-test: {len(PROBES)} rule probes + {RL103_EXTRA_PROBES} RL-103 probes, {len(bad)} failure(s)')
            return 1 if bad else 0
        if '--against-base' in argv:
            return _run_against_base(argv[argv.index('--against-base') + 1])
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
            if rule in SENTENCE_RULES:
                table = {p: len(v) for p, v in scan_sentences(files)[rule].items()}
            else:
                table = {p: len(v) for p, v in rl103_warnings.items()} if rule == 'RL-103-review' else counts[rule]
            for path, n in sorted(table.items(), key=lambda x: -x[1])[:40]:
                print(n, path)
            return 0
        if '--write-baseline' in argv:
            return _write_baseline(counts, rl103_hits, scan_sentences(files))
        texts = {}
        hits = scan_sentences(files, texts)
        return _run_check_diff(counts, read, rl103_hits, rl103_warnings, '--warnings' in argv, hits, texts)
    except ProhibitedExportError as exc:
        print(str(exc), file=sys.stderr)
        return 1


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
