"""The export round-trips: restore its stored rows, recompute every digest, equal.

Runs against a real PostgreSQL. Set RULEBOOK_TEST_PSQL to a psql command reaching a
scratch server as a role that may create databases (without -d), and RULEBOOK_TEST_BC_DB
to a bc-db checkout at the commit pinned in docs-control/rulebook-schema-pin.json. Without
them the tests are skipped, unless RULEBOOK_TEST_REQUIRED=1, when they fail. The rulebook
here is synthetic (rulebook_fixture.py): invented rules, never platform rule text.
"""
import json
import os
from pathlib import Path
import secrets
import shlex
import subprocess
import sys
import tempfile
import unittest

from rulebook_fixture import TERM_ID, reader_rows
from rulebook_round_trip import load_pin, schema_statements
from rulebook_rows import TABLES
from scratch_guard import guard_sql, mark_sql

SCRIPT_DIR = Path(__file__).resolve().parent
PSQL = os.environ.get("RULEBOOK_TEST_PSQL", "")
BC_DB = os.environ.get("RULEBOOK_TEST_BC_DB", "")
REQUIRED = os.environ.get("RULEBOOK_TEST_REQUIRED") == "1"
HEADS = [
    {"uid": "RUL-0a0001", "code": "RL-901", "version_number": 3, "status": "in_force",
     "rule_version_id": "0b6a3c55-7e0d-4f3a-9a51-2f8e6c4d1a01", "content_sha256": "0" * 64},
    {"uid": "RUL-0a0002", "code": "RL-902", "version_number": 1, "status": "in_force",
     "rule_version_id": "0b6a3c55-7e0d-4f3a-9a51-2f8e6c4d1a02", "content_sha256": "0" * 64},
    {"uid": "RUL-0a0003", "code": "RL-903", "version_number": 2, "status": "withdrawn",
     "rule_version_id": "0b6a3c55-7e0d-4f3a-9a51-2f8e6c4d1a03", "content_sha256": "0" * 64},
]
# The digest of each version with the platform routine, in chain order (a successor hashes its
# predecessor's stored digest).
STAMP_DIGESTS = """DO $d$
DECLARE v record;
BEGIN
  FOR v IN SELECT rule_version_id FROM rulebook.rule_version ORDER BY version_number, rule_version_id LOOP
    UPDATE rulebook.rule_version SET content_sha256 = rulebook.fn_rule_version_digest(v.rule_version_id)
      WHERE rule_version_id = v.rule_version_id;
  END LOOP;
END
$d$;"""


