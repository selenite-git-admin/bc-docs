"""RL-80: planted breaches through the command CI runs, in throwaway git repositories."""
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

CHECK = str(Path(__file__).resolve().parent / 'check_control_bytes.py')


def run_check(files):
    with tempfile.TemporaryDirectory() as d:
        subprocess.run(['git', 'init', '-q', d], check=True)
        for name, data in {'ok.md': b'plain\ttext\r\n', **files}.items():
            path = Path(d, name)
            os.makedirs(path.parent, exist_ok=True)
            path.write_bytes(data)
        subprocess.run(['git', '-C', d, 'add', '-A'], check=True)
        return subprocess.run([sys.executable, CHECK], cwd=d, capture_output=True, text=True)


class ControlBytes(unittest.TestCase):
    def test_a_nul_byte_is_refused_in_every_text_file_type(self):
        for name in ('a.md', 'a.py', 'a.tsx', 'a.jsx', 'a.log', 'Makefile'):
            result = run_check({name: b'a\0b\n'})
            self.assertEqual(result.returncode, 1, name)
            self.assertIn(name, result.stdout)

    def test_a_marking_on_a_text_file_type_is_refused(self):
        for line in ('log.txt binary', '*.py -text', '*.md -diff', '* binary', '"a b.md" binary', '[attr]raw binary'):
            result = run_check({'.gitattributes': (line + '\n').encode()})
            self.assertEqual(result.returncode, 1, line)
            self.assertIn('.gitattributes:1 ', result.stdout)

    def test_a_marking_in_a_nested_attributes_file_is_refused(self):
        result = run_check({'sub/.gitattributes': b'* -text\n'})
        self.assertEqual(result.returncode, 1)
        self.assertIn('sub/.gitattributes:1 ', result.stdout)

    def test_a_binary_format_marking_a_line_ending_setting_and_a_comment_pass(self):
        result = run_check({'.gitattributes': b'# x.md binary\n*.png binary\n*.sh text eol=lf\n'})
        self.assertEqual(result.returncode, 0, result.stdout)


if __name__ == '__main__':
    unittest.main()
