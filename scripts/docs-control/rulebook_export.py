#!/usr/bin/env python3
"""Validate rulebook exports and check ADR citations under DEC-24e06e.

Citation checks cover UID membership and withdrawal status. Title comparison
is omitted because matching ADR prose to an exported title would be fuzzy.
"""
from __future__ import annotations

import argparse
import json
import re
from pathlib import Path

UID_RE = re.compile(r"RUL-[0-9a-fA-F]{6}")
RULE_CITATION_RE = re.compile(r"(?<![0-9A-Za-z])RUL-[0-9a-fA-F]{6}(?![0-9A-Za-z])")
WITHDRAWAL_RE = re.compile(r"\b(?:withdrawn|superseded|retired|removed)\b", re.IGNORECASE)
REQUIRED_FIELDS = ("uid", "code", "status", "title", "content_sha256")
MARKUP = str.maketrans("", "", "*_`'\"‘’“”")


class ExportError(ValueError):
    """The rulebook export could not be loaded or validated."""


def reject_json_constant(value: str) -> None:
    raise ValueError(f"{value} is not a JSON value")


def load_export(path: str | Path) -> dict:
    """Load a nonempty export, rejecting malformed or ambiguous records."""
    try:
        raw = Path(path).read_text(encoding="utf-8")
    except FileNotFoundError as exc:
        raise ExportError(f"rulebook export missing: {path}") from exc
    except (OSError, UnicodeError) as exc:
        raise ExportError(f"rulebook export unreadable: {path}: {exc}") from exc
    if not raw.strip():
        raise ExportError(f"rulebook export empty: {path}")
    try:
        export = json.loads(raw, parse_constant=reject_json_constant)
    except (ValueError, RecursionError) as exc:
        raise ExportError(f"rulebook export unparsable: {path}: {exc}") from exc

    def invalid(reason: str) -> ExportError:
        return ExportError(f"rulebook export invalid: {path}: {reason}")

    if not isinstance(export, dict):
        raise invalid("expected a JSON object")
    rules = export.get("rules")
    if not isinstance(rules, list) or not rules:
        raise invalid("expected a nonempty rules list")
    manifest = export.get("manifest", {})
    if not isinstance(manifest, dict):
        raise invalid("expected a manifest object")
    if "count" in manifest and (
        type(manifest["count"]) is not int or manifest["count"] != len(rules)
    ):
        raise invalid("manifest.count does not match the number of rules")

    uids: set[str] = set()
    codes: set[str] = set()
    for index, rule in enumerate(rules, start=1):
        if not isinstance(rule, dict) or any(
            not isinstance(rule.get(field), str) or not rule[field].strip()
            for field in REQUIRED_FIELDS
        ):
            raise invalid(f"rule {index} needs nonempty string fields {', '.join(REQUIRED_FIELDS)}")
        uid = rule["uid"]
        code = rule["code"]
        if not UID_RE.fullmatch(uid):
            raise invalid(f"bad rule uid {uid!r}")
        if uid.lower() in uids:
            raise invalid(f"duplicate rule uid {uid}")
        if code in codes:
            raise invalid(f"duplicate rule code {code}")
        if rule["status"] not in ("in_force", "withdrawn"):
            raise invalid(f"bad status for {uid}: {rule['status']!r}")
        uids.add(uid.lower())
        codes.add(code)

    return export


def rule_citation_issues(adr_files: dict[str, str], export: dict) -> list[str]:
    statuses = {rule["uid"].lower(): rule["status"] for rule in export["rules"]}
    issues = []
    for filename, text in adr_files.items():
        adr = Path(filename).stem
        for line in text.splitlines():
            for match in RULE_CITATION_RE.finditer(line):
                uid = match.group()
                status = statuses.get(uid.lower())
                if status is None:
                    issues.append(f"{adr} cites {uid} : not in the rulebook export")
                elif status == "withdrawn" and not WITHDRAWAL_RE.search(line):
                    issues.append(f"{adr} cites {uid} : cites a withdrawn rule as in force")
    return issues


def normalize(text: str) -> str:
    return " ".join(text.translate(MARKUP).lower().split())


def one_copy_issues(adr_files: dict[str, str], rule_texts: dict[str, str]) -> list[str]:
    """Find full rule text copied into ADRs using caller-supplied text."""
    normalized_rules = {uid: normalize(text) for uid, text in rule_texts.items()}
    issues = []
    for filename, text in adr_files.items():
        normalized_adr = normalize(text)
        for uid, rule in normalized_rules.items():
            if len(rule) >= 60 and rule in normalized_adr:
                issues.append(f"{filename} repeats full text of {uid}")
    return issues


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("export", type=Path)
    parser.add_argument("adrs", nargs="*", type=Path)
    args = parser.parse_args()
    try:
        export = load_export(args.export)
        adr_files = {path.name: path.read_text(encoding="utf-8") for path in args.adrs}
    except (ExportError, OSError, UnicodeError) as exc:
        parser.exit(1, f"{exc}\n")
    issues = rule_citation_issues(adr_files, export)
    for issue in issues:
        print(issue)
    return int(bool(issues))


if __name__ == "__main__":
    raise SystemExit(main())
