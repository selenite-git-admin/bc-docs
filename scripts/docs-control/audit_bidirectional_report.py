"""Report writers for the bidirectional bc-core documentation audit."""
from __future__ import annotations

import sqlite3
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path

from docs_control_common import source_commit, write_markdown_report, write_table

_UNGROUNDED_CURRENT_FROM = """
    FROM doc_claims dc
    JOIN doc_code_assessments dca ON dca.doc_claim_id = dc.doc_claim_id
    JOIN target_documents td ON td.target_doc_id = dc.target_doc_id
    WHERE dc.run_id = ?
      AND td.document_kind IN ('current_chapter', 'curated_reference', 'source_system_reference')
      AND dca.status = 'ungrounded'
"""


def code_area(source_path: str) -> str:
    parts = source_path.replace("\\", "/").split("/")
    if not parts:
        return "(unknown)"
    if parts[0] == "src":
        if len(parts) >= 3 and "." in parts[2]:
            return "/".join(parts[:2])
        if len(parts) >= 3 and parts[1] in {"registry", "boundary", "platform"}:
            return "/".join(parts[:3])
        if len(parts) >= 2:
            return "/".join(parts[:2])
    if parts[0] == "docker" and len(parts) >= 2:
        return "/".join(parts[:2])
    return parts[0]


def priority_rank(priority: str) -> int:
    return {"critical": 1, "high": 2, "medium": 3, "low": 4, "none": 5}.get(priority, 9)


def _query_rows(conn: sqlite3.Connection, sql: str, run_id: int) -> list[tuple[object, ...]]:
    return [tuple(row) for row in conn.execute(sql, (run_id,))]


def _append_section_table(
    lines: list[str],
    heading: str,
    headers: list[str],
    rows: list[tuple[object, ...]],
) -> None:
    lines.extend(["", f"## {heading}", ""])
    write_table(lines, headers, rows)


def _audit_inventory_rows(conn: sqlite3.Connection, run_id: int) -> list[tuple[object, ...]]:
    return _query_rows(
        conn,
        """
        SELECT fact_type, COUNT(*)
        FROM code_facts
        WHERE run_id = ?
        GROUP BY fact_type
        ORDER BY fact_type
        """,
        run_id,
    )


def _audit_claim_grounding_rows(conn: sqlite3.Connection, run_id: int) -> list[tuple[object, ...]]:
    return _query_rows(
        conn,
        """
        SELECT dc.claim_type, dca.status, COUNT(*)
        FROM doc_claims dc
        JOIN doc_code_assessments dca ON dca.doc_claim_id = dc.doc_claim_id
        WHERE dc.run_id = ?
        GROUP BY dc.claim_type, dca.status
        ORDER BY dc.claim_type, dca.status
        """,
        run_id,
    )


def _audit_hotspot_rows(conn: sqlite3.Connection, run_id: int) -> list[tuple[object, ...]]:
    return _query_rows(
        conn,
        f"""
        SELECT dc.canonical_path, dc.claim_type, COUNT(*)
        {_UNGROUNDED_CURRENT_FROM}
        GROUP BY dc.canonical_path, dc.claim_type
        ORDER BY COUNT(*) DESC, dc.canonical_path, dc.claim_type
        LIMIT 30
        """,
        run_id,
    )


def _audit_coverage_depth_rows(conn: sqlite3.Connection, run_id: int) -> list[tuple[object, ...]]:
    return _query_rows(
        conn,
        """
        SELECT cf.fact_type, cda.coverage_depth, COUNT(*)
        FROM code_doc_assessments cda
        JOIN code_facts cf ON cf.code_fact_id = cda.code_fact_id
        WHERE cda.run_id = ?
        GROUP BY cf.fact_type, cda.coverage_depth
        ORDER BY cf.fact_type, cda.coverage_depth
        """,
        run_id,
    )


def _audit_ungrounded_claim_rows(conn: sqlite3.Connection, run_id: int) -> list[tuple[object, ...]]:
    return _query_rows(
        conn,
        f"""
        SELECT dc.canonical_path, dc.line_number, dc.claim_type, dc.claim_text, dca.rationale
        {_UNGROUNDED_CURRENT_FROM}
        ORDER BY dc.canonical_path, dc.line_number
        LIMIT 80
        """,
        run_id,
    )


def write_audit_report(conn: sqlite3.Connection, run_id: int, core_root: Path, report_path: Path) -> None:
    lines = [
        "# Bidirectional bc-core Documentation Audit",
        "",
        f"Generated: `{datetime.now(timezone.utc).isoformat()}`",
        f"Audit run: `{run_id}`",
        f"bc-core commit: `{source_commit(core_root)}`",
        "",
        "## Code Fact Inventory",
        "",
    ]
    write_table(lines, ["Fact Type", "Facts"], _audit_inventory_rows(conn, run_id))
    _append_section_table(
        lines, "Doc Claim Grounding", ["Claim Type", "Status", "Claims"], _audit_claim_grounding_rows(conn, run_id)
    )
    _append_section_table(
        lines, "Ungrounded Claim Hotspots", ["Document", "Claim Type", "Ungrounded Claims"], _audit_hotspot_rows(conn, run_id)
    )
    _append_section_table(
        lines,
        "Code-To-Doc Coverage Depth",
        ["Fact Type", "Coverage Depth", "Facts"],
        _audit_coverage_depth_rows(conn, run_id),
    )
    _append_section_table(
        lines,
        "Ungrounded Current Claims",
        ["Document", "Line", "Claim Type", "Claim", "Rationale"],
        _audit_ungrounded_claim_rows(conn, run_id),
    )
    write_markdown_report(report_path, lines)


