"""A small synthetic rulebook for the unit tests: invented rules, never platform rule text.

synthetic_rows(heads) builds the stored rows (rulebook_rows.py) for a list of current
versions: each rule gets versions 1..n chained by supersedes_rule_version_id, the last one
being the head it names. The digests of earlier versions are invented here; the unit tests
check shape and closure only. The database round trip (test_rulebook_round_trip.py)
computes real digests with the platform routine.
"""
from __future__ import annotations

import copy
import hashlib
import uuid

from rulebook_rows import ACTOR_SUB_MARKER, CREATOR_MARKER, DIGEST_ROUTINES, ROWS_FORMAT, TABLES

NAMESPACE = uuid.UUID("6f1d3c52-8b0e-4a7c-9d21-0c5e7a4b3f10")
STAMP = "2026-01-02T03:04:05.123456+00:00"
WRITER = CREATOR_MARKER
ACT_ID = str(uuid.uuid5(NAMESPACE, "act"))
TERM_ID = str(uuid.uuid5(NAMESPACE, "term"))


def _id(*parts: object) -> str:
    return str(uuid.uuid5(NAMESPACE, ":".join(str(part) for part in parts)))


def _sha(*parts: object) -> str:
    return hashlib.sha256(":".join(str(part) for part in parts).encode()).hexdigest()


def _act() -> dict:
    return {
        "rule_act_id": ACT_ID, "act_kind_code": "first_load", "request_key_text": "synthetic-load",
        "request_sha256": _sha("request"), "manifest_sha256": _sha("manifest"),
        "operator_grant_id": "2026-01-02T03-04-05-123Z-0a1b2c3d",
        "operator_grant_text_sha256": _sha("grant"), "actor_sub": ACTOR_SUB_MARKER,
        "actor_role_code": "operator", "created_at": STAMP, "created_by_name": WRITER,
    }


def _version(head: dict, rule_id: str, number: int, last: int) -> dict:
    uid = head["uid"]
    version_id = head["rule_version_id"] if number == last else _id(uid, number)
    return {
        "rule_version_id": version_id, "rule_id": rule_id, "version_number": number,
        "supersedes_rule_version_id": None if number == 1 else (_id(uid, number - 1)),
        "rule_act_id": ACT_ID,
        "rule_status_code": head.get("status", "in_force") if number == last else "in_force",
        "title_text": f"Synthetic title {uid} v{number}",
        "rule_text": f"Synthetic invented text of {uid}, version {number}.\nSecond line \u2028 end.",
        "technical_scope_text": "Synthetic scope.", "priority_code": "P2",
        "proof_requirement_text": None if number % 2 else "Synthetic proof.",
        "content_digest_algorithm_code": "rulebook-version-digest-v1",
        "content_sha256": head["content_sha256"] if number == last else _sha(uid, number),
        "created_at": STAMP, "created_by_name": WRITER,
    }


def _children(version_id: str) -> dict[str, list[dict]]:
    base = {"rule_version_id": version_id, "created_at": STAMP, "created_by_name": WRITER}
    return {
        "rule_version_layer": [{**base, "layer_code": "EVD"}, {**base, "layer_code": "CAN"}],
        "rule_version_decision": [{**base, "decision_ordinal": 1, "authority_ref_code": "DEC-0a0b0c",
                                   "decision_part_text": None, "authority_sha256": _sha(version_id)}],
        "rule_enforcement": [
            {**base, "enforcement_ordinal": 1, "location_code": "ci", "repository_code": "bc-docs",
             "check_target_text": "synthetic check", "proving_test_ref": "test_synthetic",
             "procedure_reason_text": None},
            {**base, "enforcement_ordinal": 2, "location_code": "procedure", "repository_code": None,
             "check_target_text": "synthetic procedure", "proving_test_ref": None,
             "procedure_reason_text": "A synthetic reason long enough to pass the platform check."},
        ],
    }


def reader_rows(heads: list[dict], term: bool = True) -> dict:
    """The rows as the platform reader writes them (no format key)."""
    tables: dict[str, list[dict]] = {name: [] for name in TABLES}
    tables["rule_act"].append(_act())
    for head in heads:
        rule_id = _id(head["uid"], "rule")
        tables["rule"].append({"rule_id": rule_id, "rule_uid": head["uid"], "rule_code": head["code"],
                               "rule_act_id": ACT_ID, "created_at": STAMP, "created_by_name": WRITER})
        last = head["version_number"]
        for number in range(1, last + 1):
            version = _version(head, rule_id, number, last)
            tables["rule_version"].append(version)
            for name, rows in _children(version["rule_version_id"]).items():
                tables[name].extend(rows)
    if term and heads:
        tables["term"].append({"term_id": TERM_ID, "term_uid": "TRM-0a0b0c", "term_name": "synthetic term",
                               "rule_act_id": ACT_ID, "created_at": STAMP, "created_by_name": WRITER,
                               "term_section_code": "platform"})
        tables["rule_version_term"].append({"rule_version_id": heads[0]["rule_version_id"],
                                            "term_id": TERM_ID, "created_at": STAMP,
                                            "created_by_name": WRITER})
    return {
        "columns": {name: list(spec["columns"]) for name, spec in TABLES.items()},
        "digest_routines": {name: _sha(name) for name in DIGEST_ROUTINES},
        "tables": tables,
    }


def export_rows(heads: list[dict], term: bool = True) -> dict:
    """The rows as the export carries them."""
    return {"format": ROWS_FORMAT, **copy.deepcopy(reader_rows(heads, term))}


def export_with_rows(rules: list[dict], manifest: dict | None = None) -> dict:
    """A test export of the given rules, each given a current version and its synthetic stored rows."""
    rules = [{"version_number": 1, "rule_version_id": _id(rule["uid"], "head"), **rule} for rule in rules]
    heads = [{"uid": rule["uid"], "code": rule["code"], "content_sha256": rule["content_sha256"],
              "status": rule.get("status", "in_force"), "version_number": rule["version_number"],
              "rule_version_id": rule["rule_version_id"]} for rule in rules]
    return {"manifest": {"count": len(rules)} if manifest is None else manifest, "rules": rules,
            "rulebook_rows": export_rows(heads)}
