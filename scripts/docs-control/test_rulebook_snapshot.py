import json
from pathlib import Path
import shlex
import subprocess
import sys
import tempfile
import unittest

from rulebook_export import load_export
from rulebook_fixture import ACT_ID, export_rows, reader_rows
from rulebook_rows import validate_rows


SCRIPT_DIR = Path(__file__).resolve().parent
RULE = {
    "uid": "RUL-abc123",
    "code": "RL-01",
    "draft_state": "locked",
    "title": "Règle de contrôle",
    "rule": "Line one\nLine two\u2028with a Unicode separator.",
    "content_sha256": "a" * 64,
    "locked_version": {
        "version_number": 3,
        "rule_version_id": "a634399f-3171-4d55-9f09-e40b6b7eeaa1",
    },
    "enforcement": [
        {"location": "ci", "check_target": "audit", "proving_test": ""},
        {"location": "database", "check_target": "require", "proving_test": "test_require"},
    ],
}
WITHDRAWN = {
    **RULE, "uid": "RUL-abc124", "code": "RL-02", "draft_state": "withdrawn",
    "enforcement": [],
    "locked_version": {
        "version_number": 2,
        "rule_version_id": "28a3456b-8ef0-4403-ae0b-b13087038c96",
    },
}
FAKE_READER = r"""
from pathlib import Path
import sys
import time

mode, response, reader_arg, *flags = sys.argv[1:]
assert reader_arg == "argument with spaces"
assert flags == ["-X", "-At", "-v", "ON_ERROR_STOP=1"], flags
sql = sys.stdin.read()
for fragment in (
    r"\set QUIET 1",
    r"\encoding UTF8",
    "BEGIN ISOLATION LEVEL REPEATABLE READ READ ONLY;",
    "WHEN 'in_force' THEN 'locked'",
    "WHEN 'withdrawn' THEN 'withdrawn'",
    "rulebook.fn_current_rule_version(r.rule_id)",
    "FROM rulebook.rule_enforcement e",
    "WHERE e.rule_version_id = v.rule_version_id",
    "ORDER BY e.enforcement_ordinal",
    "COALESCE(e.proving_test_ref, '')",
    "SELECT json_build_object('count', count(*)) FROM rulebook.rule;",
    "SET LOCAL TimeZone = 'UTC';",
    "FROM rulebook.rule_version x),",
    "jsonb_agg(to_jsonb(x)",
    "encode(sha256(convert_to(p.prosrc, 'UTF8')), 'hex')",
):
    assert fragment in sql, fragment
assert sql.rstrip().endswith("COMMIT;")
sys.stdout.buffer.write(Path(response).read_bytes())
sys.stdout.flush()
if mode != "ok":
    print("private reader detail", file=sys.stderr, flush=True)
    if mode == "timeout":
        time.sleep(60)
    sys.exit(7)
"""


def json_lines(*values):
    return "".join(json.dumps(value, ensure_ascii=False) + "\n" for value in values).encode()


def heads(*rules):
    return [{"uid": rule["uid"], "code": rule["code"], "content_sha256": rule["content_sha256"],
             "status": "withdrawn" if rule["draft_state"] == "withdrawn" else "in_force",
             **rule["locked_version"]} for rule in rules]


def reply(*rules, count=None, rows=None):
    """A reader reply: the current rules, the count line and the stored rows line."""
    if rows is None:
        rows = reader_rows(heads(*[rule for rule in rules if isinstance(rule, dict) and "locked_version" in rule
                                   and isinstance(rule["locked_version"], dict)
                                   and "rule_version_id" in rule["locked_version"]
                                   and "version_number" in rule["locked_version"]]))
    return json_lines(*rules, {"count": len(rules) if count is None else count}, rows)


