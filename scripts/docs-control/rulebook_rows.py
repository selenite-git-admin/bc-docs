#!/usr/bin/env python3
"""The stored rulebook rows the export carries, so that a from-zero build can restore them.

The platform digest of a rule version (rulebook.fn_rule_version_digest, bc-db 0102) reads
rule, rule_version, rule_version_layer, rule_version_decision, rule_enforcement and
rule_version_term joined to term. The export carries every row of those tables, every
column as stored, and the rule_act and term rows their foreign keys need (and no others),
so that the rows restore with no dangling reference. term_version is not carried: no
carried row references it.

Every value is read as stored, except rule_act.actor_sub (ACTOR_SUB_MARKER) and every
created_by_name (CREATOR_MARKER). Nothing here computes a digest: the restore recomputes
each one with the platform routine (rulebook_round_trip.py).
"""
from __future__ import annotations

import re

ROWS_FORMAT = "rulebook-stored-rows-v1"
# The one column not carried as stored: rule_act.actor_sub is the sign-in identifier of an
# account, and the export is published. The reader writes this fixed marker in its place,
# so a from-zero test database holds the marker, and an export carrying anything else is
# refused. No rule version digest reads the column (bc-db 0102).
ACTOR_SUB_MARKER = "actor-sub-removed"
# created_by_name of every carried table holds the writer's account (an email address), so it
# is masked the same way. No rule version digest reads it (bc-db 0102).
CREATOR_MARKER = "creator-removed"
# Load order: a table follows every table it references.
TABLES: dict[str, dict] = {
    "rule_act": {
        "columns": ["rule_act_id", "act_kind_code", "request_key_text", "request_sha256",
                    "manifest_sha256", "operator_grant_id", "operator_grant_text_sha256",
                    "actor_sub", "actor_role_code", "created_at", "created_by_name"],
        "key": ["rule_act_id"],
    },
    "rule": {
        "columns": ["rule_id", "rule_uid", "rule_code", "rule_act_id", "created_at",
                    "created_by_name"],
        "key": ["rule_id"],
    },
    "term": {
        "columns": ["term_id", "term_uid", "term_name", "rule_act_id", "created_at",
                    "created_by_name", "term_section_code"],
        "key": ["term_id"],
    },
    "rule_version": {
        "columns": ["rule_version_id", "rule_id", "version_number", "supersedes_rule_version_id",
                    "rule_act_id", "rule_status_code", "title_text", "rule_text",
                    "technical_scope_text", "priority_code", "proof_requirement_text",
                    "content_digest_algorithm_code", "content_sha256", "created_at",
                    "created_by_name"],
        # A predecessor is always loaded before its successor.
        "key": ["rule_id", "version_number"],
    },
    "rule_version_layer": {
        "columns": ["rule_version_id", "layer_code", "created_at", "created_by_name"],
        "key": ["rule_version_id", "layer_code"],
    },
    "rule_version_decision": {
        "columns": ["rule_version_id", "decision_ordinal", "authority_ref_code",
                    "decision_part_text", "authority_sha256", "created_at", "created_by_name"],
        "key": ["rule_version_id", "decision_ordinal"],
    },
    "rule_enforcement": {
        "columns": ["rule_version_id", "enforcement_ordinal", "location_code", "repository_code",
                    "check_target_text", "proving_test_ref", "procedure_reason_text",
                    "created_at", "created_by_name"],
        "key": ["rule_version_id", "enforcement_ordinal"],
    },
    "rule_version_term": {
        "columns": ["rule_version_id", "term_id", "created_at", "created_by_name"],
        "key": ["rule_version_id", "term_id"],
    },
}
# (table, columns) -> (referenced table, referenced columns); NULL references are skipped.
FOREIGN_KEYS = [
    ("rule", ("rule_act_id",), "rule_act", ("rule_act_id",)),
    ("term", ("rule_act_id",), "rule_act", ("rule_act_id",)),
    ("rule_version", ("rule_id",), "rule", ("rule_id",)),
    ("rule_version", ("rule_act_id",), "rule_act", ("rule_act_id",)),
    ("rule_version", ("rule_id", "supersedes_rule_version_id"), "rule_version",
     ("rule_id", "rule_version_id")),
    ("rule_version_layer", ("rule_version_id",), "rule_version", ("rule_version_id",)),
    ("rule_version_decision", ("rule_version_id",), "rule_version", ("rule_version_id",)),
    ("rule_enforcement", ("rule_version_id",), "rule_version", ("rule_version_id",)),
    ("rule_version_term", ("rule_version_id",), "rule_version", ("rule_version_id",)),
    ("rule_version_term", ("term_id",), "term", ("term_id",)),
]
# Tables carried only as far as a carried row references them.
REFERENCED_ONLY = {"rule_act", "term"}
DIGEST_ROUTINES = ("fn_rule_version_body", "fn_rule_version_digest")
SHA256_RE = re.compile(r"[0-9a-f]{64}")
TABLE_NAMES = ", ".join(f"'{name}'" for name in TABLES)
MASKED = f"to_jsonb(x) || jsonb_build_object('created_by_name', '{CREATOR_MARKER}')"

