import hashlib
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

from rulebook_export import ExportError, load_export, one_copy_issues, rule_citation_issues


SCRIPT_DIR = Path(__file__).resolve().parent
ADR = "ADR-000001.md"
RULE = {
    "uid": "RUL-abc123",
    "code": "RL-01",
    "status": "in_force",
    "title": "An example rule",
    "content_sha256": "a" * 64,
}


class RulebookExportTests(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.directory = Path(directory.name)
        self.path = self.directory / "export.json"

    def load_fixture(self, rules=None):
        if rules is None:
            rules = [RULE]
        fixture = {"manifest": {"count": len(rules)}, "rules": rules}
        self.path.write_text(json.dumps(fixture), encoding="utf-8")
        return load_export(self.path)

    def test_valid_export(self):
        self.assertEqual(self.load_fixture()["rules"], [RULE])

    def test_missing_export(self):
        with self.assertRaisesRegex(ExportError, "rulebook export missing"):
            load_export(self.path)

    def test_invalid_exports(self):
        examples = [
            ("", "empty"),
            ("{}", "nonempty rules list"),
            ('{"rules": []}', "nonempty rules list"),
            ('{"rules": [', "unparsable"),
            ('{"rules": [], "extra": NaN}', "unparsable"),
            ("[]", "expected a JSON object"),
            (json.dumps({"rules": [RULE, {**RULE, "uid": "RUL-ABC123", "code": "RL-02"}]}),
             "duplicate rule uid"),
            (json.dumps({"rules": [RULE, {**RULE, "uid": "RUL-abc124"}]}),
             "duplicate rule code"),
            (json.dumps({"rules": [{**RULE, "uid": "RUL-abc12g"}]}), "bad rule uid"),
            (json.dumps({"rules": [RULE], "manifest": {"count": 2}}), "manifest.count"),
        ]
        for field in RULE:
            examples.append((
                json.dumps({"rules": [{key: value for key, value in RULE.items() if key != field}]}),
                "needs nonempty string fields",
            ))
        for raw, message in examples:
            with self.subTest(raw=raw):
                self.path.write_text(raw, encoding="utf-8")
                with self.assertRaisesRegex(ExportError, message):
                    load_export(self.path)

    def test_unknown_citations_in_markdown_and_frontmatter(self):
        export = self.load_fixture()
        spellings = [
            ("RUL-ffffff", "RUL-ffffff"),
            ("RUL-FFFFFF", "RUL-FFFFFF"),
            ("`RUL-ffffff`", "RUL-ffffff"),
            ("| RUL-ffffff | A rule |", "RUL-ffffff"),
            ("[RUL-ffffff](./rules.md)", "RUL-ffffff"),
            ("---\nrules:\n  - RUL-ffffff\n---", "RUL-ffffff"),
            ("_RUL-ffffff_", "RUL-ffffff"),
        ]
        for spelling, uid in spellings:
            with self.subTest(spelling=spelling):
                self.assertEqual(rule_citation_issues({ADR: spelling}, export), [
                    f"ADR-000001 cites {uid} : not in the rulebook export",
                ])
        self.assertEqual(rule_citation_issues({ADR: "RUL-\nffffff"}, export), [])
        self.assertEqual(rule_citation_issues({ADR: "RUL-ABC123"}, export), [])

    def test_withdrawal_requires_same_line(self):
        export = self.load_fixture([{**RULE, "status": "withdrawn"}])
        self.assertEqual(rule_citation_issues({ADR: "withdrawn\nRUL-abc123"}, export), [
            "ADR-000001 cites RUL-abc123 : cites a withdrawn rule as in force",
        ])
        for word in ("Withdrawn", "superseded", "retired", "removed"):
            with self.subTest(word=word):
                self.assertEqual(rule_citation_issues({ADR: f"RUL-abc123 ({word})"}, export), [])

    def test_one_copy(self):
        rule = "Every platform rule must have one authoritative copy in the rulebook."
        texts = {RULE["uid"]: rule}
        quote = "“Every **platform** rule must have\n  one authoritative copy in the rulebook.”"
        self.assertEqual(one_copy_issues({ADR: quote}, texts), [
            "ADR-000001.md repeats full text of RUL-abc123",
        ])
        self.assertEqual(one_copy_issues({ADR: "x" * 59}, {RULE["uid"]: "x" * 59}), [])
        self.assertEqual(one_copy_issues({ADR: rule.replace("one", "a single")}, texts), [])

    def test_snapshot_cli_is_deterministic_and_text_free(self):
        snapshot = self.directory / "snapshot.json"
        locked = {
            **RULE,
            "rule": "Rule text stays in the rulebook.",
            "draft_state": "locked",
            "locked_version": {"version_number": 3, "rule_version_id": "version-id"},
            "enforcement": [{
                "location": "ci", "check_target": "audit", "proving_test": "test", "ordinal": 1,
            }],
        }
        withdrawn = {
            **locked, "uid": "RUL-abc124", "code": "RL-02", "draft_state": "withdrawn",
            "locked_version": None,
        }
        snapshot.write_text(json.dumps([withdrawn, {"draft_state": "agreed"}, locked]),
                            encoding="utf-8")
        command = [sys.executable, str(SCRIPT_DIR / "export_rulebook.py"),
                   "--from-snapshot", str(snapshot), "--out", str(self.path)]
        subprocess.run(command, check=True)
        first = self.path.read_bytes()
        subprocess.run(command, check=True)
        self.assertEqual(self.path.read_bytes(), first)
        export = load_export(self.path)
        self.assertEqual(first, (json.dumps(export, sort_keys=True, indent=2) + "\n").encode())
        self.assertEqual(export["manifest"]["count"], 2)
        digest_input = f"RUL-abc123:{RULE['content_sha256']}\nRUL-abc124:{RULE['content_sha256']}"
        self.assertEqual(export["manifest"]["set_sha256"], hashlib.sha256(digest_input.encode()).hexdigest())
        self.assertEqual(export["rules"], [
            {
                **RULE, "version_number": 3, "rule_version_id": "version-id",
                "enforcement": [{"location": "ci", "check_target": "audit", "proving_test": "test"}],
            },
            {
                **RULE, "uid": "RUL-abc124", "code": "RL-02", "status": "withdrawn",
                "version_number": None, "rule_version_id": None,
                "enforcement": [{"location": "ci", "check_target": "audit", "proving_test": "test"}],
            },
        ])


if __name__ == "__main__":
    unittest.main()
