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


if __name__ == '__main__':
    unittest.main()
