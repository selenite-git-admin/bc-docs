"""docs/NAVIGATION.md is what seed_navigation.py writes, and the check refuses each breach it names."""
import contextlib
import io
import sqlite3
import tempfile
import unittest
from pathlib import Path
from unittest import mock

import seed_navigation as nav

ROOT = Path(__file__).resolve().parents[2]
DOCS = ROOT / "docs"


def quiet(fn):
    err = io.StringIO()
    with contextlib.redirect_stderr(err), contextlib.redirect_stdout(io.StringIO()):
        return fn(), err.getvalue()


class Navigation(unittest.TestCase):
    def test_committed_file_is_what_the_script_writes(self):
        self.assertEqual((DOCS / "NAVIGATION.md").read_text(encoding="utf-8"), nav.navigation_text(DOCS))

    def test_every_link_names_a_file(self):
        links = nav.listed_paths(nav.build(nav.Tree(DOCS)))
        self.assertGreater(len(links), 200)
        self.assertEqual([rel for rel in links if not (DOCS / rel).is_file()], [])

    def test_unplaced_reader_document_is_refused(self):
        real = nav.Tree.folder

        def planted(self, rel_folder, recursive=True):
            found = real(self, rel_folder, recursive)
            return found + ["overview/planted-chapter.md"] if rel_folder == "overview" else found

        with mock.patch.object(nav.Tree, "folder", planted):
            with self.assertRaises(nav.NavigationError) as refused:
                nav.navigation_text(DOCS)
        self.assertIn("not in navigation: docs/overview/planted-chapter.md", str(refused.exception))

    def test_missing_declared_document_is_refused(self):
        with tempfile.TemporaryDirectory() as empty:
            with self.assertRaises(nav.NavigationError) as refused:
                nav.navigation_text(Path(empty))
        self.assertIn("declared document is missing: docs/overview/platform-overview.md", str(refused.exception))

    def test_excluded_documents_are_not_listed(self):
        text = (DOCS / "NAVIGATION.md").read_text(encoding="utf-8")
        self.assertNotIn("source-systems/_template/", text)
        self.assertNotIn("reference/glossary/", text)
        self.assertNotIn("reference/code-index/", text)
        self.assertNotIn("reference/data-dictionary/", text)
        self.assertNotIn("governance/", text.split("## Governance And Evidence")[0])
        self.assertNotIn("](evidence/", text)
        self.assertNotIn("](archive/", text)

    def test_hand_edit_is_refused_by_check(self):
        with tempfile.TemporaryDirectory() as tmp:
            edited = Path(tmp) / "NAVIGATION.md"
            edited.write_text(nav.navigation_text(DOCS) + "- [Added by hand](overview/x.md)\n", encoding="utf-8")
            with mock.patch.object(nav, "NAV_DOC_PATH", edited), mock.patch.object(nav, "DOCS_ROOT", DOCS):
                code, err = quiet(nav.check)
        self.assertEqual(code, 1)
        self.assertIn("REFUSED", err)

    def test_sections_as_the_owner_set_them(self):
        nav_tree = nav.build(nav.Tree(DOCS))
        overview = dict((label, nodes) for _key, label, nodes in nav_tree["primary"])["Overview"]
        self.assertEqual([rel for _label, rel, _children in overview], ["overview/platform-overview.md"])
        labels = [label for label, _nodes in nav_tree["reference_sections"]]
        self.assertEqual(labels, ["Generated References", "Technical Notes", "Source Systems", "Unsorted Docs"])
        self.assertEqual([rel for _label, rel, _children in nav_tree["reference_sections"][-1][1]], nav.UNSORTED)

    def test_frontmatter_title_is_kept_whole(self):
        fm, body = nav.frontmatter('---\ntitle: Record for PR #11)\norder: 45.05\nname: "Quoted: one"\n---\n# H\n')
        self.assertEqual(fm["title"], "Record for PR #11)")
        self.assertEqual(fm["name"], "Quoted: one")
        self.assertEqual(body.strip(), "# H")
        self.assertEqual(nav.frontmatter("# no frontmatter\n")[0], {})

    def test_documents_follow_frontmatter_order(self):
        tree = nav.Tree(DOCS)
        for _key, label, nodes in nav.build(tree)["primary"]:
            orders = [tree.read(rel)[1] for _label, rel, _children in nodes]
            numbered = [order for order in orders if order is not None]
            self.assertEqual(numbered, sorted(numbered), label)
            self.assertEqual(orders[: len(numbered)], numbered, f"{label}: a document without an order comes last")

    def test_database_seed_keeps_parents(self):
        with tempfile.TemporaryDirectory() as tmp:
            db = Path(tmp) / "control.db"
            with sqlite3.connect(db) as conn:
                conn.executescript((ROOT / "docs-control" / "schema.sql").read_text(encoding="utf-8"))
            with mock.patch.object(nav, "DB_PATH", db), mock.patch.object(nav, "REPORT_PATH", Path(tmp) / "report.md"):
                quiet(lambda: nav.seed_database(nav.build(nav.Tree(DOCS))))
            with sqlite3.connect(db) as conn:
                child = conn.execute(
                    "SELECT p.label FROM reader_nav_items c JOIN reader_nav_items p ON p.nav_item_id = c.parent_nav_item_id WHERE c.label = 'The Rulings'"
                ).fetchone()
                total = conn.execute("SELECT COUNT(*) FROM reader_nav_items").fetchone()[0]
        self.assertEqual(child, ("Platform Refactor Program",))
        self.assertGreater(total, 250)


if __name__ == "__main__":
    unittest.main()
