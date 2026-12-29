#!/usr/bin/env python3
"""Unit tests for scripts/docs-control/foundation_facts.py (RL-61).

Each test builds an isolated copy of the snapshots, generator, frontmatter
audit script, generated reference files, and four locked Foundation chapters
inside a temporary directory, then invokes `foundation_facts.py check --root`
and asserts the exit code and failure reason.
"""
from __future__ import annotations

import json
import re
import shlex
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[2]
COPIED_FILES = (
    "scripts/docs-control/audit_frontmatter.py",
    "scripts/docs-control/foundation_facts.py",
    "docs/foundation/foundation-facts.md",
    "docs/reference/lifecycle-map.md",
    "docs/foundation/the-invariants.md",
    "docs/foundation/the-object-model.md",
    "docs/foundation/the-evaluation-boundaries.md",
    "docs/foundation/the-contract-grammar.md",
)
BEGIN_RE = re.compile(r"^<!-- BEGIN GENERATED foundation-facts id=([A-Za-z0-9._-]+) -->$")
END_RE = re.compile(r"^<!-- END GENERATED foundation-facts id=([A-Za-z0-9._-]+) -->$")


def copy_work_tree(dest: Path) -> None:
    """Copy the RL-61 inputs and generated reference files into dest."""
    shutil.copytree(
        REPO_ROOT / "docs-control" / "foundation-facts",
        dest / "docs-control" / "foundation-facts",
    )
    for rel in COPIED_FILES:
        src = REPO_ROOT / rel
        target = dest / rel
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(src, target)


def run_facts_cli(root: Path, command: str) -> subprocess.CompletedProcess[str]:
    """Run foundation_facts.py as a separate command against root."""
    script = root / "scripts" / "docs-control" / "foundation_facts.py"
    return subprocess.run(
        [sys.executable, str(script), command, "--root", str(root)],
        capture_output=True,
        text=True,
        check=False,
    )


def find_block_spans(lines: list[str]) -> list[tuple[str, int, int]]:
    """Return (section_id, first_body_index, end_marker_index) for each block."""
    spans: list[tuple[str, int, int]] = []
    open_id: str | None = None
    start_idx = -1
    for idx, line in enumerate(lines):
        bm = BEGIN_RE.match(line)
        if bm:
            open_id = bm.group(1)
            start_idx = idx + 1
            continue
        em = END_RE.match(line)
        if em and open_id == em.group(1):
            spans.append((open_id, start_idx, idx))
            open_id = None
    return spans


def flip_one_char(line: str) -> str:
    """Return a copy of line with one character altered."""
    if not line:
        return "X"
    replacement = "X" if line[0] != "X" else "Y"
    return replacement + line[1:]


