#!/usr/bin/env python3
"""ADR hygiene audit (DEC-623f8f / D370).

Enforces the ADR Hygiene Policy and rulebook citation checks over
docs/governance/adrs/, and the one-copy rule (RL-128) over every tracked
markdown document in the repository:

  1. Supersession pair rule — an ADR with `supersedes: DEC-xxx` requires the
     target's `status` to be `superseded` (and SHOULD carry `superseded_by`).
     Unflipped pairs are reported as supersessionIssues.
  2. Stuck-proposed rule — an ADR left in `status: proposed` for more than
     STALE_PROPOSED_DAYS days.
  3. Rulebook citations — cited rule UIDs must exist in the published export,
     and withdrawn rules must be identified as such (DEC-24e06e).
  4. One copy (RL-128) - no tracked *.md file, in any folder, repeats the full
     text of a platform rule. The published copy is the rulebook export (JSON).
  5. Superseded citations (RL-88) - each chapter sentence that cites a superseded
     uid without its successor is flagged (superseded_citations.py). A flag only:
     it never changes the exit code.

Advisory (non-failing) checks: classification coverage (subdomain + focus) and
missing/duplicate uids. Pure diagnostic — writes a report and prints a summary.
Supersession, rule citation and rule copy issues cause exit 1; a run that finds
no chapter to scan exits 2.

Replaces the never-migrated `scripts/adr-audit.js` referenced in CLAUDE.md;
matches the Python docs-control toolchain (v3->v4 refactor).
"""
from __future__ import annotations

import argparse
import os
import re
import subprocess
import sys
from collections import Counter
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path

from rulebook_export import (
    ExportError,
    adr_rule_issues,
    fingerprint_copy_issues,
    load_export,
    load_fingerprints,
)
from superseded_citations import describe, is_chapter, stale_citations

ROOT = Path(__file__).resolve().parents[2]
ADR_DIR = ROOT / "docs" / "governance" / "adrs"
RULEBOOK_EXPORT_PATH = ROOT / "docs" / "governance" / "rules" / "rulebook-export.json"
RULEBOOK_FINGERPRINTS_PATH = (
    ROOT / "docs" / "governance" / "rules" / "rulebook-copy-fingerprints.json"
)
REPORT_PATH = ROOT / "docs-control" / "reports" / "adr-hygiene.md"
STALE_PROPOSED_DAYS = 30

KEY_RE = re.compile(r"^([A-Za-z][\w-]*):\s*(.*)$")
LIST_ITEM_RE = re.compile(r"^\s*-\s*(.+)$")


def parse_frontmatter(text: str) -> dict:
    """Manual YAML-frontmatter parse: scalars, inline `[a, b]`, and block lists."""
    lines = text.splitlines()
    if not lines or lines[0].strip() != "---":
        return {}
    fm: dict = {}
    cur_list_key: str | None = None
    for line in lines[1:]:
        if line.strip() == "---":
            break
        m = KEY_RE.match(line)
        if m:
            key, raw = m.group(1), m.group(2).strip()
            val = raw.strip("\"'")
            if raw == "":
                fm[key] = []
                cur_list_key = key
            elif raw.startswith("[") and raw.endswith("]"):
                fm[key] = [
                    x.strip().strip("\"'") for x in raw[1:-1].split(",") if x.strip()
                ]
                cur_list_key = None
            else:
                fm[key] = val
                cur_list_key = None
            continue
        item = LIST_ITEM_RE.match(line)
        if item and cur_list_key is not None and isinstance(fm.get(cur_list_key), list):
            fm[cur_list_key].append(item.group(1).strip().strip("\"'"))
    return fm


def as_list(value) -> list[str]:
    if value is None:
        return []
    if isinstance(value, list):
        return [v for v in value if v]
    return [value] if value else []


def parse_date(value: str | None):
    if not value:
        return None
    m = re.match(r"(\d{4})-(\d{2})-(\d{2})", value)
    if not m:
        return None
    return datetime(int(m.group(1)), int(m.group(2)), int(m.group(3)), tzinfo=timezone.utc)


def load_adrs() -> tuple[list[dict], dict[str, dict], list[str], dict[str, str], int]:
    """Read every ADR file; return records, by-uid index, duplicate uids, texts, quarantine count."""
    adrs: list[dict] = []
    by_uid: dict[str, dict] = {}
    dup_uids: list[str] = []
    adr_files: dict[str, str] = {}
    quarantined = 0
    for path in sorted(ADR_DIR.glob("ADR-*.md")):
        text = path.read_text(encoding="utf-8", errors="replace")
        adr_files[path.name] = text
        fm = parse_frontmatter(text)
        rec = {"file": path.name, **fm}
        adrs.append(rec)
        uid = fm.get("uid")
        if not uid:
            continue
        # A self-quarantined duplicate marks itself: superseded_by its OWN uid, or
        # an explicit [QUARANTINED ...] title. It is a dispositioned artifact — not
        # the canonical row and not a duplicate-uid violation.
        title_up = str(fm.get("title", "")).upper()
        if fm.get("superseded_by") == uid or "QUARANTINED" in title_up:
            rec["_quarantine"] = True
            quarantined += 1
            continue
        if uid in by_uid:
            dup_uids.append(uid)
        by_uid[uid] = rec
    return adrs, by_uid, dup_uids, adr_files, quarantined


