#!/usr/bin/env python3
"""Restore the rulebook export's stored rows into an empty rulebook and recompute every digest.

The empty rulebook is built from the bc-db migrations named in
docs-control/rulebook-schema-pin.json, checked byte for byte against the pin: their
rulebook tables, constraints, indexes and foreign keys, and the platform routines
rulebook.fn_rule_version_body, rulebook.fn_rule_version_digest and
rulebook.fn_current_rule_version as written. The guard triggers, grants and comments are
not built: the restore relies on no guard, it recomputes.

Then, in one transaction that is rolled back (the database is left as it was):
  1. every carried row is loaded as stored;
  2. the restored rows are read back with the export's own reader and must equal the
     export (every column, every value), and the built routines must be byte for byte
     the platform's (their stored-source sha256, carried in the export);
  3. rulebook.fn_rule_version_digest is called for every rule version and must equal its
     stored content_sha256; each predecessor link must resolve to the version before it.

The database must not hold a rulebook schema; the run refuses otherwise. Point --psql at an
empty scratch database, never at the platform.

Exit 0 every digest recomputed equal; 1 a mismatch; 2 the round trip could not run.
"""
from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path
import re
import secrets
import shlex
import subprocess
import sys

from rulebook_export import ExportError, load_export, reject_json_constant
from rulebook_rows import ROWS_FORMAT, ROWS_SQL, TABLES, RowsError, validate_rows
from scratch_guard import guard_sql

ROOT = Path(__file__).resolve().parents[2]
PIN_PATH = ROOT / "docs-control" / "rulebook-schema-pin.json"
ROUTINES = ("fn_current_rule_version", "fn_rule_version_body", "fn_rule_version_digest")
TIMEOUT_SECONDS = 300
TABLE_RE = re.compile(r"CREATE TABLE rulebook\.(\w+) \(")
INDEX_RE = re.compile(r"CREATE (?:UNIQUE )?INDEX (\w+) ON rulebook\.(\w+) ")
ALTER_RE = re.compile(r"ALTER TABLE rulebook\.(\w+) (?:ADD|DROP) (?:COLUMN|CONSTRAINT) ")
DROP_INDEX_RE = re.compile(r"DROP INDEX rulebook\.(\w+)$")
ROUTINE_RE = re.compile(r"CREATE (?:OR REPLACE )?FUNCTION rulebook\.(\w+)\(")


class RoundTripError(RuntimeError):
    """The round trip could not run."""


def split_statements(sql: str) -> list[str]:
    """Split SQL text into statements, respecting comments, quotes and dollar quotes."""
    statements, start, i, n = [], 0, 0, len(sql)
    while i < n:
        char = sql[i]
        if sql.startswith("--", i):
            i = sql.find("\n", i)
            i = n if i < 0 else i
        elif sql.startswith("/*", i):
            end = sql.find("*/", i + 2)
            if end < 0:
                raise RoundTripError("unterminated block comment")
            i = end + 2
            continue
        elif char == "'":
            escaped = i > 0 and sql[i - 1] in "Ee" and (i < 2 or not (sql[i - 2].isalnum() or sql[i - 2] == "_"))
            i += 1
            while i < n:
                if escaped and sql[i] == "\\":
                    i += 2
                    continue
                if sql[i] == "'":
                    if sql.startswith("''", i):
                        i += 2
                        continue
                    break
                i += 1
            if i >= n:
                raise RoundTripError("unterminated string")
        elif char == '"':
            end = sql.find('"', i + 1)
            if end < 0:
                raise RoundTripError("unterminated identifier")
            i = end
        elif char == "$":
            match = re.match(r"\$(?:[A-Za-z_][A-Za-z0-9_]*)?\$", sql[i:])
            if match and not (i > 0 and (sql[i - 1].isalnum() or sql[i - 1] == "_")):
                tag = match.group()
                end = sql.find(tag, i + len(tag))
                if end < 0:
                    raise RoundTripError(f"unterminated dollar quote {tag}")
                i = end + len(tag)
                continue
        elif char == ";":
            statements.append(sql[start:i].strip())
            start = i + 1
        i += 1
    if sql[start:].strip() and not all(
        line.strip().startswith("--") or not line.strip() for line in sql[start:].splitlines()
    ):
        raise RoundTripError("text after the last statement")
    return [statement for statement in statements if statement]


