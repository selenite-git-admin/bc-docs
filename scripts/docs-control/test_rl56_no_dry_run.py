"""RL-56 (RUL-78c5f2): no script here has a dry-run mode or name. Documents and data are not scanned."""
from __future__ import annotations

import ast
import pathlib
import re
import subprocess
import unittest

ROOT = pathlib.Path(__file__).resolve().parents[2]
SELF = pathlib.Path(__file__).resolve().relative_to(ROOT).as_posix()
CODE = re.compile(r"\.(py|sh|zsh|js|mjs|cjs|ts|ya?ml)$|(^|/)package\.json$")
DRY_RUN = re.compile(r"dry[-_ ]?run", re.IGNORECASE)
# The scripts that change files: without --apply each must stop at its argument check.
ACTING = ("normalize_legacy_roots", "normalize_local_links", "repair_missing_links", "rewrite_migrated_links",
          "generate_source_references", "review_undecided", "sanitize_source_system_volatility", "sweep_frontmatter")


def naming(files: dict[str, str]) -> list[str]:
    """Paths whose name or text names a dry run. The workflow step that runs this check names it: that line is no mode."""
    def body(text: str) -> str:
        return "\n".join(line for line in text.split("\n") if "No dry-run mode or name" not in line and "test_rl56_" not in line)
    return sorted(p for p, text in files.items() if p != SELF and (DRY_RUN.search(p) or DRY_RUN.search(body(text))))


def scripts() -> dict[str, str]:
    listed = subprocess.run(["git", "-C", str(ROOT), "ls-files", "-z"], capture_output=True, text=True, check=True).stdout
    paths = [p for p in listed.split("\0") if CODE.search(p) and (ROOT / p).is_file()]
    return {p: (ROOT / p).read_text(encoding="utf-8", errors="replace") for p in paths}


class Rl56(unittest.TestCase):
    def test_no_script_builds_or_names_a_dry_run(self) -> None:
        files = scripts()
        self.assertGreater(len(files), 40)
        self.assertEqual(naming(files), [])

    def test_a_planted_flag_option_name_and_path_are_refused(self) -> None:
        planted = {"a.sh": "case $1 in --dry-run) ;; esac", "b.py": "DRY_RUN = True", "c.py": "def f(dry_run=False): ...",
                   "d.py": "# a dry run of the load", "dry_run/e.py": "x = 1"}
        self.assertEqual(naming(planted), sorted(planted))

    def test_every_acting_script_requires_apply(self) -> None:
        # Read, never run: a script that lost its guard would rewrite this tree.
        for name in ACTING + ("docs_control_common",):
            calls = [n for n in ast.walk(ast.parse((ROOT / "scripts" / "docs-control" / f"{name}.py").read_text("utf-8")))
                     if isinstance(n, ast.Call) and n.args and isinstance(n.args[0], ast.Constant) and n.args[0].value == "--apply"]
            if not calls:  # it takes the shared parser
                self.assertIn("parse_apply_args(__doc__)", (ROOT / "scripts" / "docs-control" / f"{name}.py").read_text("utf-8"), name)
                continue
            for call in calls:
                required = {k.arg: getattr(k.value, "value", None) for k in call.keywords}.get("required")
                self.assertIs(required, True, f"{name}: --apply is not required")

if __name__ == "__main__":
    unittest.main()
