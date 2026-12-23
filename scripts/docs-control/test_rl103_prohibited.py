"""RL-103 prohibited-forms check: fixtures, context warnings, business-term exemptions, and export guards."""
import contextlib
import io
import json
import tempfile
import unittest
from pathlib import Path

import check_writing_rules as c


class RL103ProhibitedForms(unittest.TestCase):
    def _run_main(self, argv):
        out, err = io.StringIO(), io.StringIO()
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            rc = c.main(argv)
        return rc, out.getvalue(), err.getvalue()

    def test_prohibited_form_in_fixture_document_fails(self):
        with tempfile.TemporaryDirectory() as d:
            fixture = Path(d) / 'fixture.md'
            fixture.write_text(
                '---\ntitle: Fixture\n---\n\n'
                'The operator authored an Action Contract for the tenant.\n',
                encoding='utf-8',
            )
            rc, out, _ = self._run_main(['--check', str(fixture)])
        self.assertEqual(rc, 1)
        self.assertIn('RL-103', out)
        self.assertIn(str(fixture), out)
        self.assertIn(':5:', out)
        self.assertIn('Action Contract', out)
        self.assertIn('Intervention Contract', out)

    def test_context_form_in_fixture_document_warns_and_passes(self):
        with tempfile.TemporaryDirectory() as d:
            fixture = Path(d) / 'context.md'
            # "activated" has context_rule=true; "active (of a reader)" has context_rule=false
            # with a trailing parenthetical qualifier so it must also be treated as a context rule.
            fixture.write_text(
                'The metric is activated for the tenant.\n'
                'The reader is active for this source.\n',
                encoding='utf-8',
            )
            rc, out, _ = self._run_main(['--check', str(fixture)])
        self.assertEqual(rc, 0)
        self.assertIn('WARNING', out)
        self.assertIn('RL-103-review', out)
        self.assertIn('activated', out.lower())
        self.assertIn('active', out.lower())

    def test_business_terms_cash_flow_and_sales_pipeline_pass(self):
        with tempfile.TemporaryDirectory() as d:
            fixture = Path(d) / 'business.md'
            fixture.write_text(
                'Free cash flow improved across the quarter.\n'
                'The sales pipeline grew this quarter.\n'
                'Working capital remained stable across legal entities.\n',
                encoding='utf-8',
            )
            rc, out, _ = self._run_main(['--check', str(fixture)])
        self.assertEqual(rc, 0)
        self.assertNotIn('RL-103 ', out)

    def test_non_exempt_prohibited_word_next_to_cash_flow_still_fails(self):
        with tempfile.TemporaryDirectory() as d:
            fixture = Path(d) / 'mixed.md'
            fixture.write_text('The cash flow pipeline failed.\n', encoding='utf-8')
            rc, out, _ = self._run_main(['--check', str(fixture)])
        self.assertEqual(rc, 1)
        self.assertIn('pipeline', out.lower())
        self.assertNotIn('"flow"', out.lower())

    def test_export_business_term_kind_is_exempt(self):
        with tempfile.TemporaryDirectory() as d:
            export = Path(d) / 'export.json'
            export.write_text(json.dumps({
                'items': [
                    {
                        'phrase': 'flow',
                        'replacement': 'observe or evaluate',
                        'context_rule': False,
                        'term_uid': 'TRM-000001',
                        'term_name': 'Flow',
                        'term_kind': 'prohibited_word',
                    },
                    {
                        'phrase': 'order velocity',
                        'replacement': 'order flow',
                        'context_rule': False,
                        'term_uid': 'TRM-000002',
                        'term_name': 'Order Flow',
                        'term_kind': 'business',
                    },
                ]
            }), encoding='utf-8')
            fixture = Path(d) / 'doc.md'
            fixture.write_text('The desk tracks order flow daily.\n', encoding='utf-8')
            old = c.PROHIBITED_EXPORT
            c.PROHIBITED_EXPORT = export
            c.clear_rl103_cache()
            try:
                rc, out, _ = self._run_main(['--check', str(fixture)])
            finally:
                c.PROHIBITED_EXPORT = old
                c.clear_rl103_cache()
        self.assertEqual(rc, 0)
        self.assertNotIn('RL-103 ', out)

    def test_code_and_quotations_are_exempt_for_rl103(self):
        with tempfile.TemporaryDirectory() as d:
            fixture = Path(d) / 'quoted.md'
            fixture.write_text(
                'The code calls `Action Contract` directly.\n\n'
                '```\nAction Contract in a fence\n```\n\n'
                'The author wrote "Action Contract" in quotes.\n\n'
                '> Action Contract inside a blockquote.\n\n'
                'Read the [guide](https://example.com/Action-Contract) for details.\n',
                encoding='utf-8',
            )
            rc, out, _ = self._run_main(['--check', str(fixture)])
        self.assertEqual(rc, 0)
        self.assertNotIn('Action Contract', out)

    def test_missing_export_fails_with_exit_1(self):
        old = c.PROHIBITED_EXPORT
        c.PROHIBITED_EXPORT = Path('/tmp/nonexistent-rl103-export-xyz.json')
        c.clear_rl103_cache()
        try:
            rc, _, err = self._run_main([])
        finally:
            c.PROHIBITED_EXPORT = old
            c.clear_rl103_cache()
        self.assertEqual(rc, 1)
        self.assertTrue(err.strip())

    def test_unparsable_export_fails_with_exit_1(self):
        with tempfile.TemporaryDirectory() as d:
            bad = Path(d) / 'bad.json'
            bad.write_text('{not valid json', encoding='utf-8')
            old = c.PROHIBITED_EXPORT
            c.PROHIBITED_EXPORT = bad
            c.clear_rl103_cache()
            try:
                rc, _, err = self._run_main([])
            finally:
                c.PROHIBITED_EXPORT = old
                c.clear_rl103_cache()
        self.assertEqual(rc, 1)
        self.assertTrue(err.strip())

    def test_empty_export_fails_with_exit_1(self):
        with tempfile.TemporaryDirectory() as d:
            empty = Path(d) / 'empty.json'
            empty.write_text(json.dumps({'count': 0, 'items': []}), encoding='utf-8')
            old = c.PROHIBITED_EXPORT
            c.PROHIBITED_EXPORT = empty
            c.clear_rl103_cache()
            try:
                rc, _, err = self._run_main([])
            finally:
                c.PROHIBITED_EXPORT = old
                c.clear_rl103_cache()
        self.assertEqual(rc, 1)
        self.assertTrue(err.strip())

    def test_scope_includes_adrs_and_excludes_glossary_and_vocabulary(self):
        self.assertTrue(c.in_rl103_scope('docs/governance/adrs/ADR-000001.md'))
        self.assertFalse(c.in_scope('docs/governance/adrs/ADR-000001.md'))
        self.assertTrue(c.in_rl103_scope('docs/foundation/the-invariants.md'))
        self.assertFalse(c.in_rl103_scope('docs/reference/vocabulary.md'))
        self.assertFalse(c.in_rl103_scope('docs/reference/glossary/README.md'))
        self.assertFalse(c.in_rl103_scope('docs/governance/glossary/README.md'))

    def test_longest_phrase_match_does_not_double_count(self):
        hits, _ = c.rl103_findings_for('The pilot tenant joined on Monday.\n', 'docs/a.md')
        self.assertEqual(len(hits), 1)
        self.assertEqual(hits[0]['phrase'].lower(), 'pilot tenant')
        self.assertEqual(hits[0]['line'], 1)

    def test_baseline_raises_allows_first_landing_but_blocks_raises_once_present(self):
        base_without_103 = {r: {} for r in c.RULES if r != 'RL-103'}
        head = {**base_without_103, 'RL-103': {'docs/a.md': 2}}
        self.assertEqual(c.baseline_raises(head, base_without_103), [])
        base_with_103 = {**base_without_103, 'RL-103': {'docs/a.md': 2}}
        raised = {**base_with_103, 'RL-103': {'docs/a.md': 3}}
        self.assertEqual(len(c.baseline_raises(raised, base_with_103)), 1)