class FoundationFactsTests(unittest.TestCase):
    """RL-61 acceptance and planted-breach tests."""

    def setUp(self) -> None:
        self._tmp = tempfile.TemporaryDirectory()
        self.root = Path(self._tmp.name)
        copy_work_tree(self.root)

    def tearDown(self) -> None:
        self._tmp.cleanup()

    def test_01_unchanged_copy_passes(self) -> None:
        res = run_facts_cli(self.root, "check")
        self.assertEqual(res.returncode, 0, msg=res.stdout + res.stderr)
        self.assertIn("foundation-facts: OK", res.stdout)

    def test_02_planted_breach_in_every_section_id(self) -> None:
        ff_path = self.root / "docs" / "foundation" / "foundation-facts.md"
        original_bytes = ff_path.read_bytes()
        lines = original_bytes.decode("utf-8").splitlines()
        spans = find_block_spans(lines)
        self.assertGreaterEqual(len(spans), 13)
        for sec_id, body_start, body_end in spans:
            with self.subTest(section_id=sec_id):
                self.assertLess(body_start, body_end)
                mutated = list(lines)
                mutated[body_start] = flip_one_char(mutated[body_start])
                ff_path.write_text("\n".join(mutated) + "\n", encoding="utf-8", newline="\n")
                bad = run_facts_cli(self.root, "check")
                self.assertEqual(bad.returncode, 1, msg=bad.stdout + bad.stderr)
                self.assertIn(f"drift id={sec_id}", bad.stdout)
                ff_path.write_bytes(original_bytes)
                restored = run_facts_cli(self.root, "check")
                self.assertEqual(restored.returncode, 0, msg=restored.stdout + restored.stderr)

    def test_03_edit_outside_blocks_fails_with_file_drift(self) -> None:
        ff_path = self.root / "docs" / "foundation" / "foundation-facts.md"
        text = ff_path.read_text(encoding="utf-8")
        self.assertIn("# Foundation facts (generated)\n", text)
        ff_path.write_text(
            text.replace("# Foundation facts (generated)\n", "# Foundation facts (generated) edited\n", 1),
            encoding="utf-8",
            newline="\n",
        )
        res = run_facts_cli(self.root, "check")
        self.assertEqual(res.returncode, 1, msg=res.stdout + res.stderr)
        self.assertIn("drift file=docs/foundation/foundation-facts.md", res.stdout)
        self.assertNotIn("drift id=", res.stdout)

    def test_04_edit_lifecycle_map_fails_with_file_drift(self) -> None:
        lm_path = self.root / "docs" / "reference" / "lifecycle-map.md"
        text = lm_path.read_text(encoding="utf-8")
        lm_path.write_text(text + "Hand edit.\n", encoding="utf-8", newline="\n")
        res = run_facts_cli(self.root, "check")
        self.assertEqual(res.returncode, 1, msg=res.stdout + res.stderr)
        self.assertIn("drift file=docs/reference/lifecycle-map.md", res.stdout)

    def test_05_stale_after_code_and_db_edge_addition(self) -> None:
        code_path = self.root / "docs-control" / "foundation-facts" / "code-facts.json"
        schema_path = self.root / "docs-control" / "foundation-facts" / "schema-facts.json"
        code = json.loads(code_path.read_text(encoding="utf-8"))
        code["contract_family_machine"]["edges"].append(
            {"from_state_code": "superseded", "to_state_code": "active"}
        )
        code_path.write_text(json.dumps(code, indent=2) + "\n", encoding="utf-8", newline="\n")

        schema = json.loads(schema_path.read_text(encoding="utf-8"))
        contract_edges = [
            e for e in schema["transition_edges"]
            if e["function_name"] == "fn_contract_version_transition_legal"
        ]
        schema["transition_edges"].append({
            "schema_name": "contract",
            "function_name": "fn_contract_version_transition_legal",
            "body_md5": contract_edges[0]["body_md5"],
            "edge_ordinal": len(contract_edges) + 1,
            "from_state_code": "superseded",
            "to_state_code": "active",
            "hard_closed_flag": False,
        })
        schema_path.write_text(json.dumps(schema, indent=2) + "\n", encoding="utf-8", newline="\n")

        pin_res = run_facts_cli(self.root, "pin")
        self.assertEqual(pin_res.returncode, 0, msg=pin_res.stdout + pin_res.stderr)
        res = run_facts_cli(self.root, "check")
        self.assertEqual(res.returncode, 1, msg=res.stdout + res.stderr)
        self.assertIn("drift id=contract.transitions", res.stdout)
        self.assertNotIn("code-db-disagree", res.stdout)

    def test_06_stale_after_schema_state_addition(self) -> None:
        schema_path = self.root / "docs-control" / "foundation-facts" / "schema-facts.json"
        code_path = self.root / "docs-control" / "foundation-facts" / "code-facts.json"
        schema = json.loads(schema_path.read_text(encoding="utf-8"))
        matched = False
        for row in schema["state_checks"]:
            if row["table_name"] == "canonical_contract_version":
                row["constraint_def"] = row["constraint_def"].replace(
                    "'superseded'::text])",
                    "'superseded'::text, 'handing_over'::text])",
                )
                matched = True
        self.assertTrue(matched)
        schema_path.write_text(json.dumps(schema, indent=2) + "\n", encoding="utf-8", newline="\n")

        code = json.loads(code_path.read_text(encoding="utf-8"))
        code["contract_family_machine"]["states"].append("handing_over")
        code_path.write_text(json.dumps(code, indent=2) + "\n", encoding="utf-8", newline="\n")

        pin_res = run_facts_cli(self.root, "pin")
        self.assertEqual(pin_res.returncode, 0, msg=pin_res.stdout + pin_res.stderr)
        res = run_facts_cli(self.root, "check")
        self.assertEqual(res.returncode, 1, msg=res.stdout + res.stderr)
        self.assertIn("drift id=contract.states", res.stdout)

    def test_07_snapshot_edited_without_repin_fails_pin(self) -> None:
        sql_path = self.root / "docs-control" / "foundation-facts" / "schema-facts.sql"
        sql_path.write_text(
            sql_path.read_text(encoding="utf-8") + "-- unpinned edit\n",
            encoding="utf-8",
            newline="\n",
        )
        res = run_facts_cli(self.root, "check")
        self.assertEqual(res.returncode, 1, msg=res.stdout + res.stderr)
        self.assertIn("pin:", res.stdout)

    def test_08_code_only_edge_fails_code_db_disagree(self) -> None:
        code_path = self.root / "docs-control" / "foundation-facts" / "code-facts.json"
        code = json.loads(code_path.read_text(encoding="utf-8"))
        code["contract_family_machine"]["edges"].append(
            {"from_state_code": "superseded", "to_state_code": "active"}
        )
        code_path.write_text(json.dumps(code, indent=2) + "\n", encoding="utf-8", newline="\n")
        pin_res = run_facts_cli(self.root, "pin")
        self.assertEqual(pin_res.returncode, 0, msg=pin_res.stdout + pin_res.stderr)
        res = run_facts_cli(self.root, "check")
        self.assertEqual(res.returncode, 1, msg=res.stdout + res.stderr)
        self.assertIn("code-db-disagree:", res.stdout)

    def test_09_new_state_column_table_fails_unlisted_family(self) -> None:
        schema_path = self.root / "docs-control" / "foundation-facts" / "schema-facts.json"
        schema = json.loads(schema_path.read_text(encoding="utf-8"))
        schema["state_columns"].append({
            "schema_name": "contract",
            "table_name": "unlisted_example_version",
            "column_name": "governance_state_code",
        })
        schema_path.write_text(json.dumps(schema, indent=2) + "\n", encoding="utf-8", newline="\n")
        pin_res = run_facts_cli(self.root, "pin")
        self.assertEqual(pin_res.returncode, 0, msg=pin_res.stdout + pin_res.stderr)
        res = run_facts_cli(self.root, "check")
        self.assertEqual(res.returncode, 1, msg=res.stdout + res.stderr)
        self.assertIn("unlisted-family: contract.unlisted_example_version", res.stdout)

    def test_10_added_adr_status_fails_adr_drift(self) -> None:
        fm_path = self.root / "scripts" / "docs-control" / "audit_frontmatter.py"
        text = fm_path.read_text(encoding="utf-8")
        needle = '"cancelled"})'
        self.assertIn(needle, text)
        fm_path.write_text(
            text.replace(needle, '"cancelled", "deferred"})', 1),
            encoding="utf-8",
            newline="\n",
        )
        res = run_facts_cli(self.root, "check")
        self.assertEqual(res.returncode, 1, msg=res.stdout + res.stderr)
        self.assertIn("drift id=adr.status-set", res.stdout)

    def test_11_added_object_inventory_row_fails_counts_drift(self) -> None:
        obj_path = self.root / "docs" / "foundation" / "the-object-model.md"
        text = obj_path.read_text(encoding="utf-8")
        anchor = "| Lineage Object (LO) |"
        idx = text.index(anchor)
        eol = text.index("\n", idx)
        updated = (
            text[: eol + 1]
            + "| Extra Object (XO) | Added test row | Admission | 1:1 |\n"
            + text[eol + 1 :]
        )
        obj_path.write_text(updated, encoding="utf-8", newline="\n")
        res = run_facts_cli(self.root, "check")
        self.assertEqual(res.returncode, 1, msg=res.stdout + res.stderr)
        self.assertIn("drift id=foundation.counts", res.stdout)

    def test_12_removed_end_marker_fails_marker(self) -> None:
        ff_path = self.root / "docs" / "foundation" / "foundation-facts.md"
        text = ff_path.read_text(encoding="utf-8")
        marker = "<!-- END GENERATED foundation-facts id=adr.status-set -->\n"
        self.assertIn(marker, text)
        ff_path.write_text(text.replace(marker, "", 1), encoding="utf-8", newline="\n")
        res = run_facts_cli(self.root, "check")
        self.assertEqual(res.returncode, 1, msg=res.stdout + res.stderr)
        self.assertIn("marker:", res.stdout)

    def test_14_contract_kind_added_in_the_schema_is_refused(self) -> None:
        schema_path = self.root / "docs-control" / "foundation-facts" / "schema-facts.json"
        schema = json.loads(schema_path.read_text(encoding="utf-8"))
        row = schema["contract_kind_checks"][0]
        row["kind_check_def"] = row["kind_check_def"].replace("'ai'::text", "'ai'::text, 'forecast'::text")
        schema_path.write_text(json.dumps(schema, indent=2) + "\n", encoding="utf-8", newline="\n")
        self.assertEqual(run_facts_cli(self.root, "pin").returncode, 0)
        res = run_facts_cli(self.root, "check")
        self.assertEqual(res.returncode, 1, msg=res.stdout + res.stderr)
        self.assertIn("kind-schema-disagree: family code 'forecast'", res.stdout)
        self.assertIn("drift id=contract.kinds", res.stdout)

    def test_13_removed_invariants_heading_exits_2(self) -> None:
        inv_path = self.root / "docs" / "foundation" / "the-invariants.md"
        text = inv_path.read_text(encoding="utf-8")
        heading = "## Invariant summary\n"
        self.assertIn(heading, text)
        inv_path.write_text(text.replace(heading, "", 1), encoding="utf-8", newline="\n")
        res = run_facts_cli(self.root, "check")
        self.assertEqual(res.returncode, 2, msg=res.stdout + res.stderr)
        self.assertIn("Invariant summary", res.stderr)


