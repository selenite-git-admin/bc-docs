"""Writing rules RL-111 to RL-121: each mechanical check refuses its probe, passes the nearest valid case, and the gate is shrink-only."""
import contextlib
import io
import json
import pathlib
import tempfile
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

    def test_rl116_curly_apostrophe_our_and_i_approved_are_refused(self):
        rl116 = lambda s: [f for f in c.findings_for(s) if f[0] == 'RL-116']
        for breach in ('The reader doesn\u2019t bind the key.', 'Our platform binds the key.', 'I approved the pin.'):
            self.assertEqual(len(rl116(breach)), 1, breach)
        self.assertEqual(rl116('Part I of the list names the platform pin.'), [])

    def test_rl117_plural_forms_are_refused(self):
        rl117 = lambda s: [f for f in c.findings_for(s) if f[0] == 'RL-117']
        for word in ('flows', 'jobs', 'stages', 'pipelines', 'materializations', 'recomputations'):
            self.assertEqual(len(rl117(f'The platform holds the {word}.')), 1, word)

    def test_rl116_and_rl117_read_architecture_decision_records_under_their_own_keys(self):
        rel = 'docs/governance/adrs/ADR-probe.md'
        old = c.ROOT
        with tempfile.TemporaryDirectory() as tmp:
            target = pathlib.Path(tmp) / rel
            target.parent.mkdir(parents=True)
            target.write_text('Our jobs run. The contract declares the grain.\n', encoding='utf-8')
            c.ROOT = pathlib.Path(tmp)
            try:
                counts, _ = c.scan([rel])
            finally:
                c.ROOT = old
        self.assertEqual({k: v for k, v in counts.items() if v}, {'RL-116/adr': {rel: 1}, 'RL-117/adr': {rel: 1}})
        base = {k: {} for k in c.COUNT_KEYS}
        self.assertEqual(len(c.baseline_raises(counts, base)), 2)

    def test_a_new_finding_in_a_file_fails_and_a_gone_one_is_stale(self):
        one = {'RL-117': {'docs/a.md': ['aaaaaaaaaa|0']}}
        self.assertEqual(c.new_findings(one, {}), [('RL-117', 'docs/a.md', 'aaaaaaaaaa|0')])
        self.assertEqual(c.gone_findings(one, {}), [])
        self.assertEqual(c.new_findings({}, one), [])
        self.assertEqual(len(c.gone_findings({}, one)), 1)

    @contextlib.contextmanager
    def _chapter(self, body):
        rel = 'docs/foundation/a.md'
        with tempfile.TemporaryDirectory() as tmp:
            root = pathlib.Path(tmp)
            target = root / rel
            target.parent.mkdir(parents=True)
            target.write_text(body, encoding='utf-8')
            saved = (c.ROOT, c.BASELINE, c.tracked_files, c.MIN_FILES)
            c.ROOT, c.BASELINE, c.tracked_files, c.MIN_FILES = root, root / 'baseline.json', lambda: [rel], 1
            try:
                yield target, c.BASELINE
            finally:
                c.ROOT, c.BASELINE, c.tracked_files, c.MIN_FILES = saved

    def _run(self, argv):
        out, err = io.StringIO(), io.StringIO()
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            rc = c.main(argv)
        return rc, out.getvalue() + err.getvalue()

    def test_a_breach_that_replaces_a_baselined_one_at_the_same_count_is_refused_and_named(self):
        with self._chapter('The jobs run.\n') as (target, baseline):
            self.assertEqual(self._run(['--write-baseline'])[0], 0)
            self.assertEqual(self._run([])[0], 0)
            committed = baseline.read_text(encoding='utf-8')
            target.write_text('The pipeline reads the rows.\n', encoding='utf-8')
            rc, out = self._run([])
            self.assertEqual(rc, 1)
            self.assertIn('NEW   RL-117 docs/foundation/a.md', out)
            self.assertIn('The pipeline reads the rows.', out)
            rc, out = self._run(['--write-baseline'])
            self.assertEqual(rc, 1)
            self.assertIn('may only shrink', out)
            self.assertEqual(baseline.read_text(encoding='utf-8'), committed)
            # the same swap written into the baseline by hand is refused against the base ref
            baseline.unlink()
            self.assertEqual(self._run(['--write-baseline'])[0], 0)
            doc = json.loads(committed)
            saved = c.base_baseline
            c.base_baseline = lambda _ref: (doc['counts'], doc['rl103_hits'], doc['finding_ids'])
            try:
                rc, out = self._run(['--against-base', 'BASE'])
            finally:
                c.base_baseline = saved
            self.assertEqual(rc, 1)
            self.assertIn('RAISED RL-117 docs/foundation/a.md: id', out)

    def test_a_baseline_with_missing_or_disagreeing_finding_ids_is_refused(self):
        with self._chapter('The jobs run.\n') as (_, baseline):
            self.assertEqual(self._run(['--write-baseline'])[0], 0)
            doc = json.loads(baseline.read_text(encoding='utf-8'))
            empty = {**doc, 'finding_ids': {}}
            legacy = {k: v for k, v in doc.items() if k != 'finding_ids'}
            for bad in (legacy, empty, {**doc, 'finding_ids': []}):
                baseline.write_text(json.dumps(bad), encoding='utf-8')
                rc, out = self._run([])
                self.assertEqual(rc, 1)
                self.assertIn('finding_ids', out)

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
        err = io.StringIO()
        with contextlib.redirect_stderr(err):
            self.assertEqual(c.main(['--against-base', 'no-such-ref-xyz']), 1)
        self.assertIn('cannot be read', err.getvalue())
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
