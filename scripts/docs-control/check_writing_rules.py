#!/usr/bin/env python3
"""Writing rules RL-111 to RL-121 (mechanical parts): a shrink-only gate over reference text.

Each rule below is checked only in the part a machine can judge; the judgement remainder stays a reviewer step beside it.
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

Scope: markdown under the section folders listed in SCOPE_DIRS. Generated references, the archive, evidence, governance and
the vocabulary and glossary pages are out of scope (they quote the words the rules forbid).
Shrink-only baseline: docs-control/writing-rules-baseline.json holds the count per rule and file. A count above its baseline
is NEW and fails; a count below is STALE and fails until the baseline is lowered with --write-baseline (which refuses a raise).
A scan that reads fewer than MIN_FILES files fails (RL-65). Pure stdlib.

Usage: check_writing_rules.py [--write-baseline] [--self-test] [--list RULE] [--against-base REF]
--against-base REF compares the committed baseline with the one at REF and fails on any raised or new count, so a hand edit of the JSON cannot raise it.
"""
import json
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
BASELINE = ROOT / 'docs-control' / 'writing-rules-baseline.json'
SCOPE_DIRS = ['overview', 'foundation', 'operating-model', 'implementation', 'ai', 'development', 'onboarding',
              'operations', 'compliance', 'onboarding']
EXTRA_SCOPE = ['reference/runbooks']
MIN_FILES = 50
RULES = ['RL-111', 'RL-112', 'RL-113', 'RL-114', 'RL-115', 'RL-116', 'RL-117', 'RL-118', 'RL-119', 'RL-120']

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


def tracked_files():
    out = subprocess.check_output(['git', 'ls-files', '-z', 'docs'], cwd=ROOT)
    return [p for p in out.decode('utf-8', 'surrogateescape').split('\0') if p and in_scope(p)]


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


def findings_for(source):
    """Returns a list of (rule, line_text) for one markdown source."""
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
            if re.search(r'\b' + FORBIDDEN + r'\b', sent, re.I):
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


def scan(files):
    counts = {r: {} for r in RULES}
    read = 0
    for rel in files:
        try:
            src = (ROOT / rel).read_text(encoding='utf-8', errors='replace')
        except OSError:
            continue
        read += 1
        for rule, _ in findings_for(src):
            counts[rule][rel] = counts[rule].get(rel, 0) + 1
    return counts, read


def load_baseline():
    if not BASELINE.exists():
        return {r: {} for r in RULES}
    return json.loads(BASELINE.read_text())['counts']


def baseline_raises(head, base):
    """Counts in the head baseline that are above (or absent from) the base baseline; a raise is refused."""
    out = []
    for rule in RULES:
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
    bad = []
    for rule, (refused, valid) in PROBES.items():
        r = [x for x in findings_for(refused) if x[0] == rule]
        v = [x for x in findings_for(valid) if x[0] == rule]
        if not r:
            bad.append(f'{rule}: the refusing probe was not refused: {refused!r}')
        if v:
            bad.append(f'{rule}: the nearest valid probe was refused: {valid!r}')
    return bad


def main(argv):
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
    files = tracked_files()
    counts, read = scan(files)
    if read < MIN_FILES:
        print(f'check_writing_rules: read {read} file(s), fewer than {MIN_FILES}; a scan of nothing fails (RL-65)', file=sys.stderr)
        return 2
    if '--list' in argv:
        rule = argv[argv.index('--list') + 1]
        for path, n in sorted(counts[rule].items(), key=lambda x: -x[1])[:40]:
            print(n, path)
        return 0
    if '--write-baseline' in argv:
        old = load_baseline()
        raises = [f'{r} {p}' for r in RULES for p, n in counts[r].items() if n > old.get(r, {}).get(p, 0)] if BASELINE.exists() else []
        if raises:
            print('refused: the baseline may only shrink; these counts would rise:\n  ' + '\n  '.join(raises[:20]), file=sys.stderr)
            return 1
        BASELINE.write_text(json.dumps({'_comment': 'Shrink-only baseline of writing-rule findings per rule and file (check_writing_rules.py). Counts may only fall.',
                                        'counts': {r: dict(sorted(counts[r].items())) for r in RULES}}, indent=1) + '\n')
        print('baseline written:', {r: sum(counts[r].values()) for r in RULES})
        return 0
    new, stale = diff(counts, load_baseline())
    for line in new + stale:
        print(line)
    print(f'check_writing_rules: {read} files read; {sum(sum(c.values()) for c in counts.values())} findings; {len(new)} new, {len(stale)} stale')
    return 1 if new or stale else 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