def _strip_comments(statement: str) -> str:
    lines = statement.splitlines()
    while lines and (not lines[0].strip() or lines[0].lstrip().startswith("--")):
        lines.pop(0)
    return "\n".join(lines)


def _select(statement: str, indexes: set[str]) -> tuple[str, str] | None:
    """Return (kind, name) when the statement builds part of the restored rulebook."""
    head = statement.split("\n", 1)[0]
    if (match := TABLE_RE.match(head)) and match.group(1) in TABLES:
        return "table", match.group(1)
    if (match := INDEX_RE.match(head)) and match.group(2) in TABLES:
        indexes.add(match.group(1))
        return "index", match.group(1)
    if (match := ALTER_RE.match(head)) and match.group(1) in TABLES:
        return "alter", match.group(1)
    if (match := DROP_INDEX_RE.match(head)) and match.group(1) in indexes:
        return "drop_index", match.group(1)
    if (match := ROUTINE_RE.match(head)) and match.group(1) in ROUTINES:
        return "routine", match.group(1)
    return None


def load_pin(path: Path = PIN_PATH) -> dict:
    pin = json.loads(path.read_text(encoding="utf-8"), parse_constant=reject_json_constant)
    if (not isinstance(pin, dict) or not re.fullmatch(r"[0-9a-f]{40}", str(pin.get("source_commit")))
            or not isinstance(pin.get("migrations"), dict) or not pin["migrations"]):
        raise RoundTripError(f"bad schema pin {path}")
    return pin


def schema_statements(bc_db: Path, pin: dict) -> list[str]:
    """The statements that build the empty rulebook, from the pinned migrations in order."""
    selected, kinds, indexes = [], {}, set()
    for name, expected in pin["migrations"].items():
        raw = (bc_db / name).read_bytes()
        if hashlib.sha256(raw).hexdigest() != expected:
            raise RoundTripError(f"{name} is not the pinned file (bc-db {pin['source_commit']})")
        for statement in split_statements(raw.decode("utf-8").replace("\r\n", "\n")):
            statement = _strip_comments(statement)
            chosen = _select(statement, indexes)
            if chosen is not None:
                selected.append(statement)
                kinds.setdefault(chosen, 0)
                kinds[chosen] += 1
    missing = [name for name in TABLES if kinds.get(("table", name)) != 1]
    missing += [name for name in ROUTINES if not kinds.get(("routine", name))]
    if missing:
        raise RoundTripError(f"the pinned migrations do not build {', '.join(missing)} exactly once")
    return selected


def _literal(payload: str) -> str:
    tag = f"$rows_{secrets.token_hex(8)}$"
    if tag in payload:
        raise RoundTripError("dollar tag collision")
    return f"{tag}{payload}{tag}"


def round_trip_sql(statements: list[str], rows: dict) -> str:
    lines = [r"\set QUIET 1", r"\encoding UTF8", "BEGIN;", "SET LOCAL TimeZone = 'UTC';",
             guard_sql(),  # RL-67: refused by the server here, before the first write
             "CREATE SCHEMA rulebook;"]
    lines += [statement + ";" for statement in statements]
    for table in TABLES:
        payload = json.dumps(rows["tables"][table], sort_keys=True)
        lines.append(f"INSERT INTO rulebook.{table} SELECT * FROM "
                     f"jsonb_populate_recordset(NULL::rulebook.{table}, {_literal(payload)}::jsonb);")
    lines.append(ROWS_SQL)
    lines.append("""SELECT coalesce(jsonb_agg(jsonb_build_object(
    'rule_version_id', v.rule_version_id, 'rule_uid', r.rule_uid, 'version_number', v.version_number,
    'stored', v.content_sha256, 'recomputed', rulebook.fn_rule_version_digest(v.rule_version_id),
    'predecessor_version_number', p.version_number, 'predecessor_named', v.supersedes_rule_version_id IS NOT NULL)
    ORDER BY r.rule_uid, v.version_number), '[]'::jsonb)
  FROM rulebook.rule_version v JOIN rulebook.rule r ON r.rule_id = v.rule_id
  LEFT JOIN rulebook.rule_version p ON p.rule_version_id = v.supersedes_rule_version_id;""")
    lines.append("ROLLBACK;")
    return "\n".join(lines) + "\n"