def _relevance_priority_rows(conn: sqlite3.Connection, run_id: int) -> list[tuple[object, ...]]:
    return _query_rows(
        conn,
        """
        SELECT cda.relevance_priority, cda.coverage_depth, cf.fact_type, COUNT(*)
        FROM code_doc_assessments cda
        JOIN code_facts cf ON cf.code_fact_id = cda.code_fact_id
        WHERE cda.run_id = ?
          AND cda.relevance_priority != 'none'
        GROUP BY cda.relevance_priority, cda.coverage_depth, cf.fact_type
        ORDER BY CASE cda.relevance_priority WHEN 'critical' THEN 1 WHEN 'high' THEN 2 WHEN 'medium' THEN 3 ELSE 4 END,
                 cda.coverage_depth,
                 cf.fact_type
        """,
        run_id,
    )


def _relevance_area_rows(conn: sqlite3.Connection, run_id: int) -> list[tuple[object, ...]]:
    area_counts: Counter[tuple[str, str, str]] = Counter()
    for row in conn.execute(
        """
        SELECT cda.relevance_priority, cda.coverage_depth, cf.source_path
        FROM code_doc_assessments cda
        JOIN code_facts cf ON cf.code_fact_id = cda.code_fact_id
        WHERE cda.run_id = ?
          AND cda.relevance_priority != 'none'
          AND cda.current_grounded_claims = 0
          AND cf.fact_type != 'code_path'
        """,
        (run_id,),
    ):
        area_counts[(code_area(row[2]), row[0], row[1])] += 1
    ranked = sorted(
        area_counts.items(),
        key=lambda item: (priority_rank(item[0][1]), -item[1], item[0][0], item[0][2]),
    )
    return [(area, priority, depth, count) for (area, priority, depth), count in ranked[:40]]


def _relevance_sample_rows(conn: sqlite3.Connection, run_id: int) -> list[tuple[object, ...]]:
    return _query_rows(
        conn,
        """
        SELECT cda.relevance_priority, cf.fact_type, COALESCE(cf.symbol, ''), cf.source_path,
               COALESCE(cf.evidence, ''), cda.generated_claims, cda.current_claims
        FROM code_doc_assessments cda
        JOIN code_facts cf ON cf.code_fact_id = cda.code_fact_id
        WHERE cda.run_id = ?
          AND cda.relevance_priority IN ('critical', 'high')
          AND cf.fact_type != 'code_path'
        ORDER BY CASE cda.relevance_priority WHEN 'critical' THEN 1 WHEN 'high' THEN 2 ELSE 3 END,
                 cf.fact_type,
                 cf.source_path
        LIMIT 120
        """,
        run_id,
    )


def _relevance_ungrounded_doc_rows(conn: sqlite3.Connection, run_id: int) -> list[tuple[object, ...]]:
    return _query_rows(
        conn,
        f"""
        SELECT dc.canonical_path, COUNT(*)
        {_UNGROUNDED_CURRENT_FROM}
        GROUP BY dc.canonical_path
        ORDER BY COUNT(*) DESC, dc.canonical_path
        LIMIT 80
        """,
        run_id,
    )


def write_relevance_report(conn: sqlite3.Connection, run_id: int, report_path: Path) -> None:
    lines = [
        "# bc-core Relevance And Coverage Queue",
        "",
        f"Generated: `{datetime.now(timezone.utc).isoformat()}`",
        f"Audit run: `{run_id}`",
        "",
        "This queue is a prioritization aid. `generated_only` means the control plane has generated inventory coverage, not necessarily human explanatory coverage.",
        "",
        "## Priority Summary",
        "",
    ]
    write_table(lines, ["Priority", "Coverage Depth", "Fact Type", "Facts"], _relevance_priority_rows(conn, run_id))
    _append_section_table(
        lines,
        "Top Code Areas Without Current Grounding",
        ["Code Area", "Priority", "Coverage Depth", "Facts"],
        _relevance_area_rows(conn, run_id),
    )
    _append_section_table(
        lines,
        "Critical And High Priority Code Fact Samples",
        ["Priority", "Fact Type", "Symbol", "Source Path", "Evidence", "Generated Claims", "Current Claims"],
        _relevance_sample_rows(conn, run_id),
    )
    _append_section_table(
        lines,
        "Current Documents With Ungrounded Claims",
        ["Document", "Ungrounded Claims"],
        _relevance_ungrounded_doc_rows(conn, run_id),
    )
    write_markdown_report(report_path, lines)
