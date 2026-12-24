#!/usr/bin/env python3
"""Assemble packages/rule-register/register.json, the content of @barecount/rule-register (RL-100).

Locked platform rules come from the published rulebook export. The gen- publisher accepts every uid of DevHub's rule
register, which also holds working rules and platform rules not in the export, so every DevHub uid, kind and state is
committed in packages/rule-register/devhub-rules.json, which `snapshot` rewrites from DevHub.
No rule text is written (RL-128).

  assemble_rules.py snapshot [--devhub URL]   refresh devhub-rules.json, then write register.json (local only)
  assemble_rules.py write                     write register.json
  assemble_rules.py check                     fail unless register.json is byte-equal to what `write` would write
"""
import argparse
import json
import re
import sys
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
UID = re.compile(r"^RUL-[0-9a-f]{6}$")


def paths(root):
    package = root / "packages" / "rule-register"
    return (root / "docs" / "governance" / "rules" / "rulebook-export.json",
            package / "devhub-rules.json", package / "register.json")


def encode(value):
    return json.dumps(value, indent=1, sort_keys=True) + "\n"


def entry(uid, kind, status, enforcement):
    if not isinstance(uid, str) or not UID.match(uid):
        raise ValueError(f"not a rule uid: {uid!r}")
    if not status:
        raise ValueError(f"{uid}: no status")
    return {"uid": uid, "kind": kind, "status": status, "enforcement": enforcement}


def assemble(export, devhub):
    platform = [entry(r["uid"], "platform", r["status"],
                      [{"location": e["location"], "check_target": e["check_target"]} for e in r["enforcement"]])
                for r in export["rules"]]
    if not platform or not devhub["rules"]:
        raise ValueError("an empty input: the export and the DevHub list must each name rules")
    known = {r["uid"] for r in platform}
    others = [entry(r["uid"], r["kind"], r["status"], []) for r in devhub["rules"] if r["uid"] not in known]
    rules = sorted(platform + others, key=lambda r: r["uid"])
    if len({r["uid"] for r in rules}) != len(rules):
        raise ValueError("a rule uid appears twice")
    return {"register_version": 1, "export_set_sha256": export["manifest"]["set_sha256"], "rules": rules}


def snapshot(url, devhub_path):
    with urllib.request.urlopen(f"{url}/api/rules", timeout=20) as response:
        rules = json.load(response)["rules"]
    listed = sorted(({"uid": r["uid"], "kind": r["kind"], "status": r["draft_state"]} for r in rules),
                    key=lambda r: r["uid"])
    devhub_path.write_text(encode({"rules": listed}), encoding="utf-8")


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("command", choices=["snapshot", "write", "check"])
    parser.add_argument("--devhub", default="http://127.0.0.1:4000")
    parser.add_argument("--root", type=Path, default=ROOT)
    args = parser.parse_args(argv)
    export_path, devhub_path, register_path = paths(args.root)
    if args.command == "snapshot":
        snapshot(args.devhub, devhub_path)
    try:
        text = encode(assemble(json.loads(export_path.read_text(encoding="utf-8")),
                               json.loads(devhub_path.read_text(encoding="utf-8"))))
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
