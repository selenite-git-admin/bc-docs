"""RL-56 (RUL-78c5f2): no dry run of a docs-control script writes, and each runs with no write capability."""
from __future__ import annotations

import contextlib
import io
import os
import pathlib
import re
import sqlite3
import subprocess
import sys
import tempfile
import unittest
from unittest import mock

import docs_control_common as common
import import_approved
import sanitize_source_system_volatility as sanitize
import sweep_frontmatter

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parents[1]
MODE = re.compile(r"--dry[-_]run\b|\bDRY_?RUN\b|\bdry_run\b|\bdry run\b", re.IGNORECASE)


def snapshot(top: pathlib.Path) -> dict[str, bytes]:
    return {p.relative_to(top).as_posix(): p.read_bytes() if p.is_file() else b"<dir>" for p in top.rglob("*")}


def run_main(module, argv: list[str]) -> str:
    out = io.StringIO()
    with mock.patch.object(sys, "argv", [module.__name__, *argv]), contextlib.redirect_stdout(out):
        module.main()
    return out.getvalue()


def unguarded(files: dict[str, str]) -> list[str]:
    """Scripts that name a dry run and do not run it under dry_run(), or open the database writable."""
    return sorted(
        name for name, text in files.items()
        if MODE.search(text) and ("with dry_run(" not in text or "sqlite3.connect(" in text)
    )


class Rl56(unittest.TestCase):
    def setUp(self) -> None:
        held = tempfile.TemporaryDirectory()
        self.addCleanup(held.cleanup)
        self.top = pathlib.Path(held.name).resolve()

    def test_a_planted_write_is_refused(self) -> None:
        (self.top / "old").write_text("kept")
        plants = (
            lambda: (self.top / "new").write_text("x"),
            lambda: (self.top / "old").write_text("x"),
            lambda: (self.top / "sub").mkdir(),
            lambda: (self.top / "old").unlink(),
            lambda: os.replace(self.top / "old", self.top / "moved"),
            lambda: sqlite3.connect(self.top / "c.db"),
            lambda: subprocess.run(["git", "-C", str(self.top), "init"]),
        )
        for plant in plants:
            with self.assertRaises(common.DryRunWrite), common.dry_run(True):
                plant()
        self.assertEqual(snapshot(self.top), {"old": b"kept"})
        with common.dry_run(False):
            (self.top / "new").write_text("x")

    def test_the_control_database_opens_read_only(self) -> None:
        with sqlite3.connect(self.top / "c.db") as conn:
            conn.execute("CREATE TABLE t (x)")
        with common.dry_run(True), common.connect_db(self.top / "c.db") as conn:
            with self.assertRaises(sqlite3.OperationalError):
                conn.execute("INSERT INTO t VALUES (1)")

    def test_import_dry_run_writes_nothing(self) -> None:
        source = self.top / "v3"
        source.mkdir()
        (source / "a.md").write_text("a\n")
        with sqlite3.connect(self.top / "c.db") as conn:
            conn.executescript((ROOT / "docs-control" / "schema.sql").read_text(encoding="utf-8"))
        before = snapshot(self.top)
        row = {"abs_path": str(source / "a.md"), "target_path": "docs/a.md", "rel_path": "a.md",
               "decision_code": "migrate_current", "sha256": "x"}
        with mock.patch.multiple(import_approved, DB_PATH=self.top / "c.db", REPORT_PATH=self.top / "report.md",
                                 latest_run_id=lambda conn: 1, rows_for_import=lambda *a: [row],
                                 resolve_target=lambda t: self.top / t):
            out = run_main(import_approved, ["--dry-run", "--source", str(source)])
        self.assertIn("rows=1 results={'dry_run': 1}", out)
        self.assertEqual(snapshot(self.top), before)

    def test_file_sweep_dry_runs_write_nothing(self) -> None:
        docs = self.top / "docs"
        (docs / "governance").mkdir(parents=True)
        (docs / "governance" / "a.md").write_text("---\ntitle: a\n---\nbody\n")
        before = snapshot(self.top)
        with mock.patch.object(sweep_frontmatter, "DOCS", docs):
            self.assertIn("DRY RUN", run_main(sweep_frontmatter, []))
        with mock.patch.multiple(sanitize, ROOT=self.top, REPORT_PATH=self.top / "report.md",
                                 source_files=lambda: [docs / "governance" / "a.md"]):
            run_main(sanitize, [])
        self.assertEqual(snapshot(self.top), before)

    def test_every_script_with_a_dry_run_is_guarded(self) -> None:
        files = {p.name: p.read_text(encoding="utf-8") for p in HERE.glob("*.py")
                 if not p.name.startswith("test_") and p.name != "docs_control_common.py"}
        self.assertGreater(len(files), 30)
        self.assertGreaterEqual(len([n for n, t in files.items() if MODE.search(t)]), 9)
        self.assertEqual(unguarded(files), [])

    def test_an_unguarded_dry_run_is_refused(self) -> None:
        planted = {"a.py": 'ap.add_argument("--dry-run")', "b.py": "# dry run\nwith dry_run(x):\n    sqlite3.connect(DB)"}
        self.assertEqual(unguarded(planted), ["a.py", "b.py"])


if __name__ == "__main__":
    unittest.main()