class RulebookSnapshotTests(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.directory = Path(directory.name)
        self.reader = self.directory / "fake reader.py"
        self.reader.write_text(FAKE_READER, encoding="utf-8")
        self.response = self.directory / "reader-response"
        self.snapshot = self.directory / "snapshot.json"

    def run_snapshot(self, response, mode="ok"):
        self.response.write_bytes(response)
        reader_command = shlex.join([
            sys.executable, str(self.reader), mode, str(self.response), "argument with spaces",
        ])
        return subprocess.run([
            sys.executable, str(SCRIPT_DIR / "rulebook_snapshot.py"),
            "--psql", reader_command, "--out", str(self.snapshot),
        ], capture_output=True, timeout=45)

    def assert_failure(self, response, reason="invalid reader output", mode="ok"):
        before = set(self.directory.iterdir()) - {self.response}
        result = self.run_snapshot(response, mode)
        self.assertEqual(result.returncode, 1)
        self.assertEqual(result.stdout, b"")
        self.assertEqual(result.stderr, f"could not produce rulebook snapshot ({reason})\n".encode())
        self.assertEqual(set(self.directory.iterdir()) - {self.response}, before)

    def test_snapshot_and_export_round_trip(self):
        result = self.run_snapshot(reply(WITHDRAWN, RULE))
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(result.stderr, b"")
        self.assertEqual(result.stdout, b"")
        raw = self.snapshot.read_bytes()
        self.assertTrue(raw.endswith(b"\n"))
        self.assertIn(RULE["title"].encode(), raw)
        rows = validate_rows(export_rows(heads(WITHDRAWN, RULE)))
        self.assertEqual(json.loads(raw), {"rules": [RULE, WITHDRAWN], "rows": rows})

        export_path = self.directory / "export.json"
        register = self.directory / "register.json"
        register.write_text('{"rules": [{"uid": "RUL-fff900", "code": "RL-900", "kind": "working", "title": "A working rule", "draft_state": "agreed"}]}', encoding="utf-8")
        subprocess.run([
            sys.executable, str(SCRIPT_DIR / "export_rulebook.py"),
            "--from-snapshot", str(self.snapshot), "--out", str(export_path),
            "--working-rules", str(register),
        ], check=True)
        export = load_export(export_path)
        self.assertEqual(export["manifest"]["count"], 3)
        self.assertEqual(export["rulebook_rows"], rows)
        platform = [row for row in export["rules"] if "kind" not in row]
        for row, source, status in zip(platform, [RULE, WITHDRAWN], ["in_force", "withdrawn"], strict=True):
            self.assertEqual(row, {
                **{key: source[key] for key in ("uid", "code", "title", "content_sha256", "enforcement")},
                **source["locked_version"],
                "status": status,
            })

    def test_nonzero_exit_with_valid_stdout(self):
        self.assert_failure(reply(RULE), "reader failed", "fail")

    def test_timeout_with_valid_stdout(self):
        self.assert_failure(reply(RULE), "reader timed out", "timeout")

    def test_invalid_reader_output(self):
        valid = reply(RULE)
        rows_line = json_lines(reader_rows(heads(RULE)))
        cases = {
            "zero rules": json_lines({"count": 0}) + json_lines(reader_rows([])),
            "no output": b"",
            "wrong shape": json_lines([], {"count": 1}) + rows_line,
            "bad uid": reply({**RULE, "uid": "RUL-abc12g"}),
            "bad sha": reply({**RULE, "content_sha256": "z" * 64}),
            "duplicate uid": reply(RULE, {**WITHDRAWN, "uid": "RUL-ABC123"}),
            "duplicate code": reply(RULE, {**WITHDRAWN, "code": RULE["code"]}),
            "unknown status": reply({**RULE, "draft_state": "draft"}),
            "unmapped status": reply({**RULE, "draft_state": None}),
            "rule without a version": reply(RULE, count=2),
            "missing count": json_lines(RULE) + rows_line,
            "missing rows": json_lines(RULE, {"count": 1}),
            "wrong count type": json_lines(RULE, {"count": True}) + rows_line,
            "extra count field": json_lines(RULE, {"count": 1, "extra": 0}) + rows_line,
            "misplaced count": json_lines({"count": 1}, RULE, {"count": 2}) + rows_line,
            "unexpected leading line": b"BEGIN\n" + valid,
            "unexpected trailing line": valid + b"COMMIT\n",
            "extra blank line": valid + b"\n",
            "invalid UTF-8": b"\xff\n" + valid,
            "duplicate JSON field": json_lines(RULE) + b'{"count":1,"count":1}\n' + rows_line,
            "bad version number": reply({
                **RULE, "locked_version": {**RULE["locked_version"], "version_number": True},
            }),
            "bad version id": reply({
                **RULE, "locked_version": {**RULE["locked_version"], "rule_version_id": "bad"},
            }),
            "null proving test": reply({
                **RULE, "enforcement": [{**RULE["enforcement"][0], "proving_test": None}],
            }),
        }
        for name, fields, wrap in [
            ("rule", RULE, lambda row: row),
            ("version", RULE["locked_version"], lambda row: {**RULE, "locked_version": row}),
            ("enforcement", RULE["enforcement"][0], lambda row: {**RULE, "enforcement": [row]}),
        ]:
            for field in fields:
                incomplete = {key: value for key, value in fields.items() if key != field}
                cases[f"{name} missing {field}"] = reply(wrap(incomplete), rows=reader_rows(heads(RULE)))
            cases[f"{name} extra field"] = reply(wrap({**fields, "extra": 1}))
        for name, change in self.bad_rows().items():
            rows = reader_rows(heads(RULE))
            change(rows)
            cases[f"rows: {name}"] = reply(RULE, rows=rows)
        for case, response in cases.items():
            with self.subTest(case=case):
                self.assert_failure(response)

    @staticmethod
    def bad_rows():
        def table(name):
            return lambda rows: rows["tables"][name]
        version = lambda rows: rows["tables"]["rule_version"][-1]  # noqa: E731 - the head
        return {
            "not an object": lambda rows: rows.clear() or rows.update({"tables": []}),
            "extra key": lambda rows: rows.update({"extra": 1}),
            "a table missing": lambda rows: rows["tables"].pop("term"),
            "an extra column": lambda rows: version(rows).update({"extra_text": "x"}),
            "a missing column": lambda rows: version(rows).pop("title_text"),
            "a stored column the export does not carry": lambda rows: rows["columns"]["rule"].append("x"),
            "a value JSON cannot carry as stored": lambda rows: version(rows).update({"version_number": 3.0}),
            "a dangling act": lambda rows: table("rule_act")(rows).clear(),
            "an unreferenced act": lambda rows: table("rule_act")(rows).append(
                {**table("rule_act")(rows)[0], "rule_act_id": "00000000-0000-0000-0000-000000000000"}),
            "an unreferenced term": lambda rows: table("rule_version_term")(rows).clear(),
            "a dangling predecessor": lambda rows: version(rows).update(
                {"supersedes_rule_version_id": "00000000-0000-0000-0000-000000000000"}),
            "a duplicate row": lambda rows: table("rule_version_layer")(rows).append(
                dict(table("rule_version_layer")(rows)[0])),
            "the head digest differs": lambda rows: version(rows).update({"content_sha256": "b" * 64}),
            "a digest that is not sha256": lambda rows: table("rule_version")(rows)[0].update(
                {"content_sha256": "B" * 64}),
            "a routine hash missing": lambda rows: rows["digest_routines"].pop("fn_rule_version_body"),
            "an act no row needs, by id": lambda rows: table("rule")(rows)[0].update(
                {"rule_act_id": ACT_ID.upper()}),
        }

    def test_invalid_output_preserves_existing_snapshot(self):
        self.snapshot.write_bytes(b"existing snapshot\n")
        self.assert_failure(reply(RULE, count=2))
        self.assertEqual(self.snapshot.read_bytes(), b"existing snapshot\n")

    def test_failed_rename_cleans_up_temporary_file(self):
        self.snapshot.mkdir()
        self.assert_failure(reply(RULE), "write failed")
        self.assertTrue(self.snapshot.is_dir())


if __name__ == "__main__":
    unittest.main()