FAKE_PSQL = """import json, sys
rows = json.load(open(sys.argv[1], encoding="utf-8"))
sql = sys.stdin.read()
marks = {"contract_kind_checks": "AS kind_check_def", "contract_version_tables": "LIKE '%contract_version'",
         "state_checks": "AS constraint_def", "transition_edges": "edge_ordinal",
         "transition_triggers": "t.tgname", "state_columns": "pg_attribute"}
name = next(n for n, mark in marks.items() if mark in sql)
print(json.dumps(rows[name]))
"""


class HeldEntryTests(unittest.TestCase):
    def run_held(self, folder, text):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            facts = root / "docs-control" / "foundation-facts"
            facts.mkdir(parents=True)
            (facts / "config.json").write_text(json.dumps(
                {"not_applied_live": [{"migration": "0255_contract_canonical_mapping_parity.sql"}]}))
            if folder:
                closure = root / "bcdb" / "docs" / "dbcp" / folder
                closure.mkdir(parents=True)
                (closure / "window-closure.md").write_text(text)
            return subprocess.run(
                [sys.executable, str(REPO_ROOT / "scripts/docs-control/foundation_facts.py"), "check-held",
                 "--root", str(root), "--bc-db", str(root / "bcdb")], capture_output=True, text=True)

    def test_an_unrelated_closure_keeps_the_entry(self):
        self.assertEqual(self.run_held("0264-0268", "0264 to 0268 applied").returncode, 0)

    def test_a_closure_whose_range_covers_the_migration_is_refused(self):
        self.assertEqual(self.run_held("0249-0255", "window 1").returncode, 1)

    def test_the_window_1_folder_list_is_refused(self):
        self.assertEqual(self.run_held("0249-0254-0255", "window 1 applied").returncode, 1)

    def test_a_list_folder_without_the_number_keeps_the_entry(self):
        self.assertEqual(self.run_held("0249-0254-0256", "applied").returncode, 0)

    def test_a_closure_that_names_the_migration_is_refused(self):
        self.assertEqual(self.run_held("window-1", "| 244 | `0255_contract_canonical_mapping_parity` |").returncode, 1)

    def test_no_closure_record_at_all_is_a_source_error(self):
        self.assertEqual(self.run_held(None, "").returncode, 2)


