"""Writing rules RL-111 to RL-121: each mechanical check refuses its probe, passes the nearest valid case, and the gate is shrink-only."""
import contextlib
import io
import unittest

import check_writing_rules as c


class WritingRules(unittest.TestCase):
    def test_every_rule_refuses_its_probe_and_passes_the_nearest_valid_case(self):
        self.assertEqual(c.self_test(), [])
        self.assertEqual(sorted(c.PROBES), sorted(c.RULES))

    def test_code_and_quotations_are_exempt(self):
        text = 'The reader runs `process` in a loop.\n\n```\nsource pipeline flow\n```\n\nThe term "pipeline" is quoted here.'
        self.assertEqual([f for f in c.findings_for(text) if f[0] == 'RL-117'], [])

    def test_rl117_business_term_is_exempt_but_the_bare_word_is_refused(self):
        rl117 = lambda s: [f for f in c.findings_for(s) if f[0] == 'RL-117']
        self.assertEqual(rl117('The tenant reports its cash flow for the month.'), [])
        self.assertEqual(rl117('The tenant reports its Cash Flows for the year.'), [])
        self.assertEqual(len(rl117('The rows flow into the resolver.')), 1)
        self.assertEqual(len(rl117('The cash flow job runs at night.')), 1)

    def test_a_new_finding_in_a_file_fails_and_a_lower_count_is_stale(self):
        base = {r: {} for r in c.RULES}
        new, stale = c.diff({'RL-117': {'docs/a.md': 1}}, base)
        self.assertEqual(len(new), 1)
        self.assertEqual(stale, [])
        new, stale = c.diff({}, {**base, 'RL-117': {'docs/a.md': 2}})
        self.assertEqual(new, [])
        self.assertEqual(len(stale), 1)

    def test_a_raised_or_new_baseline_count_is_refused_and_a_lowered_one_passes(self):
        base = {r: {} for r in c.RULES}
        base['RL-117'] = {'docs/a.md': 3}
        raised = {**base, 'RL-117': {'docs/a.md': 4}}
        new_key = {**base, 'RL-117': {'docs/a.md': 3, 'docs/b.md': 1}}
        lowered = {**base, 'RL-117': {'docs/a.md': 2}}
        self.assertEqual(len(c.baseline_raises(raised, base)), 1)
        self.assertEqual(len(c.baseline_raises(new_key, base)), 1)
        self.assertEqual(c.baseline_raises(lowered, base), [])
        self.assertEqual(c.baseline_raises(base, base), [])

    def test_against_base_compares_the_real_baseline_with_a_ref(self):
        with contextlib.redirect_stdout(io.StringIO()):
            self.assertEqual(c.main(['--against-base', 'HEAD']), 0)
            self.assertEqual(c.main(['--against-base', 'no-such-ref-xyz']), 0)
        with contextlib.redirect_stderr(io.StringIO()):
            self.assertEqual(c.main(['--against-base', '']), 2)

    def test_a_scan_of_nothing_fails(self):
        old = c.tracked_files
        c.tracked_files = lambda: []
        try:
            err = io.StringIO()
            with contextlib.redirect_stderr(err):
                rc = c.main([])
        finally:
            c.tracked_files = old
        self.assertEqual(rc, 2)
        self.assertIn('scan of nothing fails', err.getvalue())

    def test_the_committed_tree_matches_its_baseline(self):
        with contextlib.redirect_stdout(io.StringIO()):
            self.assertEqual(c.main([]), 0)


if __name__ == '__main__':
    unittest.main()
