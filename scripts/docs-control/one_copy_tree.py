#!/usr/bin/env python3
"""One copy (RL-128) over every tracked text file of a repository.

The bc-docs ADR audit scans the tracked markdown of bc-docs. This check scans
every tracked text file of the repository given by --root, code and data files
included, and is run by the CI of each platform repository.

The rule text source is the same: the fingerprints published beside the rulebook
export, which hold hashes and never the text. The normalisation is the same
(fingerprint_copy_issues). Each file is also matched with its line comment
markers removed and with its string escapes opened, so that a copy wrapped over
comment lines, held in a JSON or source string or set in markup tags is found.

The one file excepted is the rulebook export named by --rulebook-export, when it
lies in the scanned repository. With --repo, the dated record paths that
one-copy-record-paths.json names for that repository are left out too: a record
of a past act quotes a rule and is not a copy of it. Each pattern is printed. A file holding a NUL byte is not a text file.

Not found: a reworded or partial copy, a copy joined from several string
literals, a copy inside a binary file.

Exit 0 no copy; 1 a copy; 2 the check could not run or had nothing to scan.
"""
from __future__ import annotations

import argparse
import json
import re
import subprocess
import sys
from fnmatch import fnmatchcase
from pathlib import Path

from rulebook_export import ExportError, fingerprint_copy_issues, load_export, load_fingerprints

RULES_DIR = Path(__file__).resolve().parents[2] / "docs" / "governance" / "rules"
COMMENT_LEADER_RE = re.compile(r"^[ \t]*(?:(?://+|#+|/?\*+/?|--|;|>)[ \t]*)+", re.MULTILINE)
STRING_BREAK_RE = re.compile(r"\\[nrt]")
STRING_QUOTE_RE = re.compile(r"\\([\"'`])")
# A string's delimiters and a markup tag, which otherwise stay joined to the first or last word.
STRING_EDGE_RE = re.compile(r"(?<=[:\[{(=,])[\"'`]|[\"'`](?=[,:}\]);+])|</?[A-Za-z][^<>\n]*>")


class ScanError(ValueError):
    """The tracked text files could not be listed or read."""


def tracked_text_files(root: Path, excepted: Path) -> dict[str, str]:
    """Read every tracked text file under root, keyed by repository-relative path."""
    try:
        listed = subprocess.run(
            ["git", "-C", str(root), "ls-files", "-z"], capture_output=True, check=True,
        ).stdout.decode("utf-8")
        documents = {}
        for name in filter(None, listed.split("\0")):
            path = root / name
            # A submodule or a tracked link is not a file of this repository's text.
            if path.is_symlink() or path.is_dir() or path.resolve() == excepted.resolve():
                continue
            body = path.read_bytes()
            if b"\0" not in body:
                documents[name] = body.decode("utf-8", "replace")
    except (OSError, UnicodeError, subprocess.CalledProcessError) as exc:
        raise ScanError(f"cannot read the tracked files of {root}: {exc}") from exc
    return documents


def record_patterns(config: Path, repo: str) -> list[str]:
    """The dated record paths of one repository; an unnamed repository is refused, so a misspelt name excepts nothing silently."""
    try:
        patterns = json.loads(config.read_text(encoding="utf-8"))["repositories"][repo]
    except (OSError, ValueError, KeyError, TypeError) as exc:
        raise ScanError(f"no record paths for repository '{repo}' in {config}: {exc!r}") from exc
    if not patterns or not all(isinstance(p, str) and p for p in patterns):
        raise ScanError(f"the record paths of '{repo}' in {config} are not a list of patterns")
    return patterns


def is_record(name: str, patterns: list[str]) -> bool:
    """A record pattern matches inside one folder: '*' does not cross a '/'."""
    parts = name.split("/")
    return any(
        len(pattern.split("/")) == len(parts) and all(map(fnmatchcase, parts, pattern.split("/")))
        for pattern in patterns
    )


def _variants(text: str) -> list[str]:
    uncommented = COMMENT_LEADER_RE.sub("", text)
    undelimited = STRING_EDGE_RE.sub(" ", STRING_BREAK_RE.sub(" ", text))
    unescaped = STRING_QUOTE_RE.sub(r"\1", undelimited)
    return [variant for variant in dict.fromkeys((uncommented, unescaped)) if variant != text]


def tree_copy_issues(documents: dict[str, str], fingerprints: dict) -> list[str]:
    """Run the one-copy matcher over each file as written and as its variants."""
    issues = fingerprint_copy_issues(documents, fingerprints)
    for index in (0, 1):
        batch = {}
        for name, text in documents.items():
            variants = _variants(text)
            if index < len(variants):
                batch[name] = variants[index]
        issues += fingerprint_copy_issues(batch, fingerprints)
    return sorted(set(issues))


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="One copy (RL-128) over every tracked text file.")
    ap.add_argument("--root", type=Path, required=True, help="the repository to scan")
    ap.add_argument("--rulebook-export", type=Path, default=RULES_DIR / "rulebook-export.json")
    ap.add_argument("--rule-fingerprints", type=Path,
                    default=RULES_DIR / "rulebook-copy-fingerprints.json")
    ap.add_argument("--repo", help="name of the scanned repository, to leave out its dated records")
    ap.add_argument("--record-paths", type=Path,
                    default=Path(__file__).resolve().parent / "one-copy-record-paths.json")
    args = ap.parse_args(argv)
    try:
        patterns = record_patterns(args.record_paths, args.repo) if args.repo else []
        fingerprints = load_fingerprints(args.rule_fingerprints, load_export(args.rulebook_export))
        documents = tracked_text_files(args.root, args.rulebook_export)
        records = [name for name in documents if is_record(name, patterns)]
        for name in records:
            del documents[name]
    except (ExportError, ScanError) as exc:
        print(exc, file=sys.stderr)
        return 2
    if not documents:
        print(f"no tracked text file under {args.root}; a check that scans nothing fails (RL-65)",
              file=sys.stderr)
        return 2
    issues = tree_copy_issues(documents, fingerprints)
    for pattern in patterns:
        print(f"  left out as dated records: {pattern}")
    if patterns:
        print(f"  {len(records)} record files left out")
    print(f"one-copy scan (RL-128) - {len(documents)} tracked text files scanned, "
          f"{len(fingerprints['rules'])} rule fingerprints, {len(issues)} copies")
    for issue in issues:
        print(f"  x {issue}")
    return 1 if issues else 0


if __name__ == "__main__":
    sys.exit(main())
