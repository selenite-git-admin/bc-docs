#!/usr/bin/env python3
"""Validate rulebook exports and check ADR citations under DEC-24e06e.

Citation checks cover UID membership and withdrawal status. Title comparison
is omitted because matching ADR prose to an exported title would be fuzzy.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import re
from pathlib import Path

from rulebook_rows import RowsError, head_issues, validate_rows

UID_RE = re.compile(r"RUL-[0-9a-fA-F]{6}")
RULE_CITATION_RE = re.compile(r"(?<![0-9A-Za-z])RUL-[0-9a-fA-F]{6}(?![0-9A-Za-z])")
RULE_CODE_RE = re.compile(r"(?<![0-9A-Za-z-])RL-[0-9]+(?![0-9A-Za-z])")
# "RL-01 to RL-09": every code of the span is named, not only its two ends.
RULE_SPAN_RE = re.compile(
    r"(?<![0-9A-Za-z-])RL-([0-9]+)\s*(?:to|through|\.\.|-|–|—)\s*RL-([0-9]+)(?![0-9A-Za-z])")
SHA256_RE = re.compile(r"[0-9a-fA-F]{64}")
WITHDRAWAL_RE = re.compile(r"\b(?:withdrawn|superseded|retired|removed)\b", re.IGNORECASE)
REQUIRED_FIELDS = ("uid", "code", "status", "title", "content_sha256")
# A working rule (kind "working", the DevHub register) is listed beside the platform rules so that a document can cite
# its uid. It carries no version, digest or stored row.
WORKING_KIND = "working"
WORKING_FIELDS = ("uid", "code", "status", "title")
KIND_STATUSES = {"platform": ("in_force", "withdrawn"), WORKING_KIND: (WORKING_KIND, "withdrawn")}
QUOTE_MARK_RE = re.compile(r"^[ \t]*(?:>[ \t]*)+", re.MULTILINE)
MARKUP = str.maketrans("", "", "*_`'\"‘’“”")
MIN_FINGERPRINT_CHARS = 60
MIN_FINGERPRINT_WORDS = 4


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
        kind = rule.get("kind", "platform") if isinstance(rule, dict) else "platform"
        if kind not in tuple(KIND_STATUSES):
            raise invalid(f"rule {index} has an unknown kind {kind!r}")
        required = WORKING_FIELDS if kind == WORKING_KIND else REQUIRED_FIELDS
        if not isinstance(rule, dict) or any(
            not isinstance(rule.get(field), str) or not rule[field].strip()
            for field in required
        ):
            raise invalid(f"rule {index} needs nonempty string fields {', '.join(required)}")
        uid = rule["uid"]
        code = rule["code"]
        if not UID_RE.fullmatch(uid):
            raise invalid(f"bad rule uid {uid!r}")
        if uid.lower() in uids:
            raise invalid(f"duplicate rule uid {uid}")
        if code in codes:
            raise invalid(f"duplicate rule code {code}")
        if rule["status"] not in KIND_STATUSES[kind]:
            raise invalid(f"bad status for {uid}: {rule['status']!r}")
        uids.add(uid.lower())
        codes.add(code)

    # The stored rows of every rule version are required: a from-zero build restores the
    # rulebook from them and recomputes each digest (rulebook_round_trip.py).
    if "rulebook_rows" not in export:
        raise invalid("rulebook_rows: missing (regenerate the export with export_rulebook.py)")
    try:
        rows = validate_rows(export["rulebook_rows"])
    except RowsError as exc:
        raise invalid(f"rulebook_rows: {exc}") from exc
    issues = head_issues(rules, rows)
    if issues:
        raise invalid(f"rulebook_rows: {issues[0]}")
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


def _sha256_hex(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def rule_fingerprints(rule_texts: dict[str, str]) -> dict[str, dict]:
    """Build normalized word-count and hash fingerprints for rules of 60+ chars and 4+ words."""
    fingerprints: dict[str, dict] = {}
    for uid, text in rule_texts.items():
        normalized = normalize(text)
        words = normalized.split()
        if len(normalized) < MIN_FINGERPRINT_CHARS or len(words) < MIN_FINGERPRINT_WORDS:
            continue
        fingerprints[uid] = {
            "words": len(words),
            "sha256": _sha256_hex(normalized),
            "head_sha256": _sha256_hex(" ".join(words[:MIN_FINGERPRINT_WORDS])),
        }
    return fingerprints


def _validate_fingerprint_entry(
    uid: str, entry: object, export_uids: set[str], seen_uids: set[str],
) -> str | None:
    if not isinstance(uid, str) or uid.lower() not in export_uids:
        return f"unknown rule uid {uid}"
    if uid.lower() in seen_uids:
        return f"duplicate rule uid {uid}"
    if not isinstance(entry, dict):
        return f"bad entry for {uid}"
    words = entry.get("words")
    if type(words) is not int or words < MIN_FINGERPRINT_WORDS:
        return f"bad words count for {uid}"
    for field in ("sha256", "head_sha256"):
        value = entry.get(field)
        if not isinstance(value, str) or not SHA256_RE.fullmatch(value):
            return f"bad {field} for {uid}"
    return None


def load_fingerprints(path: str | Path, export: dict) -> dict:
    """Load and validate rule copy fingerprints against a loaded export."""
    try:
        raw = Path(path).read_text(encoding="utf-8")
    except FileNotFoundError as exc:
        raise ExportError(f"rule fingerprints missing: {path}") from exc
    except (OSError, UnicodeError) as exc:
        raise ExportError(f"rule fingerprints unreadable: {path}: {exc}") from exc
    if not raw.strip():
        raise ExportError(f"rule fingerprints empty: {path}")
    try:
        data = json.loads(raw, parse_constant=reject_json_constant)
    except (ValueError, RecursionError) as exc:
        raise ExportError(f"rule fingerprints unparsable: {path}: {exc}") from exc

    def invalid(reason: str) -> ExportError:
        return ExportError(f"rule fingerprints invalid: {path}: {reason}")

    if not isinstance(data, dict):
        raise invalid("expected a JSON object")
    if type(data.get("fingerprint_version")) is not int or data["fingerprint_version"] != 1:
        raise invalid("expected fingerprint_version 1")
    rules = data.get("rules")
    if not isinstance(rules, dict) or not rules:
        raise invalid("expected a nonempty rules object")
    export_digest = export.get("manifest", {}).get("set_sha256")
    if export_digest is not None and data.get("export_set_sha256") != export_digest:
        raise invalid("made for a different export (export_set_sha256); regenerate the export and "
                      "the fingerprints together with export_rulebook.py --fingerprints-out")

    export_uids = {rule["uid"].lower() for rule in export["rules"]}
    seen_uids: set[str] = set()
    for uid, entry in rules.items():
        reason = _validate_fingerprint_entry(uid, entry, export_uids, seen_uids)
        if reason is not None:
            raise invalid(reason)
        seen_uids.add(uid.lower())
    return data


def _fingerprint_entries(fingerprints: dict) -> dict[str, dict]:
    rules = fingerprints.get("rules")
    if isinstance(rules, dict) and "fingerprint_version" in fingerprints:
        return rules
    return fingerprints


def _matched_fingerprint_uids(
    words: list[str], head_index: dict[str, list[tuple[str, int, str]]],
) -> set[str]:
    matched: set[str] = set()
    head_len = MIN_FINGERPRINT_WORDS
    for pos in range(len(words) - head_len + 1):
        head = _sha256_hex(" ".join(words[pos:pos + head_len]))
        for uid, word_count, expected_sha in head_index.get(head, ()):
            if uid in matched or pos + word_count > len(words):
                continue
            if _sha256_hex(" ".join(words[pos:pos + word_count])) == expected_sha:
                matched.add(uid)
    return matched


def fingerprint_copy_issues(documents: dict[str, str], fingerprints: dict) -> list[str]:
    """Find documents repeating full rule text using normalized word-window hashes.

    Each document is matched as written and again with blockquote markers removed, so a
    rule quoted over several lines is still found.
    """
    entries = _fingerprint_entries(fingerprints)
    head_index: dict[str, list[tuple[str, int, str]]] = {}
    for uid, entry in entries.items():
        head = entry["head_sha256"].lower()
        head_index.setdefault(head, []).append(
            (uid, entry["words"], entry["sha256"].lower())
        )
    issues: list[str] = []
    for filename, text in documents.items():
        matched: set[str] = set()
        for variant in {text, QUOTE_MARK_RE.sub("", text)}:
            matched |= _matched_fingerprint_uids(normalize(variant).split(), head_index)
        for uid in entries:
            if uid in matched:
                issues.append(f"{filename} repeats full text of {uid}")
    return issues


def named_rule_codes(text: str, codes: dict[str, str]) -> set[str]:
    """The rule codes a text names: each one written, and each listed code inside a written span."""
    plain = text.translate(MARKUP)
    named = set(RULE_CODE_RE.findall(plain))
    for low, high in RULE_SPAN_RE.findall(plain):
        named |= {code for code in codes
                  if code.startswith("RL-") and code[3:].isdigit() and int(low) <= int(code[3:]) <= int(high)}
    return named


def rule_code_uid_issues(adr_files: dict[str, str], export: dict) -> list[str]:
    """Find ADRs naming an exported rule code (RL-nn), alone or inside a span, without citing its UID."""
    code_to_uid = {rule["code"]: rule["uid"] for rule in export["rules"]}
    issues: list[str] = []
    for filename in sorted(adr_files):
        text = adr_files[filename]
        adr_stem = Path(filename).stem
        cited_uids = {match.group().lower() for match in RULE_CITATION_RE.finditer(text)}
        for code in sorted(named_rule_codes(text, code_to_uid)):
            uid = code_to_uid.get(code)
            if uid is not None and uid.lower() not in cited_uids:
                issues.append(f"{adr_stem} names {code} without its uid {uid}")
    return sorted(issues)


def adr_rule_issues(adr_files: dict[str, str], export: dict) -> list[str]:
    """Run citation and rule-code UID checks over ADRs."""
    return rule_citation_issues(adr_files, export) + rule_code_uid_issues(adr_files, export)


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
