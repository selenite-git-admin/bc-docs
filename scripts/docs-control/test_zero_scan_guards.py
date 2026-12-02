"""RL-65: each docs-control check fails (exit 2) when it scans nothing, and passes on the committed tree."""
import contextlib
import io
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

import audit_adrs
import audit_frontmatter
import check_control_bytes
import check_errata_ids

ROOT = Path(__file__).resolve().parents[2]


def run_quiet(fn):
    err = io.StringIO()
    with contextlib.redirect_stderr(err), contextlib.redirect_stdout(io.StringIO()):
        return fn(), err.getvalue()


class ZeroScanGuards(unittest.TestCase):
    def test_control_bytes_zero_tracked_files(self):
        with tempfile.TemporaryDirectory() as d:
            subprocess.run(['git', 'init', '-q', d], check=True)
            old = os.getcwd()
            os.chdir(d)
            try:
                rc, err = run_quiet(check_control_bytes.main)
            finally:
                os.chdir(old)
        self.assertEqual(rc, 2)
        self.assertIn('zero tracked files', err)

    def _control_bytes_in_repo(self, setup):
        with tempfile.TemporaryDirectory() as d:
            subprocess.run(['git', 'init', '-q', d], check=True)
            setup(Path(d))
            old = os.getcwd()
            os.chdir(d)
            try:
                return run_quiet(check_control_bytes.main)
            finally:
                os.chdir(old)

    def _track(self, root, name, data):
        (root / name).write_bytes(data)
        subprocess.run(['git', '-C', str(root), 'add', name], check=True)

    def test_control_bytes_only_binary_paths(self):
        def setup(root):
            self._track(root, 'a.png', b'\x00\x01')
            self._track(root, 'b.pdf', b'%PDF')
        rc, err = self._control_bytes_in_repo(setup)
        self.assertEqual(rc, 2)
        self.assertIn('none is an eligible readable text file', err)

    def test_control_bytes_only_unreadable_paths(self):
        def setup(root):
            self._track(root, 'gone.md', b'text')
            (root / 'gone.md').unlink()
        rc, err = self._control_bytes_in_repo(setup)
        self.assertEqual(rc, 2)
        self.assertIn('none is an eligible readable text file', err)

    def test_control_bytes_one_readable_text_file_passes(self):
        def setup(root):
            self._track(root, 'a.png', b'\x00')
            self._track(root, 'ok.md', b'plain text\n')
        rc, _ = self._control_bytes_in_repo(setup)
        self.assertEqual(rc, 0)

    def test_errata_zero_files(self):
        with tempfile.TemporaryDirectory() as d:
            old = os.getcwd()
            os.chdir(d)
            os.makedirs(check_errata_ids.ERRATA_DIR)
            try:
                rc, err = run_quiet(check_errata_ids.main)
            finally:
                os.chdir(old)
        self.assertEqual(rc, 2)
        self.assertIn('no errata file', err)

    def test_adrs_zero_files(self):
        with tempfile.TemporaryDirectory() as d:
            saved = audit_adrs.ADR_DIR
            audit_adrs.ADR_DIR = Path(d)
            old_argv = sys.argv
            sys.argv = ['audit_adrs.py']
            try:
                rc, err = run_quiet(audit_adrs.main)
            finally:
                audit_adrs.ADR_DIR = saved
                sys.argv = old_argv
        self.assertEqual(rc, 2)
        self.assertIn('scans nothing', err)

    def test_frontmatter_zero_files(self):
        with tempfile.TemporaryDirectory() as d:
            saved = audit_frontmatter.DOCS
            audit_frontmatter.DOCS = Path(d)
            old_argv = sys.argv
            sys.argv = ['audit_frontmatter.py']
            try:
                rc, err = run_quiet(audit_frontmatter.main)
            finally:
                audit_frontmatter.DOCS = saved
                sys.argv = old_argv
        self.assertEqual(rc, 2)
        self.assertIn('scans nothing', err)

    def test_committed_tree_still_passes_the_two_cheap_checks(self):
        old = os.getcwd()
        os.chdir(ROOT)
        try:
            rc_bytes, _ = run_quiet(check_control_bytes.main)
            rc_errata, _ = run_quiet(check_errata_ids.main)
        finally:
            os.chdir(old)
        self.assertEqual(rc_bytes, 0)
        self.assertEqual(rc_errata, 0)


if __name__ == '__main__':
    unittest.main()