class HeldLoopTests(unittest.TestCase):
    """The leave-out step of foundation_facts_zero.sh, run on its own lines (the rest needs a database)."""

    def run_loop(self, entry, files):
        script = (REPO_ROOT / "scripts/docs-control/foundation_facts_zero.sh").read_text()
        block = script[script.index("HELD=$("):script.index('done <<<"$HELD"') + len('done <<<"$HELD"')]
        with tempfile.TemporaryDirectory() as tmp:
            facts = Path(tmp, "docs-control", "foundation-facts")
            facts.mkdir(parents=True)
            (facts / "config.json").write_text(json.dumps({"not_applied_live": [entry]}))
            migrations = Path(tmp, "migrations")
            migrations.mkdir()
            for name in files:
                (migrations / name).write_text("")
            setup = f"set -euo pipefail; ROOT={shlex.quote(tmp)}; MIGRATIONS={shlex.quote(str(migrations))}; GITREF=0123456789\n"
            done = subprocess.run(["bash", "-c", setup + block], capture_output=True, text=True)
            return done.returncode, sorted(p.name for p in migrations.iterdir())

    def test_a_present_held_migration_is_left_out(self):
        self.assertEqual(self.run_loop({"migration": "0255_x.sql", "may_be_absent": True}, ["0255_x.sql", "0001_a.sql"]),
                         (0, ["0001_a.sql"]))

    def test_an_absent_may_be_absent_migration_is_passed_over(self):
        self.assertEqual(self.run_loop({"migration": "0255_x.sql", "may_be_absent": True}, ["0001_a.sql"]),
                         (0, ["0001_a.sql"]))

    def test_an_absent_migration_without_the_mark_is_refused(self):
        self.assertEqual(self.run_loop({"migration": "0117_x.sql"}, ["0001_a.sql"])[0], 2)


