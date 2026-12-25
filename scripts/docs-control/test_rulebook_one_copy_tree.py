import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest

from rulebook_export import rule_fingerprints
from rulebook_fixture import export_with_rows


SCRIPT_DIR = Path(__file__).resolve().parent
UID = "RUL-abc123"
# A made-up sentence, never a rule's own words.
TEXT = "A planted example sentence stands in for the words of one rule in this test only."
WRAP = TEXT.replace(" stands ", "\nstands ").replace(" words ", "\nwords ").split("\n")
PLANTS = {
    "src/comment.ts": "".join(f"  // {line}\n" for line in WRAP),
    "src/block.ts": "/**\n" + "".join(f" * {line}\n" for line in WRAP) + " */\n",
    "db/note.sql": "".join(f"-- {line}\n" for line in WRAP),
    "ci/step.yml": "".join(f"# {line}\n" for line in WRAP),
    "data/record.json": json.dumps({"rule": TEXT.replace(" stands ", "\nstands ")}),
    "data/compact.json": '{"rule":"' + TEXT + '"}',
    "src/string.ts": f"const note = ['{TEXT}'];\n",
    "web/page.html": f"<p>{TEXT}</p>\n",
    "plain.txt": TEXT + "\n",
    "page.md": "> " + "\n> ".join(WRAP) + "\n",
}


class OneCopyTreeTest(unittest.TestCase):
    def setUp(self):
        self.temporary = tempfile.TemporaryDirectory()
        self.addCleanup(self.temporary.cleanup)
        base = Path(self.temporary.name)
        self.repo = base / "repo"
        self.repo.mkdir()
        rules = self.repo / "docs" / "governance" / "rules"
        rules.mkdir(parents=True)
        export = export_with_rows([{
            "uid": UID, "code": "RL-01", "status": "in_force", "title": "Example",
            "content_sha256": "a" * 64, "rule": TEXT,
        }], manifest={})
        self.export = rules / "rulebook-export.json"
        self.export.write_text(json.dumps(export), encoding="utf-8")
        self.prints = base / "prints.json"
        self.prints.write_text(json.dumps(
            {"fingerprint_version": 1, "rules": rule_fingerprints({UID: TEXT})},
        ), encoding="utf-8")
        subprocess.run(["git", "init", "-q", str(self.repo)], check=True)
        self.add("src/clean.ts", f"// follows {UID}\n")

    def add(self, name, body):
        path = self.repo / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(body if isinstance(body, bytes) else body.encode("utf-8"))
        subprocess.run(["git", "-C", str(self.repo), "add", "-f", name], check=True)

    def run_check(self, export=None, extra=()):
        return subprocess.run(
            [sys.executable, str(SCRIPT_DIR / "one_copy_tree.py"), "--root", str(self.repo),
             "--rulebook-export", str(export or self.export),
             "--rule-fingerprints", str(self.prints), *extra],
            capture_output=True, text=True, check=False,
        )

    def test_clean_tree_passes_and_the_export_itself_is_excepted(self):
        self.add("docs/governance/rules/rulebook-export.json", self.export.read_bytes())
        result = self.run_check()
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertIn("1 tracked text files scanned", result.stdout)

    def test_a_planted_copy_in_any_text_file_is_refused(self):
        for name, body in PLANTS.items():
            with self.subTest(name=name):
                self.add(name, body)
                result = self.run_check()
                self.assertEqual(result.returncode, 1, result.stdout + result.stderr)
                self.assertIn(f"{name} repeats full text of {UID}", result.stdout)
                subprocess.run(["git", "-C", str(self.repo), "rm", "-qf", name], check=True)

    def test_a_second_export_under_another_name_is_a_copy(self):
        self.add("copy-of-export.json", self.export.read_bytes())
        result = self.run_check()
        self.assertEqual(result.returncode, 1, result.stdout + result.stderr)
        self.assertIn("copy-of-export.json repeats", result.stdout)

    def test_the_export_path_is_excepted_only_when_it_is_the_export_used(self):
        elsewhere = Path(self.temporary.name) / "rulebook-export.json"
        shutil.copy2(self.export, elsewhere)
        self.add("docs/governance/rules/rulebook-export.json", self.export.read_bytes())
        self.assertEqual(self.run_check(export=elsewhere).returncode, 1)

    def test_a_binary_file_is_not_a_text_file(self):
        self.add("blob.bin", b"\0" + TEXT.encode("utf-8"))
        self.assertEqual(self.run_check().returncode, 0)

    def test_a_dated_record_is_left_out_only_where_the_config_names_it(self):
        record = "docs/MSG-Claude-gen-000000-01-example-2026-01-01.md"
        self.add(record, TEXT + "\n")
        named = ("--repo", "bc-external-audit")
        self.assertEqual(self.run_check().returncode, 1)
        result = self.run_check(extra=named)
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertIn("left out as dated records: docs/MSG-*-????-??-??.md", result.stdout)
        self.assertIn("1 record files left out", result.stdout)
        for outside in ("docs/NOTES.md", "docs/MSG-undated.md", "service/MSG-x-2026-01-01.md",
                        "docs/MSG-x/copy-2026-01-01.md"):
            with self.subTest(outside=outside):
                self.add(outside, TEXT + "\n")
                result = self.run_check(extra=named)
                self.assertEqual(result.returncode, 1, result.stdout + result.stderr)
                self.assertIn(f"{outside} repeats full text of {UID}", result.stdout)
                subprocess.run(["git", "-C", str(self.repo), "rm", "-qf", outside], check=True)

    def test_a_repository_the_config_does_not_name_is_refused(self):
        self.assertEqual(self.run_check(extra=("--repo", "bc-unknown")).returncode, 2)

    def test_nothing_to_scan_and_a_missing_source_both_fail(self):
        subprocess.run(["git", "-C", str(self.repo), "rm", "-qf", "src/clean.ts"], check=True)
        result = self.run_check()
        self.assertEqual(result.returncode, 2)
        self.assertIn("scans nothing", result.stderr)
        self.prints.unlink()
        result = self.run_check()
        self.assertEqual(result.returncode, 2)
        self.assertIn("fingerprints missing", result.stderr)


if __name__ == "__main__":
    unittest.main()
