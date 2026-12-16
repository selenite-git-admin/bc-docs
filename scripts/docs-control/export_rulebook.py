#!/usr/bin/env python3
"""Generate a text-free export from a local snapshot produced by the platform reader.

Produce the snapshot with rulebook_snapshot.py, then pass it to --from-snapshot.
This script uses only local files.
"""
from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path

from rulebook_export import rule_fingerprints

STATUSES = {"locked": "in_force", "withdrawn": "withdrawn"}
ENFORCEMENT_FIELDS = ("location", "check_target", "proving_test")


def snapshot_rule_texts(snapshot: list[dict]) -> dict[str, str]:
    """Supply snapshot rule text to the optional one-copy check."""
    return {rule["uid"]: rule["rule"] for rule in snapshot}


def build_fingerprints(snapshot: list[dict]) -> dict:
    """Build copy-detection fingerprints for locked and withdrawn snapshot rules."""
    kept = [row for row in snapshot if row["draft_state"] in STATUSES]
    return {
        "export_set_sha256": build_export(snapshot)["manifest"]["set_sha256"],
        "fingerprint_version": 1,
        "rules": rule_fingerprints(snapshot_rule_texts(kept)),
    }


def build_export(snapshot: list[dict]) -> dict:
    rules = []
    for row in snapshot:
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
    digest_lines = sorted(f"{rule['uid']}:{rule['content_sha256']}" for rule in rules)
    return {
        "export_version": 1,
        "manifest": {
            "count": len(rules),
            "set_sha256": hashlib.sha256("\n".join(digest_lines).encode("utf-8")).hexdigest(),
        },
        "rules": rules,
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--from-snapshot", required=True, type=Path)
    parser.add_argument("--out", required=True, type=Path)
    parser.add_argument("--fingerprints-out", type=Path)
    args = parser.parse_args()
    try:
        snapshot = json.loads(args.from_snapshot.read_text(encoding="utf-8"))
        if not isinstance(snapshot, list):
            raise ValueError("expected a JSON array of snapshot rules")
        export = build_export(snapshot)
        args.out.write_bytes((json.dumps(export, sort_keys=True, indent=2) + "\n").encode("utf-8"))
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
