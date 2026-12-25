"""RL-67: each scratch tool of this repository checks its target (name pattern and scratch marker) before its first write.

A scratch tool makes a database, schema or container for temporary use, or writes into one it is handed, and leaves nothing
behind. Discovery: every tracked script or workflow outside docs/ that creates a database or container must be listed below,
so a new one fails here until it is classed. Not proven: a creation spelled none of these ways; dated records under docs/.
The refusal itself, against a real server, is in test_rulebook_round_trip.py.
"""
from pathlib import Path
import re
import subprocess
import unittest

from rulebook_rows import TABLES
from rulebook_round_trip import round_trip_sql

ROOT = Path(__file__).resolve().parents[2]
MAKES = re.compile(r"CREATE DATABASE\b|\bcreatedb\b|\binitdb\b|\bdocker +run\b")
SCRIPT = re.compile(r"\.(py|sh|zsh|mjs|cjs|js|ts|yml|yaml)$")
SELF = "scripts/docs-control/test_rl67_scratch_target.py"
# Each makes a database, and marks it before anything is written into it.
TOOLS = (".github/workflows/adr-hygiene.yml", "scripts/docs-control/test_rulebook_round_trip.py",
         "scripts/docs-control/foundation_facts_zero.sh")


def makers() -> list[str]:
    tracked = subprocess.run(["git", "ls-files", "-z"], cwd=ROOT, capture_output=True, check=True).stdout.decode()
    return sorted(name for name in tracked.split("\0")
                  if SCRIPT.search(name) and name != SELF and not name.startswith("docs/")
                  and MAKES.search((ROOT / name).read_text(encoding="utf-8")))


class ScratchTargetTests(unittest.TestCase):
    def test_every_maker_of_a_database_is_listed(self):
        self.assertEqual(makers(), sorted(TOOLS), "class each new one: a scratch tool gets the guard and goes in TOOLS")

    def test_the_round_trip_guards_its_target_before_the_first_write(self):
        sql = round_trip_sql(["CREATE TABLE rulebook.x (a int)"], {"tables": {table: [] for table in TABLES}})
        first_write = re.search(r"^(CREATE|INSERT|UPDATE|DELETE|ALTER|DROP|COMMENT)\b", sql, re.M)
        self.assertIsNotNone(first_write)
        before = sql[:first_write.start()]
        self.assertIn("RAISE EXCEPTION 'REFUSED:", before)
        self.assertIn("current_database() !~ '^rb_", before)
        self.assertIn("IS DISTINCT FROM 'bc-scratch-database'", before)

    def test_the_from_zero_build_guards_its_target_before_the_first_write(self):
        script = (ROOT / TOOLS[2]).read_text(encoding="utf-8")
        claim, create = script.index('scratch_claim "$NAME"'), script.index("CREATE DATABASE")
        marked, apply = script.index('scratch_assert_marked "$NAME" "$DB"'), script.index("runner.js apply")
        self.assertLess(claim, create)
        self.assertLess(create, marked)
        self.assertLess(marked, apply)

    def test_each_made_database_is_marked(self):
        workflow = (ROOT / TOOLS[0]).read_text(encoding="utf-8")
        made = re.findall(r"CREATE DATABASE (\w+)", workflow)
        self.assertTrue(made)
        for name in made:
            self.assertIn(f"COMMENT ON DATABASE {name} IS 'bc-scratch-database'", workflow)
        test = (ROOT / TOOLS[1]).read_text(encoding="utf-8")
        create = test.index('f"CREATE DATABASE {name};"')
        self.assertIn("mark_sql(name)", test[create:create + 200])
        build = test[test.index("def build_source"):test.index("def write_export")]
        self.assertLess(build.index("guard_sql()"), build.index("CREATE SCHEMA"))


if __name__ == "__main__":
    unittest.main()