class VerifyHeadsTests(unittest.TestCase):
    """RL-61: the sources as they are now, without a new snapshot. The database is a stand-in that answers the four
    catalog reads; the workflow runs the same command against a schema built from zero."""

    def setUp(self) -> None:
        self._tmp = tempfile.TemporaryDirectory()
        base = Path(self._tmp.name)
        self.root = base / "docs-repo"
        self.core = base / "bc-core"
        copy_work_tree(self.root)
        facts = self.root / "docs-control" / "foundation-facts"
        self.rows = json.loads((facts / "schema-facts.json").read_text(encoding="utf-8"))
        self.code = json.loads((facts / "code-facts.json").read_text(encoding="utf-8"))
        self.fake = base / "fake_psql.py"
        self.fake.write_text(FAKE_PSQL, encoding="utf-8")
        self.answers = base / "rows.json"
        subprocess.run(["git", "init", "-q", str(self.core)], check=True)

    def tearDown(self) -> None:
        self._tmp.cleanup()

    def commit_machine(self, extra_edge: tuple[str, str] | None = None) -> None:
        machine = self.code["contract_family_machine"]
        edges = [(e["from_state_code"], e["to_state_code"]) for e in machine["edges"]]
        edges += [extra_edge] if extra_edge else []
        body = "".join(
            f"  {s}: [{', '.join(repr(t) for f, t in edges if f == s)}],\n" for s in machine["states"]
        )
        target = self.core / self.code["source_path"]
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(
            f"const governanceMachine = new StateMachine<GovernanceState>({{\n{body}}});\n", encoding="utf-8"
        )
        git = ["git", "-C", str(self.core), "-c", "user.name=t", "-c", "user.email=t@t", "-c", "core.hooksPath=/dev/null"]
        subprocess.run(git + ["add", "-A"], check=True)
        subprocess.run(git + ["commit", "-qm", "machine"], check=True)

    def verify(self) -> subprocess.CompletedProcess[str]:
        self.answers.write_text(json.dumps(self.rows), encoding="utf-8")
        script = self.root / "scripts" / "docs-control" / "foundation_facts.py"
        psql = " ".join(shlex.quote(str(p)) for p in (sys.executable, self.fake, self.answers))
        return subprocess.run(
            [sys.executable, str(script), "verify-heads", "--root", str(self.root),
             "--bc-core", str(self.core), "--psql", psql],
            capture_output=True, text=True, check=False,
        )

    def test_01_sources_equal_to_the_sections_pass(self) -> None:
        self.commit_machine()
        res = self.verify()
        self.assertEqual(res.returncode, 0, msg=res.stdout + res.stderr)
        self.assertIn("verify-heads: OK", res.stdout)

    def test_02_transition_added_in_code_is_refused(self) -> None:
        self.commit_machine(extra_edge=("superseded", "active"))
        res = self.verify()
        self.assertEqual(res.returncode, 1, msg=res.stdout + res.stderr)
        self.assertIn("drift id=contract.transitions", res.stdout)
        self.assertIn("superseded -> active only in bc-core", res.stdout)
        self.assertEqual(run_facts_cli(self.root, "check").returncode, 0)

    def test_03_state_added_by_a_migration_is_refused(self) -> None:
        self.commit_machine()
        row = next(r for r in self.rows["state_checks"] if r["table_name"] == "metric_contract_version")
        row["constraint_def"] = row["constraint_def"].replace("'draft'::text", "'draft'::text, 'withdrawn'::text")
        res = self.verify()
        self.assertEqual(res.returncode, 1, msg=res.stdout + res.stderr)
        self.assertIn("drift id=mcf.states", res.stdout)

    def test_04_transition_added_by_a_migration_is_refused(self) -> None:
        self.commit_machine()
        edge = next(r for r in self.rows["transition_edges"] if r["function_name"] == "fn_mcv_state_transition_check")
        self.rows["transition_edges"].append(
            dict(edge, edge_ordinal=99, from_state_code="superseded", to_state_code="active")
        )
        res = self.verify()
        self.assertEqual(res.returncode, 1, msg=res.stdout + res.stderr)
        self.assertIn("drift id=mcf.transitions", res.stdout)

    def test_05_new_state_table_is_refused(self) -> None:
        self.commit_machine()
        self.rows["state_columns"].append(
            {"schema_name": "contract", "table_name": "unlisted_example", "column_name": "lifecycle_state"}
        )
        res = self.verify()
        self.assertEqual(res.returncode, 1, msg=res.stdout + res.stderr)
        self.assertIn("unlisted-family: contract.unlisted_example", res.stdout)

    def test_06_a_source_that_cannot_be_read_exits_2(self) -> None:
        self.commit_machine()
        self.rows["transition_triggers"] = []
        res = self.verify()
        self.assertEqual(res.returncode, 2, msg=res.stdout + res.stderr)
        self.assertIn("transition_triggers", res.stderr)


if __name__ == "__main__":
    unittest.main()
