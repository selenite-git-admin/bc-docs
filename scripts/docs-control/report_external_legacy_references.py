#!/usr/bin/env python3
"""Scan project repositories for legacy documentation-root references."""
from __future__ import annotations

import re
from collections import Counter
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path

from docs_control_common import (
    clip, reference_class, scan_roots, walk_text_files, write_markdown_report, write_table,
)

ROOT = Path(__file__).resolve().parents[2]
PROJECTS_ROOT = ROOT.parent
REPORT_PATH = ROOT / "docs-control" / "reports" / "external-legacy-reference-scan.md"

TOKENS = [
    "BareCount-Documentation",
    "BareCount-Intra-Site",
    "bc-docs-safe-delete",
    "bc-docs-site",
    "bc-docs-v2",
    "bc-docs-v3",
    "documentation.cxofacts",
    "platform-documentation",
]

TOKEN_RE = re.compile("|".join(re.escape(token) for token in TOKENS), flags=re.IGNORECASE)


@dataclass(frozen=True)
class MatchRow:
    repo: str
    path: Path
    line_number: int
    token: str
    reference_class: str
    excerpt: str


def scan_file(repo: str, path: Path) -> list[MatchRow]:
    try:
        text = path.read_text(encoding="utf-8", errors="replace")
    except OSError:
        return []
    rows: list[MatchRow] = []
    for line_number, line in enumerate(text.splitlines(), start=1):
        for match in TOKEN_RE.finditer(line):
            rows.append(MatchRow(repo, path, line_number, match.group(0), reference_class(path), clip(line, 180)))
    return rows


def _append_match_tables(lines: list[str], operational_rows: list[MatchRow], matches: list[MatchRow]) -> None:
    lines.extend(
        [
            "",
            "## Code Or Config References",
            "",
            "These are the first external references to review during cutover because they may affect runtime tools, scripts, schema comments, or repo guidance.",
            "",
        ]
    )
    write_table(
        lines,
        ["Repo", "Path", "Line", "Token", "Excerpt"],
        [
            (row.repo, row.path.relative_to(PROJECTS_ROOT), row.line_number, row.token, row.excerpt)
            for row in operational_rows
        ],
    )
    lines.extend(["", "## Matches", ""])
    write_table(
        lines,
        ["Repo", "Path", "Line", "Token", "Reference Class", "Excerpt"],
        [
            (row.repo, row.path.relative_to(PROJECTS_ROOT), row.line_number, row.token, row.reference_class, row.excerpt)
            for row in matches
        ],
    )


def write_report(matches: list[MatchRow]) -> None:
    repo_counts = Counter(row.repo for row in matches)
    token_counts = Counter(row.token.lower() for row in matches)
    class_counts = Counter(row.reference_class for row in matches)
    operational_rows = [row for row in matches if row.reference_class == "code_or_config"]
    lines = [
        "# External Legacy Reference Scan",
        "",
        f"Generated: `{datetime.now(timezone.utc).isoformat()}`",
        f"Scan root: `{PROJECTS_ROOT}`",
        f"Matches: `{len(matches)}`",
        "",
        "## Safety Boundary",
        "",
        "- Scan only; this report does not edit, move, delete, or repoint files.",
        "- Scans BareCount/MCP-relevant project repos only; excludes `bc-docs-v3`, `bc-docs-v4`, `bc-docs-safe-delete`, and `Archived`.",
        "- Claude/Codex user-profile and MCP config scans are deferred until the user approves the cutover window.",
        "",
        "## Summary By Repo",
        "",
    ]
    write_table(lines, ["Repo", "Matches"], repo_counts.most_common())
    lines.extend(["", "## Summary By Token", ""])
    write_table(lines, ["Token", "Matches"], token_counts.most_common())
    lines.extend(["", "## Summary By Reference Class", ""])
    write_table(lines, ["Reference Class", "Matches"], class_counts.most_common())
    _append_match_tables(lines, operational_rows, matches)
    write_markdown_report(REPORT_PATH, lines)


def main() -> None:
    matches: list[MatchRow] = []
    for root in scan_roots(PROJECTS_ROOT):
        for path in walk_text_files(root):
            matches.extend(scan_file(root.name, path))
    write_report(matches)
    print(f"matches={len(matches)}")
    print(f"wrote {REPORT_PATH}")


if __name__ == "__main__":
    main()