def find_supersession_issues(adrs: list[dict], by_uid: dict[str, dict]) -> list[str]:
    """Report supersession pairs whose target is missing, not flipped, or lacks superseded_by."""
    issues: list[str] = []
    for rec in adrs:
        targets = as_list(rec.get("supersedes")) + as_list(rec.get("supersedes_ref"))
        for target in targets:
            t = by_uid.get(target)
            if t is None:
                issues.append(
                    f"{rec.get('uid', rec['file'])} supersedes {target} — TARGET NOT FOUND"
                )
            elif str(t.get("status", "")).lower() != "superseded":
                issues.append(
                    f"{rec.get('uid', rec['file'])} supersedes {target} — "
                    f"target status is '{t.get('status')}', expected 'superseded'"
                )
            elif not t.get("superseded_by"):
                issues.append(
                    f"{rec.get('uid', rec['file'])} supersedes {target} — target is "
                    f"superseded but MISSING superseded_by (SHOULD be set)"
                )
    return issues


def find_stuck_proposed(adrs: list[dict], now: datetime) -> list[str]:
    """List ADRs left in `proposed` for longer than STALE_PROPOSED_DAYS (or undated)."""
    stuck: list[str] = []
    for rec in adrs:
        if str(rec.get("status", "")).lower() != "proposed":
            continue
        dt = parse_date(rec.get("date"))
        age = (now - dt).days if dt else None
        if age is None or age > STALE_PROPOSED_DAYS:
            stuck.append(
                f"{rec.get('uid', rec['file'])} — "
                f"{'age unknown (no date)' if age is None else f'{age}d old'} — "
                f"{str(rec.get('title', ''))[:70]}"
            )
    return stuck


@dataclass(frozen=True)
class AuditSummary:
    adrs: list[dict]
    status_counts: Counter
    supersession_issues: list[str]
    citation_issues: list[str]
    stuck_proposed: list[str]
    missing_classification: list[str]
    dup_uids: list[str]
    quarantined: int
    superseded_citations: list[str]


def build_report_lines(now: datetime, summary: AuditSummary) -> list[str]:
    """Build the Markdown lines of the hygiene report."""
    lines: list[str] = []
    lines.append("# ADR hygiene audit (D370 / DEC-623f8f)")
    lines.append("")
    lines.append(f"Generated: {now.isoformat()}")
    lines.append(f"ADRs scanned: {len(summary.adrs)}")
    lines.append(f"Status distribution: {dict(sorted(summary.status_counts.items()))}")
    lines.append("")
    lines.append(f"## supersessionIssues ({len(summary.supersession_issues)}) — MUST be 0")
    lines.extend(f"- {s}" for s in summary.supersession_issues) or lines.append("- (none)")
    lines.append("")
    lines.append(f"## ruleCitationIssues ({len(summary.citation_issues)}) — MUST be 0")
    lines.extend(f"- {issue}" for issue in summary.citation_issues)
    if not summary.citation_issues:
        lines.append("- (none)")
    lines.append("")
    lines.append(
        f"## flagged - superseded ADR cited without its successor, RL-88 ({len(summary.superseded_citations)})"
    )
    lines.extend(f"- {s}" for s in summary.superseded_citations)
    if not summary.superseded_citations:
        lines.append("- (none)")
    lines.append("")
    lines.append(f"## stuck 'proposed' (> {STALE_PROPOSED_DAYS}d) ({len(summary.stuck_proposed)})")
    lines.extend(f"- {s}" for s in summary.stuck_proposed) or lines.append("- (none)")
    lines.append("")
    lines.append(f"## advisory — missing subdomain/focus ({len(summary.missing_classification)})")
    lines.append(f"## quarantined duplicates skipped: {summary.quarantined}")
    if summary.dup_uids:
        lines.append(f"## WARNING — duplicate uids: {sorted(set(summary.dup_uids))}")
    return lines


def print_summary(summary: AuditSummary) -> None:
    """Print the console summary of the audit."""
    print(f"ADR hygiene audit - {len(summary.adrs)} ADRs scanned")
    print(f"  status: {dict(sorted(summary.status_counts.items()))}")
    print(
        f"  supersessionIssues: {len(summary.supersession_issues)}"
        + ("" if not summary.supersession_issues else "")
    )
    for s in summary.supersession_issues:
        print(f"    x {s}")
    print(f"  ruleCitationIssues: {len(summary.citation_issues)}")
    for issue in summary.citation_issues:
        print(f"    x {issue}")
    print(f"  stuck-proposed (>{STALE_PROPOSED_DAYS}d): {len(summary.stuck_proposed)}")
    for s in summary.stuck_proposed:
        print(f"    ! {s}")
    print(f"  advisory missing subdomain/focus: {len(summary.missing_classification)}")
    print(f"  quarantined duplicates skipped: {summary.quarantined}")
    if summary.dup_uids:
        print(f"  WARNING duplicate uids: {sorted(set(summary.dup_uids))}")
    print(f"  report: {REPORT_PATH.relative_to(ROOT)}")