class RL103HitIdentity(unittest.TestCase):
    def _run_main(self, argv):
        out, err = io.StringIO(), io.StringIO()
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            rc = c.main(argv)
        return rc, out.getvalue(), err.getvalue()

    @contextlib.contextmanager
    def _fixture_tree(self, files_map):
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            rel_paths = sorted(files_map)
            for rel, body in files_map.items():
                target = root / rel
                target.parent.mkdir(parents=True, exist_ok=True)
                target.write_text(body, encoding='utf-8')
            baseline = root / 'docs-control' / 'writing-rules-baseline.json'
            saved = (c.ROOT, c.BASELINE, c.tracked_files, c.MIN_FILES)
            c.ROOT = root
            c.BASELINE = baseline
            c.tracked_files = lambda: list(rel_paths)
            c.MIN_FILES = 1
            try:
                yield root, baseline
            finally:
                c.ROOT, c.BASELINE, c.tracked_files, c.MIN_FILES = saved

    def test_blank_line_shift_keeps_hit_id_and_warnings_have_no_id(self):
        hits_a, warns_a = c.rl103_findings_for(
            'The operator authored an Action Contract.\nThe metric is activated.\n',
            'docs/foundation/a.md',
        )
        hits_b, _ = c.rl103_findings_for(
            '\n\nThe operator authored an Action Contract.\n',
            'docs/foundation/a.md',
        )
        self.assertEqual(len(hits_a), 1)
        self.assertEqual(len(hits_b), 1)
        self.assertEqual(hits_a[0]['line'], 1)
        self.assertEqual(hits_b[0]['line'], 3)
        self.assertEqual(hits_a[0]['id'], hits_b[0]['id'])
        parts = hits_a[0]['id'].split('|')
        self.assertEqual(len(parts), 3)
        self.assertEqual(parts[0], 'action contract')
        self.assertEqual(len(parts[1]), 10)
        self.assertEqual(parts[2], '0')
        self.assertTrue(warns_a)
        self.assertNotIn('id', warns_a[0])

    def test_two_identical_lines_get_occurrence_indexes_0_and_1(self):
        src = 'The operator authored an Action Contract.\nThe operator authored an Action Contract.\n'
        hits, _ = c.rl103_findings_for(src, 'docs/foundation/a.md')
        self.assertEqual(len(hits), 2)
        self.assertTrue(hits[0]['id'].endswith('|0'))
        self.assertTrue(hits[1]['id'].endswith('|1'))
        self.assertEqual(hits[0]['id'][:-1], hits[1]['id'][:-1])
        out_of_range = [{'phrase': 'Action Contract', 'line': 99}]
        c.assign_rl103_hit_ids(out_of_range, 'single line')
        self.assertTrue(out_of_range[0]['id'].startswith('action contract|'))
        self.assertTrue(out_of_range[0]['id'].endswith('|0'))

    def test_swap_in_one_file_fails_with_new_and_stale_printing_only_new_hits(self):
        rel = 'docs/foundation/a.md'
        initial = 'The operator authored an Action Contract.\nThe pilot tenant joined on Monday.\n'
        with self._fixture_tree({rel: initial}) as (root, _):
            rc_w, _, err_w = self._run_main(['--write-baseline'])
            self.assertEqual(rc_w, 0, err_w)
            (root / rel).write_text(
                'The operator authored an Action Contract.\nThe operator authored a business object.\n',
                encoding='utf-8',
            )
            rc, out, _ = self._run_main([])
        self.assertEqual(rc, 1)
        self.assertIn(f'NEW   RL-103 {rel}: 2 (baseline 2)', out)
        self.assertIn(f'STALE RL-103 {rel}: 2 (baseline 2); lower it with --write-baseline', out)
        self.assertIn('  new id: business object|', out)
        self.assertNotIn('  new id: action contract|', out)
        self.assertIn('  gone id: pilot tenant|', out)

    def test_write_baseline_refuses_swap(self):
        rel = 'docs/foundation/a.md'
        with self._fixture_tree({rel: 'The operator authored an Action Contract.\n'}) as (root, baseline):
            rc_w, _, err_w = self._run_main(['--write-baseline'])
            self.assertEqual(rc_w, 0, err_w)
            before = baseline.read_text(encoding='utf-8')
            (root / rel).write_text('The operator authored a business object.\n', encoding='utf-8')
            rc_refuse, _, err_refuse = self._run_main(['--write-baseline'])
            after = baseline.read_text(encoding='utf-8')
        self.assertEqual(rc_refuse, 1)
        self.assertIn('refused: the baseline may only shrink;', err_refuse)
        self.assertEqual(before, after)

    def test_pure_removal_is_stale_then_write_baseline_lowers_and_passes(self):
        rel = 'docs/foundation/a.md'
        initial = 'The operator authored an Action Contract.\nThe operator authored a business object.\n'
        with self._fixture_tree({rel: initial}) as (root, baseline):
            rc_w, _, _ = self._run_main(['--write-baseline'])
            self.assertEqual(rc_w, 0)
            (root / rel).write_text('The operator authored an Action Contract.\n', encoding='utf-8')
            rc_stale, out_stale, _ = self._run_main([])
            self.assertEqual(rc_stale, 1)
            self.assertNotIn('NEW   RL-103', out_stale)
            self.assertIn(f'STALE RL-103 {rel}: 1 (baseline 2)', out_stale)
            self.assertIn('  gone id: business object|', out_stale)
            rc_lower, _, _ = self._run_main(['--write-baseline'])
            self.assertEqual(rc_lower, 0)
            rc_pass, _, _ = self._run_main([])
            self.assertEqual(rc_pass, 0)
            doc = json.loads(baseline.read_text(encoding='utf-8'))
            self.assertEqual(doc['counts']['RL-103'][rel], 1)
            self.assertEqual(len(doc['rl103_hits'][rel]), 1)

    def test_legacy_baseline_accepted_only_for_bootstrap_write(self):
        rel = 'docs/foundation/a.md'
        with self._fixture_tree({rel: 'The operator authored an Action Contract.\n'}) as (root, baseline):
            baseline.parent.mkdir(parents=True, exist_ok=True)
            legacy = {'counts': {r: {} for r in c.RULES}}
            legacy['counts']['RL-103'] = {rel: 1}
            baseline.write_text(json.dumps(legacy, indent=1) + '\n', encoding='utf-8')
            rc_check, _, err_check = self._run_main([])
            self.assertEqual(rc_check, 1)
            self.assertIn('rl103_hits', err_check)
            (root / rel).write_text(
                'The operator authored an Action Contract.\nThe operator authored a business object.\n',
                encoding='utf-8',
            )
            rc_raise, _, err_raise = self._run_main(['--write-baseline'])
            self.assertEqual(rc_raise, 1)
            self.assertIn('refused: the baseline may only shrink;', err_raise)
            (root / rel).write_text('The operator authored an Action Contract.\n', encoding='utf-8')
            rc_migrate, _, err_migrate = self._run_main(['--write-baseline'])
            self.assertEqual(rc_migrate, 0, err_migrate)
            doc = json.loads(baseline.read_text(encoding='utf-8'))
            self.assertIn('rl103_hits', doc)
            self.assertEqual(len(doc['rl103_hits'][rel]), 1)
            rc_after, _, _ = self._run_main([])
            self.assertEqual(rc_after, 0)

    def test_load_rl103_hits_validates_key_duplicates_types_and_counts(self):
        with tempfile.TemporaryDirectory() as d:
            baseline = Path(d) / 'baseline.json'
            saved = c.BASELINE
            c.BASELINE = baseline
            try:
                cases = [
                    {'counts': {'RL-103': {'docs/a.md': 1}}},
                    {'counts': {'RL-103': {'docs/a.md': 2}}, 'rl103_hits': {'docs/a.md': ['a|0123456789|0', 'a|0123456789|0']}},
                    {'counts': {'RL-103': {'docs/a.md': 1}}, 'rl103_hits': {'docs/a.md': [123]}},
                    {'counts': {'RL-103': {'docs/a.md': 2}}, 'rl103_hits': {'docs/a.md': ['a|0123456789|0']}},
                ]
                for doc in cases:
                    baseline.write_text(json.dumps(doc), encoding='utf-8')
                    with self.assertRaises(c.ProhibitedExportError):
                        c.load_rl103_hits()
            finally:
                c.BASELINE = saved

    def test_against_base_id_raises_flags_new_id_and_handles_legacy_base(self):
        id_a = 'action contract|aaaaaaaaaa|0'
        id_b = 'business object|bbbbbbbbbb|0'
        self.assertEqual(c.baseline_rl103_id_raises({'docs/a.md': [id_a]}, {'docs/a.md': [id_a]}), [])
        self.assertEqual(c.baseline_rl103_id_raises({'docs/a.md': [id_a]}, None), [])
        raises = c.baseline_rl103_id_raises({'docs/a.md': [id_b]}, {'docs/a.md': [id_a]})
        self.assertEqual(raises, [f'RAISED RL-103 docs/a.md: id {id_b} not in base'])

        with tempfile.TemporaryDirectory() as d:
            baseline = Path(d) / 'baseline.json'
            head_counts = {r: {} for r in c.RULES}
            head_counts['RL-103'] = {'docs/a.md': 1}
            baseline.write_text(
                json.dumps({'counts': head_counts, 'rl103_hits': {'docs/a.md': [id_b]}}),
                encoding='utf-8',
            )
            saved_base = (c.BASELINE, c.base_baseline)
            c.BASELINE = baseline
            try:
                c.base_baseline = lambda _ref: (head_counts, {'docs/a.md': [id_a]}, None)
                rc_swap, out_swap, _ = self._run_main(['--against-base', 'BASE'])
                self.assertEqual(rc_swap, 1)
                self.assertIn(f'RAISED RL-103 docs/a.md: id {id_b} not in base', out_swap)

                c.base_baseline = lambda _ref: (head_counts, None, None)
                rc_legacy, _, _ = self._run_main(['--against-base', 'BASE'])
                self.assertEqual(rc_legacy, 0)
            finally:
                c.BASELINE, c.base_baseline = saved_base


if __name__ == '__main__':
    unittest.main()
