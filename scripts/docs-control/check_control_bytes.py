#!/usr/bin/env python3
"""RL-80: a tracked text file holds no C0 control byte other than tab, newline or carriage return.

Strict: no baseline. Binary files (by extension) are skipped; every other tracked file is read as bytes.
Exit 1 with the file, offset and byte for each offender. Pure stdlib.
"""
import re
import subprocess
import sys

BINARY_EXT = {'png', 'jpg', 'jpeg', 'gif', 'ico', 'pdf', 'pptx', 'docx', 'xlsx', 'zip', 'gz', 'woff', 'woff2', 'db', 'sqlite'}
C0 = re.compile(rb'[\x00-\x08\x0b\x0c\x0e-\x1f]')


def tracked_files():
    out = subprocess.check_output(['git', 'ls-files', '-z'])
    return [p for p in out.decode('utf-8', 'surrogateescape').split('\0') if p]


def scan_counted(paths):
    """Returns (offenders, eligible): eligible counts the non-binary files that were actually read."""
    offenders = []
    eligible = 0
    for path in paths:
        if path.rsplit('.', 1)[-1].lower() in BINARY_EXT:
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
    for path, off, byte, n in offenders:
        print(f'C0 control byte 0x{byte:02x} at offset {off} ({n} in file): {path}')
    print(f'check_control_bytes: {len(offenders)} offending file(s)')
    return 1 if offenders else 0


if __name__ == '__main__':
    sys.exit(main())
