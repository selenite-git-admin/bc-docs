#!/usr/bin/env python3
"""Generate the rulebook export from a local snapshot produced by the platform reader.

Produce the snapshot with rulebook_snapshot.py, then pass it to --from-snapshot.
This script uses only local files.

The rules list and manifest name each rule's current version without its text. The
rulebook_rows key carries the stored rows of every rule version (rulebook_rows.py), texts,
authority hashes, digests and predecessor links included, copied as stored and never
recomputed, so a from-zero build can restore the rulebook and recompute each digest with
the platform routine (rulebook_round_trip.py).
The export is published, so it never carries rule_act.actor_sub: a fixed marker stands in
that column (rulebook_rows.ACTOR_SUB_MARKER).
"""
from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path

from rulebook_export import rule_fingerprints
from rulebook_rows import head_issues, validate_rows

STATUSES = {"locked": "in_force", "withdrawn": "withdrawn"}
ENFORCEMENT_FIELDS = ("location", "check_target", "proving_test")


def snapshot_rule_texts(snapshot: list[dict]) -> dict[str, str]:
    """Supply snapshot rule text to the optional one-copy check."""
    return {rule["uid"]: rule["rule"] for rule in snapshot}


def build_fingerprints(snapshot: dict) -> dict:
    """Build copy-detection fingerprints for locked and withdrawn snapshot rules."""
    kept = [row for row in snapshot_parts(snapshot)[0] if row["draft_state"] in STATUSES]
    return {
        "export_set_sha256": build_export(snapshot)["manifest"]["set_sha256"],
        "fingerprint_version": 1,
        "rules": rule_fingerprints(snapshot_rule_texts(kept)),
    }


def snapshot_parts(snapshot: object) -> tuple[list[dict], dict]:
    """Split a snapshot into its current rules and its stored rows."""
    if not isinstance(snapshot, dict) or set(snapshot) != {"rules", "rows"}:
        raise ValueError("expected a snapshot object with rules and rows "
                         "(re-read the platform with rulebook_snapshot.py)")
    if not isinstance(snapshot["rules"], list):
        raise ValueError("expected a JSON array of snapshot rules")
    return snapshot["rules"], validate_rows(snapshot["rows"])


def build_export(snapshot: dict) -> dict:
    snapshot_rules, rows = snapshot_parts(snapshot)
    rules = []
    for row in snapshot_rules:
        status = STATUSES.get(row["draft_state"])
        if status is None:
            continue
        version = row.get("locked_version") or {}
        rules.append({
            "uid": row["uid"],
            "code": row["code"],
            "version_number": version.get("version_number"),
            "rule_version_id": version.get("rule_version_id"),
            "status": status,
            "title": row["title"],
            "content_sha256": row["content_sha256"],
            "enforcement": [
                {field: item[field] for field in ENFORCEMENT_FIELDS}
                for item in row["enforcement"]
            ],
        })
    rules.sort(key=lambda rule: rule["code"])
    issues = head_issues(rules, rows)
    if issues:
        raise ValueError(issues[0])
    digest_lines = sorted(f"{rule['uid']}:{rule['content_sha256']}" for rule in rules)
    return {
        "export_version": 1,
        "manifest": {
            "count": len(rules),
            "set_sha256": hashlib.sha256("\n".join(digest_lines).encode("utf-8")).hexdigest(),
        },
        "rules": rules,
        "rulebook_rows": rows,
    }


def export_bytes(export: dict) -> bytes:
    return (json.dumps(export, sort_keys=True, indent=2) + "\n").encode("utf-8")


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--from-snapshot", required=True, type=Path)
    parser.add_argument("--out", required=True, type=Path)
    parser.add_argument("--fingerprints-out", type=Path)
    args = parser.parse_args()
    try:
        snapshot = json.loads(args.from_snapshot.read_text(encoding="utf-8"))
        export = build_export(snapshot)
        args.out.write_bytes(export_bytes(export))
        if args.fingerprints_out is not None:
            fingerprints = build_fingerprints(snapshot)
            args.fingerprints_out.write_bytes(
                (json.dumps(fingerprints, sort_keys=True, indent=2) + "\n").encode("utf-8")
            )
    except (OSError, ValueError, TypeError, KeyError) as exc:
        parser.exit(1, f"could not export rulebook: {exc}\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
