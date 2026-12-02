#!/usr/bin/env python3
"""RL-74: refuse a pull request in which two errata files carry one id, or in which an added id already exists on main.

Id = the `id:` frontmatter value of each docs/governance/errata/*.md (README.md excluded).
Check 1 (always): no two errata files carry one id.
Check 2 (when BASE_REF is set, e.g. origin/main): an errata file added relative to BASE_REF must not carry an id
that BASE_REF already holds in a different file. An unreadable BASE_REF is a failure, never a skip.
Pure stdlib.
"""
import os
import re
import subprocess
import sys

ERRATA_DIR = 'docs/governance/errata'
ID_RE = re.compile(r'^id:\s*(\S+)\s*$', re.M)


def frontmatter_id(text):
    if not text.startswith('---'):
        return None
    end = text.find('\n---', 3)
    m = ID_RE.search(text[3:end] if end > 0 else text)
    return m.group(1).strip('"\'') if m else None


def head_ids():
    ids = {}
    for name in sorted(os.listdir(ERRATA_DIR)):
        if not name.endswith('.md') or name == 'README.md':
            continue
        ids.setdefault(frontmatter_id(open(os.path.join(ERRATA_DIR, name), encoding='utf-8').read()), []).append(name)
    return ids


def git(*args):
    return subprocess.check_output(['git', *args]).decode('utf-8')


def base_ids(base):
    ids = {}
    for path in git('ls-tree', '-r', '--name-only', base, '--', ERRATA_DIR).split('\n'):
        if path.endswith('.md') and not path.endswith('README.md'):
            ids.setdefault(frontmatter_id(git('show', f'{base}:{path}')), []).append(os.path.basename(path))
    return ids


def main():
    problems = []
    ids = head_ids()
    if not ids:
        print(f'check_errata_ids: no errata file under {ERRATA_DIR}; a check that scans nothing fails (RL-65)', file=sys.stderr)
        return 2
    for key, names in ids.items():
        if key is None:
            problems.append(f'errata without an id in frontmatter: {names}')
        elif len(names) > 1:
            problems.append(f'id {key} carried by {len(names)} errata files: {names}')
    base = os.environ.get('BASE_REF', '')
    if base:
        old = base_ids(base)
        if not old:
            problems.append(f'BASE_REF {base} holds no errata: refusing to skip the added-id check')
        for key, names in ids.items():
            for name in names:
                if key in old and name not in old[key]:
                    problems.append(f'added errata {name} reuses id {key} that {base} holds in {old[key]}')
    for p in problems:
        print(p)
    print(f'check_errata_ids: {len(ids)} id(s), {len(problems)} problem(s)')
    return 1 if problems else 0


if __name__ == '__main__':
    sys.exit(main())
