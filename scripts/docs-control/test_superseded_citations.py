"""RL-88 planted vectors: a chapter sentence that cites a superseded ADR without its successor is flagged."""
import unittest

from superseded_citations import describe, stale_citations

ADRS = [
    {"uid": "DEC-aaaaaa", "status": "superseded", "superseded_by": "DEC-bbbbbb"},
    {"uid": "DEC-bbbbbb", "status": "decided", "supersedes": ["DEC-aaaaaa", "DEC-cccccc"]},
    {"uid": "DEC-cccccc", "status": "superseded"},
    {"uid": "DEC-dddddd", "status": "decided"},
]


def flags(text, name="docs/foundation/x.md"):
    return [(line, uid) for _, line, uid, _ in stale_citations({name: text}, ADRS)]


class Flagged(unittest.TestCase):
    def test_a_sentence_without_the_successor(self):
        self.assertEqual(flags("The rule is in DEC-aaaaaa."), [(1, "DEC-aaaaaa")])

    def test_successor_known_only_from_supersedes(self):
        self.assertEqual(flags("See DEC-cccccc."), [(1, "DEC-cccccc")])

    def test_successor_in_the_next_sentence_does_not_count(self):
        self.assertEqual(flags("See DEC-aaaaaa. It is replaced by DEC-bbbbbb."), [(1, "DEC-aaaaaa")])

    def test_line_of_the_sentence_that_cites(self):
        self.assertEqual(flags("---\nuid: x\n---\n\nFirst line\nends here. Then DEC-aaaaaa\nholds."), [(6, "DEC-aaaaaa")])

    def test_each_table_row_and_list_item_is_its_own_sentence(self):
        self.assertEqual(flags("| DEC-aaaaaa | a |\n| DEC-bbbbbb | b |\n- DEC-cccccc\n- DEC-bbbbbb"),
                         [(1, "DEC-aaaaaa"), (3, "DEC-cccccc")])

    def test_a_frontmatter_line_a_fenced_line_and_the_adr_spelling(self):
        self.assertEqual(flags("---\nrefs: DEC-aaaaaa\n---\ntext DEC-bbbbbb."), [(2, "DEC-aaaaaa")])
        self.assertEqual(flags("```\n# DEC-aaaaaa\n```"), [(2, "DEC-aaaaaa")])
        self.assertEqual(flags("See [ADR-aaaaaa](../governance/adrs/ADR-aaaaaa.md)."), [(1, "DEC-aaaaaa")])
        self.assertEqual(flags("ADR-bbbbbb replaced DEC-aaaaaa."), [])

    def test_report_line_names_the_successor(self):
        found = stale_citations({"docs/ai/y.md": "DEC-aaaaaa."}, ADRS)
        self.assertEqual(describe(found[0]), "docs/ai/y.md:1 cites DEC-aaaaaa without its successor DEC-bbbbbb")


class Accepted(unittest.TestCase):
    def test_the_same_sentence_names_the_successor(self):
        self.assertEqual(flags("DEC-bbbbbb replaced DEC-aaaaaa."), [])
        self.assertEqual(flags("DEC-aaaaaa was replaced\nby DEC-bbbbbb."), [])

    def test_a_current_uid(self):
        self.assertEqual(flags("See DEC-dddddd."), [])
        self.assertEqual(flags("---\nrefs: DEC-dddddd\n---\ntext"), [])

    def test_history_and_governance_records_are_not_chapters(self):
        for name in ("docs/archive/a.md", "docs/evidence/a.md", "docs/governance/adrs/ADR-bbbbbb.md", "README.md"):
            self.assertEqual(flags("DEC-aaaaaa.", name), [], name)


if __name__ == "__main__":
    unittest.main()