def run_psql(command: list[str], sql: str) -> bytes:
    try:
        result = subprocess.run([*command, "-X", "-At", "-v", "ON_ERROR_STOP=1"],
                                input=sql.encode("utf-8"), capture_output=True, timeout=TIMEOUT_SECONDS)
    except subprocess.TimeoutExpired as exc:
        raise RoundTripError("the database timed out") from exc
    except OSError as exc:
        raise RoundTripError(f"could not start psql: {exc}") from exc
    if result.returncode != 0:
        detail = result.stderr.decode("utf-8", "replace").strip().splitlines()
        said = next((line for line in detail if "ERROR:" in line), detail[-1]) if detail else result.returncode
        raise RoundTripError(f"the database refused the round trip: {said}")
    return result.stdout


def compare(export_rows: dict, output: bytes) -> tuple[list[str], dict]:
    lines = output.decode("utf-8").removesuffix("\n").split("\n")
    if len(lines) != 2:
        raise RoundTripError(f"expected two result lines, got {len(lines)}")
    restored_raw, versions = (json.loads(line, parse_constant=reject_json_constant) for line in lines)
    issues: list[str] = []
    try:
        restored = validate_rows({"format": ROWS_FORMAT, **restored_raw})
    except RowsError as exc:
        return [f"the restored rows are not a carried rulebook: {exc}"], {}
    if restored["columns"] != export_rows["columns"]:
        issues.append("the built tables do not have the export's stored columns in the stored order")
    if restored["digest_routines"] != export_rows["digest_routines"]:
        issues.append("the built digest routines are not byte for byte the platform's")
    for table in TABLES:
        if restored["tables"][table] != export_rows["tables"][table]:
            issues.append(f"{table}: the restored rows differ from the export")
    for version in versions:
        label = f"{version['rule_uid']} v{version['version_number']} ({version['rule_version_id']})"
        if version["recomputed"] != version["stored"]:
            issues.append(f"{label}: recomputed digest {version['recomputed']} differs from stored {version['stored']}")
        expected = version["version_number"] - 1 or None
        if version["predecessor_version_number"] != expected or version["predecessor_named"] != bool(expected):
            issues.append(f"{label}: the predecessor link does not resolve to the version before it")
    counts = {table: len(export_rows["tables"][table]) for table in TABLES}
    counts["versions_recomputed"] = len(versions)
    counts["versions_equal"] = sum(1 for version in versions if version["recomputed"] == version["stored"])
    if len(versions) != counts["rule_version"]:
        issues.append("not every carried version was recomputed")
    return issues, counts


def round_trip(export_path: Path, bc_db: Path, psql: list[str], pin_path: Path = PIN_PATH) -> tuple[list[str], dict]:
    try:
        export = load_export(export_path)
    except ExportError as exc:
        raise RoundTripError(str(exc)) from exc
    if "rulebook_rows" not in export:
        raise RoundTripError("the export carries no stored rows (rulebook_rows)")
    rows = validate_rows(export["rulebook_rows"])
    statements = schema_statements(bc_db, load_pin(pin_path))
    return compare(rows, run_psql(psql, round_trip_sql(statements, rows)))


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--export", required=True, type=Path)
    parser.add_argument("--bc-db", required=True, type=Path, help="a bc-db checkout at the pinned commit")
    parser.add_argument("--psql", required=True, help="psql command and arguments for an empty scratch database")
    parser.add_argument("--pin", type=Path, default=PIN_PATH)
    args = parser.parse_args()
    try:
        command = shlex.split(args.psql)
        if not command:
            raise RoundTripError("empty psql command")
        issues, counts = round_trip(args.export, args.bc_db, command, args.pin)
    except (RoundTripError, RowsError, OSError, ValueError, UnicodeError) as exc:
        print(f"rulebook round trip could not run: {exc}", file=sys.stderr)
        return 2
    for issue in issues:
        print(issue)
    print(json.dumps({"equal": not issues, **counts}, sort_keys=True))
    return int(bool(issues))


if __name__ == "__main__":
    raise SystemExit(main())
