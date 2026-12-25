import hashlib
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest

from rulebook_fixture import export_rows, export_with_rows
from export_rulebook import with_working_rules
from rulebook_export import (
    ExportError,
    adr_rule_issues,
    fingerprint_copy_issues,
    load_export,
    load_fingerprints,
    one_copy_issues,
    rule_citation_issues,
    rule_code_uid_issues,
    rule_fingerprints,
)
from rulebook_rows import validate_rows


SCRIPT_DIR = Path(__file__).resolve().parent
ADR = "ADR-000001.md"
V1 = "28a3456b-8ef0-4403-ae0b-b13087038c96"
V3 = "a634399f-3171-4d55-9f09-e40b6b7eeaa1"
V5 = "5b2f8c0e-41d7-4c3a-8e6f-2d9a7b1c0e43"
RULE = {
    "uid": "RUL-abc123",
    "code": "RL-01",
    "status": "in_force",
    "title": "An example rule",
    "content_sha256": "a" * 64,
}


REGISTER = {"rules": [
    {"uid": "RUL-fff001", "code": "RL-64", "kind": "working", "title": "A working rule", "draft_state": "agreed"},
    {"uid": "RUL-fff002", "code": "RL-65", "kind": "working", "title": "A merged one", "draft_state": "withdrawn"},
    {"uid": "RUL-abc123", "code": "RL-01", "kind": "platform", "title": "Mirrored", "draft_state": "locked"},
]}


def working_file(directory, register=REGISTER):
    path = Path(directory) / "register.json"
    path.write_text(json.dumps(register), encoding="utf-8")
    return ["--working-rules", str(path)]


def snapshot_rows(*rules):
    """Synthetic stored rows for the current versions of the given snapshot rules."""
    return export_rows([{
        "uid": rule["uid"], "code": rule["code"], "content_sha256": rule["content_sha256"],
        "status": "withdrawn" if rule.get("draft_state") == "withdrawn" else "in_force",
        **rule["locked_version"],
    } for rule in rules])


from rulebook_rows import ROWS_SQL, TABLES