# Read inside the snapshot's read-only repeatable-read transaction, with TimeZone UTC, so a
# timestamp is written in one spelling at full precision. jsonb keeps each value as stored
# and writes one line.
ROWS_SQL = f"""SELECT jsonb_build_object(
    'columns', (SELECT jsonb_object_agg(c.relname, (
        SELECT jsonb_agg(a.attname ORDER BY a.attnum) FROM pg_catalog.pg_attribute a
        WHERE a.attrelid = c.oid AND a.attnum > 0 AND NOT a.attisdropped))
        FROM pg_catalog.pg_class c
        WHERE c.relnamespace = 'rulebook'::regnamespace AND c.relkind = 'r'
          AND c.relname IN ({TABLE_NAMES})),
    'digest_routines', (SELECT jsonb_object_agg(p.proname,
            encode(sha256(convert_to(p.prosrc, 'UTF8')), 'hex'))
        FROM pg_catalog.pg_proc p
        WHERE p.pronamespace = 'rulebook'::regnamespace
          AND p.proname IN ('fn_rule_version_body', 'fn_rule_version_digest')),
    'tables', jsonb_build_object(
        'rule_act', (SELECT coalesce(jsonb_agg(
                to_jsonb(x) || jsonb_build_object('actor_sub', '{ACTOR_SUB_MARKER}', 'created_by_name', '{CREATOR_MARKER}')
                ORDER BY x.rule_act_id), '[]'::jsonb)
            FROM rulebook.rule_act x WHERE x.rule_act_id IN (
                SELECT r.rule_act_id FROM rulebook.rule r
                UNION SELECT v.rule_act_id FROM rulebook.rule_version v
                UNION SELECT t.rule_act_id FROM rulebook.term t
                    WHERE t.term_id IN (SELECT vt.term_id FROM rulebook.rule_version_term vt))),
        'rule', (SELECT coalesce(jsonb_agg({MASKED} ORDER BY x.rule_id), '[]'::jsonb)
            FROM rulebook.rule x),
        'term', (SELECT coalesce(jsonb_agg({MASKED} ORDER BY x.term_id), '[]'::jsonb)
            FROM rulebook.term x
            WHERE x.term_id IN (SELECT vt.term_id FROM rulebook.rule_version_term vt)),
        'rule_version', (SELECT coalesce(jsonb_agg({MASKED}
                ORDER BY x.rule_id, x.version_number), '[]'::jsonb)
            FROM rulebook.rule_version x),
        'rule_version_layer', (SELECT coalesce(jsonb_agg({MASKED}
                ORDER BY x.rule_version_id, x.layer_code), '[]'::jsonb)
            FROM rulebook.rule_version_layer x),
        'rule_version_decision', (SELECT coalesce(jsonb_agg({MASKED}
                ORDER BY x.rule_version_id, x.decision_ordinal), '[]'::jsonb)
            FROM rulebook.rule_version_decision x),
        'rule_enforcement', (SELECT coalesce(jsonb_agg({MASKED}
                ORDER BY x.rule_version_id, x.enforcement_ordinal), '[]'::jsonb)
            FROM rulebook.rule_enforcement x),
        'rule_version_term', (SELECT coalesce(jsonb_agg({MASKED}
                ORDER BY x.rule_version_id, x.term_id), '[]'::jsonb)
            FROM rulebook.rule_version_term x)
    )
);"""


class RowsError(ValueError):
    """The stored rows are incomplete, ambiguous or not closed under their foreign keys."""


def _sort_value(value: object) -> tuple:
    # Keys are uuid or code text and integers; text sorts as the platform's uuid order does.
    return (0, value) if type(value) is int else (1, str(value))


def row_sort_key(table: str, row: dict) -> tuple:
    return tuple(_sort_value(row[column]) for column in TABLES[table]["key"])


def _check_value(table: str, column: str, value: object) -> None:
    if value is None or isinstance(value, str) or type(value) is int:
        return
    raise RowsError(f"{table}.{column} holds a value JSON cannot carry as stored: {value!r}")


def _check_table(table: str, rows: object, columns: list[str]) -> list[dict]:
    if not isinstance(rows, list):
        raise RowsError(f"{table}: expected a list of rows")
    seen: set[tuple] = set()
    for row in rows:
        if not isinstance(row, dict) or sorted(row) != sorted(columns):
            raise RowsError(f"{table}: a row does not have exactly the stored columns")
        for column, value in row.items():
            _check_value(table, column, value)
        key = row_sort_key(table, row)
        if key in seen:
            raise RowsError(f"{table}: duplicate row {key}")
        seen.add(key)
    return sorted(rows, key=lambda row: row_sort_key(table, row))


