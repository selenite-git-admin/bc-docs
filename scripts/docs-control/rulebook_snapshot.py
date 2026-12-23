#!/usr/bin/env python3
"""Read and validate a platform rulebook snapshot for export_rulebook.py.

The snapshot holds the current version of each rule (the export's rules list) and the
stored rows of every rule version (rulebook_rows.py), read in one read-only transaction.
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path
import re
import shlex
import subprocess
import tempfile

from rulebook_export import UID_RE, reject_json_constant
from rulebook_rows import ROWS_FORMAT, ROWS_SQL, head_issues, validate_rows

SQL = r"""\set QUIET 1
\encoding UTF8
BEGIN ISOLATION LEVEL REPEATABLE READ READ ONLY;
SET LOCAL TimeZone = 'UTC';

SELECT json_build_object(
    'uid', r.rule_uid,
    'code', r.rule_code,
    'draft_state', CASE v.rule_status_code
        WHEN 'in_force' THEN 'locked'
        WHEN 'withdrawn' THEN 'withdrawn'
    END,
    'title', v.title_text,
    'rule', v.rule_text,
    'content_sha256', v.content_sha256,
    'locked_version', json_build_object(
        'version_number', v.version_number,
        'rule_version_id', v.rule_version_id
    ),
    'enforcement', COALESCE((
        SELECT json_agg(json_build_object(
            'location', e.location_code,
            'check_target', e.check_target_text,
            'proving_test', COALESCE(e.proving_test_ref, '')
        ) ORDER BY e.enforcement_ordinal)
        FROM rulebook.rule_enforcement e
        WHERE e.rule_version_id = v.rule_version_id
    ), '[]'::json)
)
FROM rulebook.rule r
JOIN rulebook.rule_version v
    ON v.rule_version_id = rulebook.fn_current_rule_version(r.rule_id);

SELECT json_build_object('count', count(*)) FROM rulebook.rule;
""" + ROWS_SQL + """
COMMIT;
"""
TIMEOUT_SECONDS = 30
RULE_FIELDS = {"uid", "code", "draft_state", "title", "rule", "content_sha256",
               "locked_version", "enforcement"}
VERSION_FIELDS = {"version_number", "rule_version_id"}
ENFORCEMENT_FIELDS = {"location", "check_target", "proving_test"}
VERSION_ID_RE = re.compile(r"[0-9a-f]{8}(?:-[0-9a-f]{4}){3}-[0-9a-f]{12}")


def unique_fields(pairs: list[tuple]) -> dict:
    fields = dict(pairs)
    if len(fields) != len(pairs):
        raise ValueError("duplicate JSON field")
    return fields


def has_fields(value: object, fields: set[str]) -> bool:
    return isinstance(value, dict) and value.keys() == fields


def valid_rule(row: object) -> bool:
    if not has_fields(row, RULE_FIELDS):
        return False
    if not all(isinstance(row[field], str) and row[field].strip()
               for field in RULE_FIELDS - {"locked_version", "enforcement", "rule"}):
        return False
    version = row["locked_version"]
    return (
        UID_RE.fullmatch(row["uid"]) is not None
        and re.fullmatch(r"[0-9a-f]{64}", row["content_sha256"]) is not None
        and row["draft_state"] in ("locked", "withdrawn")
        and isinstance(row["rule"], str) and row["rule"]
        and has_fields(version, VERSION_FIELDS)
        and type(version["version_number"]) is int
        and version["version_number"] >= 1
        and isinstance(version["rule_version_id"], str)
        and VERSION_ID_RE.fullmatch(version["rule_version_id"]) is not None
        and isinstance(row["enforcement"], list)
        and all(
            has_fields(item, ENFORCEMENT_FIELDS)
            and all(isinstance(item[field], str) for field in ENFORCEMENT_FIELDS)
            and item["location"] and item["check_target"]
            for item in row["enforcement"]
        )
    )


def parse_snapshot(output: bytes) -> dict:
    lines = output.decode("utf-8").removesuffix("\n").split("\n")
    *rules, total, rows = [
        json.loads(line, object_pairs_hook=unique_fields, parse_constant=reject_json_constant)
        for line in lines
    ]
    if (not has_fields(total, {"count"}) or type(total["count"]) is not int
            or total["count"] != len(rules) or not rules):
        raise ValueError("invalid rule count")
    uids = set()
    codes = set()
    for rule in rules:
        if not valid_rule(rule):
            raise ValueError("invalid rule")
        uid, code = rule["uid"].lower(), rule["code"]
        if uid in uids or code in codes:
            raise ValueError("duplicate rule")
        uids.add(uid)
        codes.add(code)
    if not isinstance(rows, dict):
        raise ValueError("invalid stored rows")
    rows = validate_rows({"format": ROWS_FORMAT, **rows})
    heads = [{"uid": rule["uid"], "content_sha256": rule["content_sha256"], **rule["locked_version"]}
             for rule in rules]
    if head_issues(heads, rows):
        raise ValueError("the current versions do not match the stored rows")
    return {"rules": sorted(rules, key=lambda rule: rule["code"]), "rows": rows}


def write_snapshot(path: Path, snapshot: dict) -> None:
    payload = (json.dumps(snapshot, ensure_ascii=False, indent=2) + "\n").encode("utf-8")
    temporary = tempfile.NamedTemporaryFile(dir=path.parent, delete=False)
    temporary_path = Path(temporary.name)
    try:
        with temporary:
            temporary.write(payload)
        temporary_path.replace(path)
    except OSError:
        temporary_path.unlink(missing_ok=True)
        raise


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--psql", required=True, help=(
        "command and arguments, e.g. docker exec -i <container> psql "
        "-U bc_rulebook_reader -d bc_platform_dev"
    ))
    parser.add_argument("--out", required=True, type=Path)
    args = parser.parse_args()
    try:
        command = shlex.split(args.psql)
        if not command:
            raise ValueError("empty command")
        result = subprocess.run(
            [*command, "-X", "-At", "-v", "ON_ERROR_STOP=1"],
            input=SQL.encode("utf-8"), capture_output=True, check=True,
            timeout=TIMEOUT_SECONDS,
        )
    except subprocess.TimeoutExpired:
        parser.exit(1, "could not produce rulebook snapshot (reader timed out)\n")
    except (OSError, ValueError, subprocess.CalledProcessError):
        parser.exit(1, "could not produce rulebook snapshot (reader failed)\n")

    try:
        snapshot = parse_snapshot(result.stdout)
        write_snapshot(args.out, snapshot)
    except (ValueError, RecursionError):
        parser.exit(1, "could not produce rulebook snapshot (invalid reader output)\n")
    except OSError:
        parser.exit(1, "could not produce rulebook snapshot (write failed)\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