def load_markdown_documents() -> dict[str, str]:
    """Read every tracked markdown file, keyed by repository-relative path."""
    try:
        listed = subprocess.run(
            ["git", "-C", str(ROOT), "ls-files", "-z", "--", ":(icase)*.md"],
            capture_output=True, check=True,
        ).stdout.decode("utf-8")
        return {
            name: (ROOT / name).read_text(encoding="utf-8", errors="replace")
            for name in listed.split("\0") if name
        }
    except (OSError, UnicodeError, subprocess.CalledProcessError) as exc:
        raise ExportError(f"cannot read the tracked markdown documents: {exc}") from exc


def check_rule_issues(
    adr_files: dict[str, str],
    documents: dict[str, str],
    export_path: Path,
    fingerprints_path: Path,
) -> list[str]:
    """Load the export and fingerprints and run rulebook citation and copy checks."""
    try:
        export = load_export(export_path)
    except ExportError as exc:
        return [str(exc)]
    try:
        fingerprints = load_fingerprints(fingerprints_path, export)
    except ExportError as exc:
        return adr_rule_issues(adr_files, export) + [str(exc)]
    return adr_rule_issues(adr_files, export) + fingerprint_copy_issues(documents, fingerprints)


def _parse_args() -> argparse.Namespace:
    ap = argparse.ArgumentParser(description="ADR hygiene audit (D370).")
    ap.add_argument("--strict", action="store_true",
                    help="also fail (exit 1) on stuck-proposed ADRs")
    ap.add_argument("--rulebook-export", type=Path, default=RULEBOOK_EXPORT_PATH,
                    help="path to the published rulebook export")
    ap.add_argument("--rule-fingerprints", type=Path, default=RULEBOOK_FINGERPRINTS_PATH,
                    help="path to the rulebook copy fingerprints")
    return ap.parse_args()


def _load_validated_documents() -> dict[str, str] | None:
    if not ADR_DIR.is_dir():
        print(f"ADR dir not found: {ADR_DIR}", file=sys.stderr)
        return None
    if not any(ADR_DIR.glob("ADR-*.md")):
        print(f"no ADR-*.md under {ADR_DIR}; an audit that scans nothing fails (RL-65)", file=sys.stderr)
        return None
    try:
        documents = load_markdown_documents()
    except ExportError as exc:
        print(exc, file=sys.stderr)
        return None
    if not documents:
        print(f"no tracked *.md under {ROOT}; an audit that scans nothing fails (RL-65)", file=sys.stderr)
        return None
    if not any(map(is_chapter, documents)):
        print(f"no chapter under {ROOT / 'docs'}; an audit that scans nothing fails (RL-65)", file=sys.stderr)
        return None
    return documents


def main() -> int:
    args = _parse_args()
    documents = _load_validated_documents()
    if documents is None:
        return 2

    now = datetime.now(timezone.utc)
    adrs, by_uid, dup_uids, adr_files, quarantined = load_adrs()
    supersession_issues = find_supersession_issues(adrs, by_uid)
    citation_issues = check_rule_issues(
        adr_files, documents, args.rulebook_export, args.rule_fingerprints,
    )
    print(f"one-copy scan (RL-128) - {len(documents)} tracked markdown files scanned")

    stuck_proposed = find_stuck_proposed(adrs, now)
    missing_classification = [
        rec.get("uid", rec["file"])
        for rec in adrs
        if not rec.get("subdomain") or not rec.get("focus")
    ]
    status_counts = Counter(str(r.get("status", "MISSING")) for r in adrs)
    flagged = [describe(f) for f in stale_citations(documents, adrs)]
    summary = AuditSummary(
        adrs=adrs,
        status_counts=status_counts,
        supersession_issues=supersession_issues,
        citation_issues=citation_issues,
        stuck_proposed=stuck_proposed,
        missing_classification=missing_classification,
        dup_uids=dup_uids,
        quarantined=quarantined,
        superseded_citations=flagged,
    )

    lines = build_report_lines(now, summary)
    REPORT_PATH.parent.mkdir(parents=True, exist_ok=True)
    REPORT_PATH.write_text("\n".join(lines) + "\n", encoding="utf-8")

    print_summary(summary)
    print(f"  flagged, superseded ADR cited without its successor (RL-88, not failing): {len(flagged)}")
    for s in flagged:
        print(f"    ! {s}")
    if flagged and os.environ.get("GITHUB_ACTIONS") == "true":
        print(f"::warning title=RL-88::{len(flagged)} chapter sentence(s) cite a superseded ADR without its successor; see this step's log")

    if supersession_issues or citation_issues:
        return 1
    if args.strict and stuck_proposed:
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