def _check_closure(tables: dict[str, list[dict]]) -> None:
    referenced: dict[str, set] = {name: set() for name in REFERENCED_ONLY}
    for table, columns, target, target_columns in FOREIGN_KEYS:
        present = {tuple(row[column] for column in target_columns) for row in tables[target]}
        for row in tables[table]:
            value = tuple(row[column] for column in columns)
            if any(part is None for part in value):
                continue
            if value not in present:
                raise RowsError(f"{table} references a {target} row the export does not carry: {value}")
            if target in referenced:
                referenced[target].add(value)
    for target in REFERENCED_ONLY:
        key = TABLES[target]["key"]
        extra = {tuple(row[column] for column in key) for row in tables[target]} - referenced[target]
        if extra:
            raise RowsError(f"{target} carries a row no carried row references: {sorted(extra)[0]}")


def _check_chains(tables: dict[str, list[dict]]) -> None:
    versions = {row["rule_version_id"]: row for row in tables["rule_version"]}
    successors: set = set()
    for row in tables["rule_version"]:
        if not SHA256_RE.fullmatch(str(row["content_sha256"])):
            raise RowsError(f"rule_version {row['rule_version_id']}: content_sha256 is not sha256 hex")
        predecessor_id = row["supersedes_rule_version_id"]
        if predecessor_id is None:
            if row["version_number"] != 1:
                raise RowsError(f"rule_version {row['rule_version_id']}: no predecessor but not version 1")
            continue
        if predecessor_id in successors:
            raise RowsError(f"rule_version {predecessor_id} has two successors")
        successors.add(predecessor_id)
        if versions[predecessor_id]["version_number"] != row["version_number"] - 1:
            raise RowsError(f"rule_version {row['rule_version_id']}: predecessor is not the version before it")


def validate_rows(rows: object) -> dict:
    """Validate the carried rows and return them in their canonical order."""
    if not isinstance(rows, dict) or set(rows) != {"format", "columns", "digest_routines", "tables"}:
        raise RowsError("expected format, columns, digest_routines and tables")
    if rows["format"] != ROWS_FORMAT:
        raise RowsError(f"unknown rows format {rows['format']!r}")
    columns = rows["columns"]
    expected = {name: spec["columns"] for name, spec in TABLES.items()}
    if not isinstance(columns, dict) or set(columns) != set(expected) or any(
        sorted(columns[name]) != sorted(expected[name]) or len(set(columns[name])) != len(columns[name])
        for name in expected
    ):
        raise RowsError("the stored columns are not the ones this export carries "
                        "(a schema change needs rulebook_rows.py changed with it)")
    routines = rows["digest_routines"]
    if (not isinstance(routines, dict) or set(routines) != set(DIGEST_ROUTINES)
            or not all(isinstance(value, str) and SHA256_RE.fullmatch(value) for value in routines.values())):
        raise RowsError("expected the sha256 of each digest routine's stored source")
    tables = rows["tables"]
    if not isinstance(tables, dict) or set(tables) != set(TABLES):
        raise RowsError("expected exactly the carried tables")
    ordered = {name: _check_table(name, tables[name], columns[name]) for name in TABLES}
    if any(row["actor_sub"] != ACTOR_SUB_MARKER for row in ordered["rule_act"]):
        raise RowsError("rule_act.actor_sub is an account identifier: the export carries only its marker")
    if any(row["created_by_name"] != CREATOR_MARKER for table in ordered.values() for row in table):
        raise RowsError("created_by_name is an account identifier: the export carries only its marker")
    _check_closure(ordered)
    _check_chains(ordered)
    return {"format": ROWS_FORMAT, "columns": {name: list(columns[name]) for name in TABLES},
            "digest_routines": dict(routines), "tables": ordered}


def head_issues(rules: list[dict], rows: dict) -> list[str]:
    """Each exported platform rule's head must be the carried version it names, with the same digest."""
    rules = [rule for rule in rules if rule.get("kind") != "working"]  # working rules have no stored row
    versions = {row["rule_version_id"]: row for row in rows["tables"]["rule_version"]}
    rule_ids = {row["rule_uid"]: row["rule_id"] for row in rows["tables"]["rule"]}
    successors = {row["supersedes_rule_version_id"] for row in rows["tables"]["rule_version"]}
    heads = {row["rule_id"]: row["rule_version_id"] for row in rows["tables"]["rule_version"]
             if row["rule_version_id"] not in successors}
    issues = []
    if set(rule_ids) != {rule["uid"] for rule in rules}:
        issues.append("the carried rule rows are not the exported rules")
    for rule in rules:
        version = versions.get(rule.get("rule_version_id"))
        if (version is None or rule_ids.get(rule["uid"]) != version["rule_id"]
                or heads.get(version["rule_id"]) != version["rule_version_id"]
                or version["content_sha256"] != rule["content_sha256"]
                or version["version_number"] != rule.get("version_number")):
            issues.append(f"{rule['uid']}: the exported head is not its carried current version")
    return issues