@unittest.skipUnless((PSQL and BC_DB) or REQUIRED, "RULEBOOK_TEST_PSQL and RULEBOOK_TEST_BC_DB not set")
class RulebookRoundTripTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        if not (PSQL and BC_DB):
            raise AssertionError("RULEBOOK_TEST_REQUIRED=1 but RULEBOOK_TEST_PSQL or RULEBOOK_TEST_BC_DB is unset")
        cls.admin = shlex.split(PSQL)
        cls.statements = schema_statements(Path(BC_DB), load_pin())
        suffix = secrets.token_hex(4)
        cls.source_db, cls.target_db = f"rb_source_{suffix}", f"rb_target_{suffix}"
        for name in (cls.source_db, cls.target_db):
            cls.sql("postgres", f"CREATE DATABASE {name};")
            cls.sql("postgres", mark_sql(name))
        cls.directory = tempfile.TemporaryDirectory()
        cls.addClassCleanup(cls.directory.cleanup)
        cls.addClassCleanup(cls.drop_databases)
        cls.export_path = Path(cls.directory.name) / "export.json"
        cls.build_source()
        cls.write_export(cls.export_path)

    @classmethod
    def drop_databases(cls):
        for name in (cls.source_db, cls.target_db):
            cls.sql("postgres", f"DROP DATABASE IF EXISTS {name};")

    @classmethod
    def psql(cls, database):
        return [*cls.admin, "-d", database]

    @classmethod
    def sql(cls, database, text):
        result = subprocess.run([*cls.psql(database), "-X", "-At", "-v", "ON_ERROR_STOP=1"],
                                input=text.encode(), capture_output=True, timeout=120)
        if result.returncode != 0:
            raise AssertionError(result.stderr.decode())
        return result.stdout.decode()

    @classmethod
    def build_source(cls):
        rows = reader_rows(HEADS)
        inserts = [
            f"INSERT INTO rulebook.{table} SELECT * FROM jsonb_populate_recordset("
            f"NULL::rulebook.{table}, $j${json.dumps(rows['tables'][table])}$j$::jsonb);"
            for table in TABLES
        ]
        cls.sql(cls.source_db, "\n".join(
            ["BEGIN;", guard_sql(), "CREATE SCHEMA rulebook;", *[s + ";" for s in cls.statements], *inserts,
             STAMP_DIGESTS, "COMMIT;"]))

    @classmethod
    def write_export(cls, path):
        snapshot = Path(cls.directory.name) / "snapshot.json"
        subprocess.run([sys.executable, str(SCRIPT_DIR / "rulebook_snapshot.py"),
                        "--psql", shlex.join(cls.psql(cls.source_db)), "--out", str(snapshot)], check=True)
        register = Path(cls.directory.name) / "register.json"
        register.write_text('{"rules": [{"uid": "RUL-fff900", "code": "RL-900", "kind": "working", "title": "A working rule", "draft_state": "agreed"}]}', encoding="utf-8")
        subprocess.run([sys.executable, str(SCRIPT_DIR / "export_rulebook.py"), "--working-rules", str(register),
                        "--from-snapshot", str(snapshot), "--out", str(path)], check=True)

    def round_trip(self, export_path):
        return subprocess.run([sys.executable, str(SCRIPT_DIR / "rulebook_round_trip.py"),
                               "--export", str(export_path), "--bc-db", BC_DB,
                               "--psql", shlex.join(self.psql(self.target_db))],
                              capture_output=True, text=True, timeout=300)

    def planted(self, change):
        export = json.loads(self.export_path.read_text(encoding="utf-8"))
        change(export["rulebook_rows"]["tables"])
        path = Path(self.directory.name) / f"planted-{secrets.token_hex(4)}.json"
        path.write_text(json.dumps(export, sort_keys=True, indent=2) + "\n", encoding="utf-8")
        return self.round_trip(path)

    def test_export_round_trips_equal(self):
        result = self.round_trip(self.export_path)
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        counts = json.loads(result.stdout.strip().splitlines()[-1])
        self.assertEqual(counts, {
            "equal": True, "rule_act": 1, "rule": 3, "term": 1, "rule_version": 6,
            "rule_version_layer": 12, "rule_version_decision": 6, "rule_enforcement": 12,
            "rule_version_term": 1, "versions_recomputed": 6, "versions_equal": 6,
        })
        # The round trip is rolled back: the target holds no rulebook afterwards.
        self.assertEqual(self.sql(self.target_db, "SELECT to_regnamespace('rulebook') IS NULL;").strip(), "t")

    def test_export_is_deterministic_and_carries_rows_as_stored(self):
        again = Path(self.directory.name) / "again.json"
        self.write_export(again)
        self.assertEqual(again.read_bytes(), self.export_path.read_bytes())
        export = json.loads(self.export_path.read_text(encoding="utf-8"))
        tables = export["rulebook_rows"]["tables"]
        stored = self.sql(self.source_db, "SELECT string_agg(rule_version_id || ':' || content_sha256, ',' "
                                          "ORDER BY rule_version_id) FROM rulebook.rule_version;").strip()
        self.assertEqual(",".join(sorted(f"{row['rule_version_id']}:{row['content_sha256']}"
                                         for row in tables["rule_version"])), stored)
        authority = self.sql(self.source_db, "SELECT string_agg(authority_sha256, ',' ORDER BY rule_version_id) "
                                             "FROM rulebook.rule_version_decision;").strip()
        self.assertEqual(",".join(row["authority_sha256"] for row in tables["rule_version_decision"]), authority)
        self.assertEqual(tables["rule_version_term"][0]["term_id"], TERM_ID)

    def test_planted_rule_text_byte_is_detected(self):
        def change(tables):
            version = next(row for row in tables["rule_version"]
                           if row["version_number"] == 2 and row["supersedes_rule_version_id"])
            version["rule_text"] = "T" + version["rule_text"][1:]
            self.planted_id = version["rule_version_id"]
        result = self.planted(change)
        self.assertEqual(result.returncode, 1, result.stdout + result.stderr)
        self.assertIn(f"({self.planted_id}): recomputed digest", result.stdout)
        self.assertIn('"equal": false', result.stdout)

    def test_planted_authority_hash_is_detected(self):
        def change(tables):
            decision = tables["rule_version_decision"][0]
            decision["authority_sha256"] = "f" * 64
            self.planted_id = decision["rule_version_id"]
        result = self.planted(change)
        self.assertEqual(result.returncode, 1, result.stdout + result.stderr)
        self.assertIn(f"({self.planted_id}): recomputed digest", result.stdout)

    def test_planted_predecessor_digest_breaks_the_chain(self):
        def change(tables):
            versions = tables["rule_version"]
            first = next(row for row in versions if row["version_number"] == 1 and any(
                other["supersedes_rule_version_id"] == row["rule_version_id"] for other in versions))
            first["content_sha256"] = "e" * 64
        result = self.planted(change)
        self.assertEqual(result.returncode, 1, result.stdout + result.stderr)
        self.assertEqual(result.stdout.count("recomputed digest"), 2, result.stdout)

    def test_refuses_a_target_that_is_not_a_declared_scratch_database(self):
        # RL-67: a wrong name, and a right name without the marker, are each refused before the first write.
        unmarked, misnamed = f"rb_unmarked_{secrets.token_hex(4)}", f"plain_{secrets.token_hex(4)}"
        for name in (unmarked, misnamed):
            self.sql("postgres", f"CREATE DATABASE {name};")
            self.addCleanup(self.sql, "postgres", f"DROP DATABASE IF EXISTS {name};")
        self.sql("postgres", mark_sql(misnamed))
        for name in (unmarked, misnamed):
            result = subprocess.run([sys.executable, str(SCRIPT_DIR / "rulebook_round_trip.py"),
                                     "--export", str(self.export_path), "--bc-db", BC_DB,
                                     "--psql", shlex.join(self.psql(name))],
                                    capture_output=True, text=True, timeout=300)
            self.assertEqual(result.returncode, 2, result.stdout + result.stderr)
            self.assertIn("is not a declared scratch database", result.stderr)

    def test_refuses_a_database_that_holds_a_rulebook(self):
        result = subprocess.run([sys.executable, str(SCRIPT_DIR / "rulebook_round_trip.py"),
                                 "--export", str(self.export_path), "--bc-db", BC_DB,
                                 "--psql", shlex.join(self.psql(self.source_db))],
                                capture_output=True, text=True, timeout=300)
        self.assertEqual(result.returncode, 2, result.stdout + result.stderr)
        self.assertIn("could not run", result.stderr)

    def test_refuses_a_schema_file_that_is_not_pinned(self):
        pin = Path(self.directory.name) / "pin.json"
        body = load_pin()
        body["migrations"] = {name: "0" * 64 for name in body["migrations"]}
        pin.write_text(json.dumps(body), encoding="utf-8")
        result = subprocess.run([sys.executable, str(SCRIPT_DIR / "rulebook_round_trip.py"),
                                 "--export", str(self.export_path), "--bc-db", BC_DB, "--pin", str(pin),
                                 "--psql", shlex.join(self.psql(self.target_db))],
                                capture_output=True, text=True, timeout=300)
        self.assertEqual(result.returncode, 2, result.stdout + result.stderr)
        self.assertIn("is not the pinned file", result.stderr)


if __name__ == "__main__":
    unittest.main()
