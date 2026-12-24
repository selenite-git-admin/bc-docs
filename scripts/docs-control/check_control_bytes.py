#!/usr/bin/env python3
"""RL-80: a tracked text file holds no C0 control byte other than tab, newline or carriage return.

Strict: no baseline. Binary files (by extension) are skipped; every other tracked file is read as bytes.
A .gitattributes line that says `binary`, `-text` or `-diff` is refused unless its pattern names a binary format.
Exit 1 with the file, offset and byte for each offender, and the file and line for each refused marking. Pure stdlib.
"""
import re
import subprocess
import sys

BINARY_EXT = {'png', 'jpg', 'jpeg', 'gif', 'ico', 'pdf', 'pptx', 'docx', 'xlsx', 'zip', 'gz', 'woff', 'woff2', 'db', 'sqlite'}
C0 = re.compile(rb'[\x00-\x08\x0b\x0c\x0e-\x1f]')
MARKINGS = {'binary', '-text', '-diff'}
QUOTED = re.compile(r'"(?:\\.|[^"\\])*"')


def tracked_files():
    out = subprocess.check_output(['git', 'ls-files', '-z'])
    return [p for p in out.decode('utf-8', 'surrogateescape').split('\0') if p]


def is_text(path):
    return path.rsplit('.', 1)[-1].lower() not in BINARY_EXT


def refused_line(line):
    """Why one .gitattributes line is refused, or None."""
    text = ' '.join(line.split())
    if not text or text.startswith('#'):
        return None
    if text.startswith('[attr]'):
        return 'defines an attribute macro'
    quoted = QUOTED.match(text)
    pattern = quoted.group(0) if quoted else text.split(' ')[0]
    marking = next((a for a in text[len(pattern):].split() if a in MARKINGS), None)
    if marking is None or not is_text(pattern.strip('"')):
        return None
    return f'marks a text file type `{marking}`'


def attribute_problems(paths):
    problems = []
    for path in paths:
        if path.rsplit('/', 1)[-1] != '.gitattributes':
            continue
        with open(path, encoding='utf-8', errors='surrogateescape') as handle:
            for number, line in enumerate(handle.read().split('\n'), 1):
                why = refused_line(line)
                if why:
                    problems.append(f'{path}:{number} {why}: {line.strip()}')
    return problems


def scan_counted(paths):
    """Returns (offenders, eligible): eligible counts the non-binary files that were actually read."""
    offenders = []
    eligible = 0
    for path in paths:
        if not is_text(path):
            continue
        try:
            data = open(path, 'rb').read()
        except OSError:
            continue
        eligible += 1
        m = C0.search(data)
        if m:
            offenders.append((path, m.start(), data[m.start()], len(C0.findall(data))))
    return offenders, eligible


def scan(paths):
    return scan_counted(paths)[0]


def main():
    files = tracked_files()
    if not files:
        print('check_control_bytes: scanned zero tracked files; a scan of nothing fails (RL-65)', file=sys.stderr)
        return 2
    offenders, eligible = scan_counted(files)
    if eligible == 0:
        print(f'check_control_bytes: {len(files)} tracked path(s) but none is an eligible readable text file; a scan that inspects no bytes fails (RL-65)', file=sys.stderr)
        return 2
    markings = attribute_problems(files)
    for problem in markings:
        print(problem)
    for path, off, byte, n in offenders:
        print(f'C0 control byte 0x{byte:02x} at offset {off} ({n} in file): {path}')
    print(f'check_control_bytes: {len(offenders)} offending file(s), {len(markings)} refused marking(s)')
    return 1 if offenders or markings else 0


if __name__ == '__main__':
    sys.exit(main())
