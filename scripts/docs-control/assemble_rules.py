#!/usr/bin/env python3
"""Assemble packages/rule-register/register.json, the content of @barecount/rule-register (RL-100).

The package is generated from the published rulebook export and nothing else (DEC-24e06e, decision 5): only its
in-force rules are in the register. A rule that the export does not hold is not in the package. No rule text is
written (RL-128).

  assemble_rules.py write    write register.json
  assemble_rules.py check    fail unless register.json is byte-equal to what `write` would write
"""
import argparse
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
UID = re.compile(r"^RUL-[0-9a-f]{6}$")


def paths(root):
    return (root / "docs" / "governance" / "rules" / "rulebook-export.json",
            root / "packages" / "rule-register" / "register.json")


def encode(value):
    return json.dumps(value, indent=1, sort_keys=True) + "\n"


def entry(rule):
    uid = rule["uid"]
    if not isinstance(uid, str) or not UID.match(uid):
        raise ValueError(f"not a rule uid: {uid!r}")
    enforcement = [{"location": e["location"], "check_target": e["check_target"]} for e in rule["enforcement"]]
    return {"uid": uid, "status": rule["status"], "enforcement": enforcement}


def assemble(export):
    rules = sorted((entry(r) for r in export["rules"] if r["status"] == "in_force"), key=lambda r: r["uid"])
    if not rules:
        raise ValueError("the export names no rule in force")
    if len({r["uid"] for r in rules}) != len(rules):
        raise ValueError("a rule uid appears twice")
    return {"register_version": 1, "export_set_sha256": export["manifest"]["set_sha256"], "rules": rules}


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("command", choices=["write", "check"])
    parser.add_argument("--root", type=Path, default=ROOT)
    args = parser.parse_args(argv)
    export_path, register_path = paths(args.root)
    try:
        text = encode(assemble(json.loads(export_path.read_text(encoding="utf-8"))))
    except (OSError, KeyError, TypeError, ValueError) as error:
        print(f"assemble_rules: {error}", file=sys.stderr)
        return 1
    if args.command != "check":
        register_path.write_text(text, encoding="utf-8")
    elif not register_path.is_file() or register_path.read_text(encoding="utf-8") != text:
        print("assemble_rules: register.json is stale or hand-edited; run assemble_rules.py write", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
