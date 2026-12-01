import json
from pathlib import Path
import shlex
import subprocess
import sys
import tempfile
import unittest

from rulebook_export import load_export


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
        result = self.run_snapshot(json_lines(WITHDRAWN, RULE, {"count": 2}))
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(result.stderr, b"")
        self.assertEqual(result.stdout, b"")
        raw = self.snapshot.read_bytes()
        self.assertTrue(raw.endswith(b"\n"))
        self.assertIn(RULE["title"].encode(), raw)
        self.assertEqual(json.loads(raw), [RULE, WITHDRAWN])

        export_path = self.directory / "export.json"
        subprocess.run([
            sys.executable, str(SCRIPT_DIR / "export_rulebook.py"),
            "--from-snapshot", str(self.snapshot), "--out", str(export_path),
        ], check=True)
        export = load_export(export_path)
        self.assertEqual(export["manifest"]["count"], 2)
        for row, source, status in zip(export["rules"], [RULE, WITHDRAWN], ["in_force", "withdrawn"]):
            self.assertEqual(row, {
                **{key: source[key] for key in ("uid", "code", "title", "content_sha256", "enforcement")},
                **source["locked_version"],
                "status": status,
            })

    def test_nonzero_exit_with_valid_stdout(self):
        self.assert_failure(json_lines(RULE, {"count": 1}), "reader failed", "fail")

    def test_timeout_with_valid_stdout(self):
        self.assert_failure(json_lines(RULE, {"count": 1}), "reader timed out", "timeout")

    def test_invalid_reader_output(self):
        valid = json_lines(RULE, {"count": 1})
        cases = {
            "zero rules": json_lines({"count": 0}),
            "no output": b"",
            "wrong shape": json_lines([], {"count": 1}),
            "bad uid": json_lines({**RULE, "uid": "RUL-abc12g"}, {"count": 1}),
            "bad sha": json_lines({**RULE, "content_sha256": "z" * 64}, {"count": 1}),
            "duplicate uid": json_lines(RULE, {**WITHDRAWN, "uid": "RUL-ABC123"}, {"count": 2}),
            "duplicate code": json_lines(RULE, {**WITHDRAWN, "code": RULE["code"]}, {"count": 2}),
            "unknown status": json_lines({**RULE, "draft_state": "draft"}, {"count": 1}),
            "unmapped status": json_lines({**RULE, "draft_state": None}, {"count": 1}),
            "rule without a version": json_lines(RULE, {"count": 2}),
            "missing count": json_lines(RULE),
            "wrong count type": json_lines(RULE, {"count": True}),
            "extra count field": json_lines(RULE, {"count": 1, "extra": 0}),
            "misplaced count": json_lines({"count": 1}, RULE, {"count": 2}),
            "unexpected leading line": b"BEGIN\n" + valid,
            "unexpected trailing line": valid + b"COMMIT\n",
            "extra blank line": valid + b"\n",
            "invalid UTF-8": b"\xff\n" + valid,
            "duplicate JSON field": json_lines(RULE) + b'{"count":1,"count":1}\n',
            "bad version number": json_lines({
                **RULE, "locked_version": {**RULE["locked_version"], "version_number": True},
            }, {"count": 1}),
            "bad version id": json_lines({
                **RULE, "locked_version": {**RULE["locked_version"], "rule_version_id": "bad"},
            }, {"count": 1}),
            "null proving test": json_lines({
                **RULE, "enforcement": [{**RULE["enforcement"][0], "proving_test": None}],
            }, {"count": 1}),
        }
        for name, fields, wrap in [
            ("rule", RULE, lambda row: row),
            ("version", RULE["locked_version"], lambda row: {**RULE, "locked_version": row}),
            ("enforcement", RULE["enforcement"][0], lambda row: {**RULE, "enforcement": [row]}),
        ]:
            for field in fields:
                incomplete = {key: value for key, value in fields.items() if key != field}
                cases[f"{name} missing {field}"] = json_lines(wrap(incomplete), {"count": 1})
            cases[f"{name} extra field"] = json_lines(wrap({**fields, "extra": 1}), {"count": 1})
        for case, response in cases.items():
            with self.subTest(case=case):
                self.assert_failure(response)

    def test_invalid_output_preserves_existing_snapshot(self):
        self.snapshot.write_bytes(b"existing snapshot\n")
        self.assert_failure(json_lines(RULE, {"count": 2}))
        self.assertEqual(self.snapshot.read_bytes(), b"existing snapshot\n")

    def test_failed_rename_cleans_up_temporary_file(self):
        self.snapshot.mkdir()
        self.assert_failure(json_lines(RULE, {"count": 1}), "write failed")
        self.assertTrue(self.snapshot.is_dir())


if __name__ == "__main__":
    unittest.main()