class RulebookExportTests(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.directory = Path(directory.name)
        self.path = self.directory / "export.json"

    def load_fixture(self, rules=None):
        if rules is None:
            rules = [RULE]
        fixture = export_with_rows(rules)
        self.path.write_text(json.dumps(fixture), encoding="utf-8")
        return load_export(self.path)

    def test_valid_export(self):
        rules = self.load_fixture()["rules"]
        self.assertEqual([{key: rule[key] for key in RULE} for rule in rules], [RULE])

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
            (json.dumps({"rules": [RULE], "manifest": {"count": 1}}), "rulebook_rows: missing"),
            (json.dumps({**export_with_rows([RULE]), "rulebook_rows": {}}), "rulebook_rows: expected format"),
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

    def test_snapshot_cli_is_deterministic_and_rules_list_text_free(self):
        snapshot = self.directory / "snapshot.json"
        locked = {
            **RULE,
            "rule": "Rule text stays in the rulebook.",
            "draft_state": "locked",
            "locked_version": {"version_number": 3, "rule_version_id": V3},
            "enforcement": [{
                "location": "ci", "check_target": "audit", "proving_test": "test", "ordinal": 1,
            }],
        }
        withdrawn = {
            **locked, "uid": "RUL-abc124", "code": "RL-02", "draft_state": "withdrawn",
            "locked_version": {"version_number": 1, "rule_version_id": V1},
        }
        rows = snapshot_rows(locked, withdrawn)
        snapshot.write_text(json.dumps({"rules": [withdrawn, {"draft_state": "agreed"}, locked],
                                        "rows": rows}), encoding="utf-8")
        command = [sys.executable, str(SCRIPT_DIR / "export_rulebook.py"),
                   "--from-snapshot", str(snapshot), "--out", str(self.path), *working_file(self.directory)]
        subprocess.run(command, check=True)
        first = self.path.read_bytes()
        subprocess.run(command, check=True)
        self.assertEqual(self.path.read_bytes(), first)
        export = load_export(self.path)
        self.assertEqual(first, (json.dumps(export, sort_keys=True, indent=2) + "\n").encode())
        self.assertEqual(export["manifest"]["count"], 4)
        digest_input = f"RUL-abc123:{RULE['content_sha256']}\nRUL-abc124:{RULE['content_sha256']}"
        self.assertEqual(export["manifest"]["set_sha256"], hashlib.sha256(digest_input.encode()).hexdigest())
        self.assertEqual([rule for rule in export["rules"] if "kind" in rule], [
            {"uid": "RUL-fff001", "code": "RL-64", "kind": "working", "title": "A working rule", "status": "working"},
            {"uid": "RUL-fff002", "code": "RL-65", "kind": "working", "title": "A merged one", "status": "withdrawn"},
        ])
        self.assertEqual([rule for rule in export["rules"] if "kind" not in rule], [
            {
                **RULE, "version_number": 3, "rule_version_id": V3,
                "enforcement": [{"location": "ci", "check_target": "audit", "proving_test": "test"}],
            },
            {
                **RULE, "uid": "RUL-abc124", "code": "RL-02", "status": "withdrawn",
                "version_number": 1, "rule_version_id": V1,
                "enforcement": [{"location": "ci", "check_target": "audit", "proving_test": "test"}],
            },
        ])
        # The rules list names versions without their text; the stored rows carry every version as stored.
        self.assertNotIn("Rule text stays", json.dumps(export["rules"]))
        self.assertEqual(export["rulebook_rows"], validate_rows(rows))
        self.assertEqual(len(export["rulebook_rows"]["tables"]["rule_version"]), 4)

    def test_export_refuses_a_snapshot_without_stored_rows(self):
        snapshot = self.directory / "snapshot.json"
        locked = {**RULE, "rule": "x", "draft_state": "locked", "enforcement": [],
                  "locked_version": {"version_number": 3, "rule_version_id": V3}}
        rows = snapshot_rows(locked)
        stale = dict(rows)
        stale["tables"] = {**rows["tables"], "rule_version": rows["tables"]["rule_version"][:-1]}
        for body in ([locked], {"rules": [locked]}, {"rules": [locked], "rows": stale},
                     {"rules": [{**locked, "content_sha256": "c" * 64}], "rows": rows}):
            with self.subTest(body=str(body)[:60]):
                snapshot.write_text(json.dumps(body), encoding="utf-8")
                result = subprocess.run([sys.executable, str(SCRIPT_DIR / "export_rulebook.py"),
                                         "--from-snapshot", str(snapshot), "--out", str(self.path),
                                         *working_file(self.directory)],
                                        capture_output=True, text=True)
                self.assertEqual(result.returncode, 1, result.stderr)
                self.assertIn("could not export rulebook", result.stderr)
                self.assertFalse(self.path.exists())

    def test_load_export_validates_stored_rows(self):
        head = {**RULE, "version_number": 2, "rule_version_id": V3, "enforcement": []}
        rows = snapshot_rows({**RULE, "locked_version": {"version_number": 2, "rule_version_id": V3}})
        good = {"manifest": {"count": 1}, "rules": [head], "rulebook_rows": rows}
        self.path.write_text(json.dumps(good), encoding="utf-8")
        self.assertEqual(load_export(self.path)["rulebook_rows"], rows)
        broken = json.loads(json.dumps(good))
        broken["rulebook_rows"]["tables"]["rule"].clear()
        moved = json.loads(json.dumps(good))
        moved["rules"][0]["content_sha256"] = "d" * 64
        named = json.loads(json.dumps(good))
        named["rulebook_rows"]["tables"]["rule_act"][0]["actor_sub"] = "synthetic-account-identifier"
        for export, message in ((broken, "references a rule row"), (moved, "exported head"),
                                (named, "carries only its marker")):
            with self.subTest(message=message):
                self.path.write_text(json.dumps(export), encoding="utf-8")
                with self.assertRaisesRegex(ExportError, f"rulebook_rows: .*{message}"):
                    load_export(self.path)

    def test_no_table_publishes_who_created_a_row(self):
        head = {**RULE, "version_number": 2, "rule_version_id": V3, "enforcement": []}
        rows = snapshot_rows({**RULE, "locked_version": {"version_number": 2, "rule_version_id": V3}})
        for table, stored in rows["tables"].items():
            if not stored:
                continue
            export = json.loads(json.dumps({"manifest": {"count": 1}, "rules": [head], "rulebook_rows": rows}))
            export["rulebook_rows"]["tables"][table][0]["created_by_name"] = "person@example.com"
            with self.subTest(table=table):
                self.path.write_text(json.dumps(export), encoding="utf-8")
                with self.assertRaisesRegex(ExportError, "created_by_name is an account identifier"):
                    load_export(self.path)

    def test_the_reader_masks_the_creator_of_every_table(self):
        self.assertEqual(ROWS_SQL.count("'created_by_name', 'creator-removed'"), len(TABLES))

    def test_fingerprint_copy_matches_one_copy(self):
        rule = "Every platform rule must have one authoritative copy in the rulebook."
        texts = {
            RULE["uid"]: rule,
            "RUL-000001": "Too short to fingerprint even with five words.",
            "RUL-000002": f"{'a' * 20} {'b' * 20} {'c' * 20}",
        }
        fps = rule_fingerprints(texts)
        self.assertEqual(list(fps.keys()), [RULE["uid"]])
        self.assertEqual(fps[RULE["uid"]]["words"], 11)
        self.assertEqual(rule_fingerprints({RULE["uid"]: "x" * 59}), {})

        quote = "“Every **platform** rule must have\n  one authoritative copy in the rulebook.”"
        repeated = f"{quote}\n\n{quote}"
        edited = rule.replace("one", "a single")
        for sample in (quote, repeated, edited):
            with self.subTest(sample=sample[:24]):
                self.assertEqual(
                    fingerprint_copy_issues({ADR: sample}, fps),
                    one_copy_issues({ADR: sample}, {RULE["uid"]: rule}),
                )
        self.assertEqual(
            fingerprint_copy_issues({ADR: quote}, {"fingerprint_version": 1, "rules": fps}),
            ["ADR-000001.md repeats full text of RUL-abc123"],
        )

    def test_rule_code_without_uid(self):
        rule10 = {**RULE, "uid": "RUL-def456", "code": "RL-010"}
        export = self.load_fixture([RULE, rule10])
        self.assertEqual(
            rule_code_uid_issues({ADR: "Follow RL-01 strictly (see RL-01)."}, export),
            ["ADR-000001 names RL-01 without its uid RUL-abc123"],
        )
        self.assertEqual(
            rule_code_uid_issues({ADR: "Follow RL-01 (RUL-abc123)."}, export), [],
        )
        self.assertEqual(
            rule_code_uid_issues({ADR: "Follow RL-01 (RUL-ABC123)."}, export), [],
        )
        self.assertEqual(
            rule_code_uid_issues({ADR: "Ignore RL-999 and FOO-RL-01 and RL-01a."}, export), [],
        )
        self.assertEqual(
            rule_code_uid_issues({ADR: "See RL-010 (RUL-def456)."}, export), [],
        )
        self.assertEqual(
            rule_code_uid_issues({ADR: "See RL-01 and RL-010 (RUL-def456)."}, export),
            ["ADR-000001 names RL-01 without its uid RUL-abc123"],
        )
        self.assertEqual(
            rule_code_uid_issues(
                {"ADR-000002.md": "RL-010", ADR: "RL-010 and RL-01"}, export,
            ),
            [
                "ADR-000001 names RL-01 without its uid RUL-abc123",
                "ADR-000001 names RL-010 without its uid RUL-def456",
                "ADR-000002 names RL-010 without its uid RUL-def456",
            ],
        )

    def working_export(self):
        fixture = export_with_rows([RULE])
        export = with_working_rules(fixture, REGISTER)
        self.path.write_text(json.dumps(export), encoding="utf-8")
        return load_export(self.path)

    def test_working_rule_uid_is_cited_and_its_bare_code_refused(self):
        export = self.working_export()
        self.assertEqual(adr_rule_issues({ADR: "RL-64 (RUL-fff001)."}, export), [])
        self.assertEqual(adr_rule_issues({ADR: "Follow RL-64."}, export),
                         ["ADR-000001 names RL-64 without its uid RUL-fff001"])
        self.assertEqual(adr_rule_issues({ADR: "RUL-fff002 applies."}, export),
                         ["ADR-000001 cites RUL-fff002 : cites a withdrawn rule as in force"])

    def test_a_span_names_every_code_in_it(self):
        rules = [{**RULE, "uid": f"RUL-00000{n}", "code": f"RL-0{n}"} for n in (1, 2, 3)]
        export = self.load_fixture(rules)
        for span in ("RL-01 to RL-03", "RL-01 through RL-03", "`RL-01`–`RL-03`", "RL-01..RL-03", "RL-01-RL-03"):
            self.assertEqual(
                rule_code_uid_issues({ADR: f"{span} (RUL-000001, RUL-000003)."}, export),
                ["ADR-000001 names RL-02 without its uid RUL-000002"], span)
        self.assertEqual(rule_code_uid_issues(
            {ADR: "RL-01 and RL-03 (RUL-000001, RUL-000003)."}, export), [])

    def test_working_entries_are_refused_when_malformed(self):
        good = with_working_rules(export_with_rows([RULE]), REGISTER)
        entry = next(rule for rule in good["rules"] if rule.get("kind") == "working")
        for field, value in (("title", ""), ("status", "in_force"), ("kind", "other"), ("uid", "RUL-abc123")):
            bad = {**good, "rules": [{**rule, field: value} if rule == entry else rule for rule in good["rules"]]}
            self.path.write_text(json.dumps(bad), encoding="utf-8")
            with self.assertRaises(ExportError, msg=field):
                load_export(self.path)
        for register in ({"rules": []}, {}, {"rules": [{**REGISTER["rules"][0], "uid": "RUL-abc123"}]},
                         {"rules": [{**REGISTER["rules"][0], "title": " "}]}):
            with self.assertRaises(ValueError):
                with_working_rules(export_with_rows([RULE]), register)

    def test_load_fingerprints_rejects_bad_inputs(self):
        export = self.load_fixture()
        fp_path = self.directory / "fingerprints.json"
        with self.assertRaisesRegex(ExportError, r"^rule fingerprints missing:"):
            load_fingerprints(fp_path, export)

        good_entry = {"words": 4, "sha256": "a" * 64, "head_sha256": "b" * 64}
        bad_cases = [
            ("", r"^rule fingerprints empty:"),
            ("   \n", r"^rule fingerprints empty:"),
            ("{", r"^rule fingerprints unparsable:"),
            ('{"fingerprint_version": 1, "rules": {}, "extra": NaN}',
             r"^rule fingerprints unparsable:"),
            ("[]", r"^rule fingerprints invalid:.*JSON object"),
            (json.dumps({"fingerprint_version": 2, "rules": {RULE["uid"]: good_entry}}),
             r"^rule fingerprints invalid:.*fingerprint_version"),
            (json.dumps({"fingerprint_version": True, "rules": {RULE["uid"]: good_entry}}),
             r"^rule fingerprints invalid:.*fingerprint_version"),
            (json.dumps({"fingerprint_version": 1, "rules": {}}),
             r"^rule fingerprints invalid:.*nonempty rules"),
            (json.dumps({"fingerprint_version": 1, "rules": {RULE["uid"]: "bad"}}),
             r"^rule fingerprints invalid:.*bad entry"),
            (json.dumps({"fingerprint_version": 1, "rules": {RULE["uid"]: {**good_entry, "words": 3}}}),
             r"^rule fingerprints invalid:.*bad words"),
            (json.dumps({"fingerprint_version": 1, "rules": {RULE["uid"]: {**good_entry, "words": True}}}),
             r"^rule fingerprints invalid:.*bad words"),
            (json.dumps({"fingerprint_version": 1, "rules": {RULE["uid"]: {**good_entry, "sha256": "a" * 63}}}),
             r"^rule fingerprints invalid:.*bad sha256"),
            (json.dumps({"fingerprint_version": 1, "rules": {RULE["uid"]: {**good_entry, "head_sha256": "z" * 64}}}),
             r"^rule fingerprints invalid:.*bad head_sha256"),
            (json.dumps({"fingerprint_version": 1, "rules": {"RUL-ffffff": good_entry}}),
             r"^rule fingerprints invalid:.*unknown rule uid"),
        ]
        for raw, pattern in bad_cases:
            with self.subTest(raw=raw):
                fp_path.write_text(raw, encoding="utf-8")
                with self.assertRaisesRegex(ExportError, pattern):
                    load_fingerprints(fp_path, export)

        fp_path.write_text(
            json.dumps({"fingerprint_version": 1, "rules": {"RUL-ABC123": good_entry}}),
            encoding="utf-8",
        )
        self.assertEqual(load_fingerprints(fp_path, export)["rules"], {"RUL-ABC123": good_entry})

    def test_snapshot_cli_fingerprints_out(self):
        snapshot = self.directory / "snapshot.json"
        text1 = "Every platform rule must have one authoritative copy in the rulebook."
        text2 = "Withdrawn rules remain archived in the rulebook and must be cited as withdrawn."
        locked = {
            **RULE, "rule": text1, "draft_state": "locked",
            "locked_version": {"version_number": 1, "rule_version_id": V1},
            "enforcement": [],
        }
        withdrawn = {
            **locked, "uid": "RUL-abc124", "code": "RL-02", "draft_state": "withdrawn",
            "rule": text2, "locked_version": {"version_number": 2, "rule_version_id": V3},
        }
        short_locked = {
            **locked, "uid": "RUL-abc125", "code": "RL-03", "rule": "Short text.",
            "locked_version": {"version_number": 1, "rule_version_id": V5},
        }
        agreed = {
            **locked, "uid": "RUL-abc126", "code": "RL-04", "draft_state": "agreed",
            "rule": "Agreed draft rules are not exported and must never appear in fingerprints.",
        }
        snapshot.write_text(json.dumps({"rules": [agreed, withdrawn, short_locked, locked],
                                        "rows": snapshot_rows(withdrawn, short_locked, locked)}),
                            encoding="utf-8")

        out_plain = self.directory / "export-plain.json"
        out_with_fp = self.directory / "export-with-fp.json"
        fp_first = self.directory / "fp1.json"
        fp_second = self.directory / "fp2.json"
        base_cmd = [sys.executable, str(SCRIPT_DIR / "export_rulebook.py"),
                    "--from-snapshot", str(snapshot), *working_file(self.directory)]
        subprocess.run(base_cmd + ["--out", str(out_plain)], check=True)
        subprocess.run(base_cmd + ["--out", str(out_with_fp), "--fingerprints-out", str(fp_first)],
                       check=True)
        subprocess.run(base_cmd + ["--out", str(out_with_fp), "--fingerprints-out", str(fp_second)],
                       check=True)

        self.assertEqual(out_plain.read_bytes(), out_with_fp.read_bytes())
        self.assertEqual(fp_first.read_bytes(), fp_second.read_bytes())
        export = load_export(out_with_fp)
        loaded_fp = load_fingerprints(fp_first, export)
        expected = rule_fingerprints({
            locked["uid"]: text1, withdrawn["uid"]: text2, short_locked["uid"]: "Short text.",
        })
        self.assertEqual(loaded_fp, {
            "export_set_sha256": export["manifest"]["set_sha256"],
            "fingerprint_version": 1, "rules": expected,
        })
        self.assertEqual(
            fp_first.read_bytes(),
            (json.dumps(loaded_fp, sort_keys=True, indent=2) + "\n").encode("utf-8"),
        )

    def test_fingerprints_made_for_another_export_are_refused(self):
        export = self.load_fixture()
        export["manifest"]["set_sha256"] = "a" * 64
        fp = self.directory / "fp.json"
        entry = rule_fingerprints({RULE["uid"]: "Every platform rule must have one authoritative copy in the rulebook."})
        body = {"fingerprint_version": 1, "rules": entry}
        fp.write_text(json.dumps({**body, "export_set_sha256": "a" * 64}), encoding="utf-8")
        self.assertEqual(load_fingerprints(fp, export)["rules"], entry)
        for stale in (None, "b" * 64):
            fp.write_text(json.dumps({**body, **({} if stale is None else {"export_set_sha256": stale})}),
                          encoding="utf-8")
            with self.assertRaisesRegex(ExportError, "different export"):
                load_fingerprints(fp, export)

    def test_adr_rule_issues_combines_checks(self):
        export = self.load_fixture()

        self.assertEqual(adr_rule_issues({ADR: "Follow RL-01 (RUL-abc123)."}, export), [])
        self.assertEqual(adr_rule_issues({ADR: "Cite RUL-ffffff and RL-01."}, export), [
            "ADR-000001 cites RUL-ffffff : not in the rulebook export",
            "ADR-000001 names RL-01 without its uid RUL-abc123",
        ])

    def _setup_audit_adrs_repo(self, rule_text: str):
        export = self.load_fixture()
        fps = {"fingerprint_version": 1, "rules": rule_fingerprints({RULE["uid"]: rule_text})}

        root = self.directory / "repo"
        scripts_dir = root / "scripts" / "docs-control"
        adrs_dir = root / "docs" / "governance" / "adrs"
        rules_dir = root / "docs" / "governance" / "rules"
        for folder in (scripts_dir, adrs_dir, rules_dir):
            folder.mkdir(parents=True)
        for name in ("audit_adrs.py", "rulebook_export.py", "rulebook_rows.py", "superseded_citations.py"):
            shutil.copy2(SCRIPT_DIR / name, scripts_dir / name)

        export_file = rules_dir / "rulebook-export.json"
        fp_file = rules_dir / "rulebook-copy-fingerprints.json"
        adr_file = adrs_dir / ADR
        export_file.write_text(json.dumps(export), encoding="utf-8")
        fp_file.write_text(json.dumps(fps), encoding="utf-8")

        subprocess.run(["git", "init", "-q", str(root)], check=True)
        cmd = [sys.executable, str(scripts_dir / "audit_adrs.py")]
        return root, adr_file, export_file, cmd

    def _run_audit_adrs(self, cmd: list[str], *extra_args: str) -> subprocess.CompletedProcess:
        return subprocess.run(cmd + list(extra_args), capture_output=True, text=True, check=False)

    def test_audit_adrs_end_to_end(self):
        rule_text = "Every platform rule must have one authoritative copy in the rulebook."
        root, adr_file, export_file, cmd = self._setup_audit_adrs_repo(rule_text)
        header = "---\nuid: DEC-000001\nstatus: accepted\ndate: 2026-01-01\n---\n"

        adr_file.write_text(header + "Cites RL-01 (RUL-abc123).\n", encoding="utf-8")
        res = self._run_audit_adrs(cmd)
        self.assertEqual(res.returncode, 2)
        self.assertIn("scans nothing", res.stderr)

        chapter = root / "docs" / "foundation" / "chapter.md"  # the RL-88 scan needs a chapter (RL-65)
        chapter.parent.mkdir()
        chapter.write_text("# Chapter\n", encoding="utf-8")
        subprocess.run(["git", "-C", str(root), "add", str(adr_file), str(chapter)], check=True)
        res = self._run_audit_adrs(cmd)
        self.assertEqual(res.returncode, 0, res.stdout + res.stderr)

        # A copy outside the ADR folder, as written and as a wrapped blockquote (RL-128).
        other = root / "notes" / "Elsewhere.MD"
        other.parent.mkdir()
        for body in (rule_text, "> " + rule_text.replace(" one ", "\n> one ")):
            with self.subTest(body=body):
                other.write_text(f"# Notes\n\n{body}\n", encoding="utf-8")
                subprocess.run(["git", "-C", str(root), "add", str(other)], check=True)
                res = self._run_audit_adrs(cmd)
                self.assertEqual(res.returncode, 1, res.stdout + res.stderr)
                self.assertIn("notes/Elsewhere.MD repeats full text of RUL-abc123", res.stdout)
        other.write_text("Cites the rule by RUL-abc123.\n", encoding="utf-8")

        adr_file.write_text(header + f"Mentions RL-01.\n\n{rule_text}\n", encoding="utf-8")
        res = self._run_audit_adrs(cmd)
        self.assertEqual(res.returncode, 1)
        self.assertIn("ADR-000001 names RL-01 without its uid RUL-abc123", res.stdout)
        self.assertIn("docs/governance/adrs/ADR-000001.md repeats full text of RUL-abc123", res.stdout)

        alt_fp = self.directory / "missing-fp.json"
        res = self._run_audit_adrs(cmd, "--rule-fingerprints", str(alt_fp))
        self.assertEqual(res.returncode, 1)
        self.assertIn("rule fingerprints missing:", res.stdout)
        self.assertIn("ADR-000001 names RL-01 without its uid RUL-abc123", res.stdout)

        export_file.unlink()
        res = self._run_audit_adrs(cmd)
        self.assertEqual(res.returncode, 1)
        self.assertIn("rulebook export missing:", res.stdout)
        self.assertNotIn("rule fingerprints missing:", res.stdout)


if __name__ == "__main__":
    unittest.main()
