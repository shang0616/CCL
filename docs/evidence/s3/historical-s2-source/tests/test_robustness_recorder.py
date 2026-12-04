import importlib.util
from pathlib import Path
import tempfile
import unittest
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'tools'))
import robustness_probe as probe


class RecorderTests(unittest.TestCase):
    def test_batch_refuses_overwrite_and_retains_failure_bytes(self):
        with tempfile.TemporaryDirectory() as tmp:
            out=probe.reserve_output(output_dir=Path(tmp)/'batch')
            p=out/'failure.log';p.write_bytes(b'old failure\r\n')
            with self.assertRaises(FileExistsError):probe.reserve_output(output_dir=out)
            self.assertEqual(p.read_bytes(),b'old failure\r\n')

    def test_run_id_cannot_escape(self):
        for name in ['..','a/b','a\\b','','a:b']:
            with self.assertRaises(ValueError):probe.reserve_output(name)

    def test_explicit_external_output_has_an_absolute_input_path(self):
        with tempfile.TemporaryDirectory() as tmp:
            p=probe.reserve_output(output_dir=Path(tmp)/'batch')
            self.assertTrue(Path(probe.display_path(p)).is_absolute())

    def test_deep_cases_have_separate_paths_and_assertions(self):
        cs={c['name']:c for c in probe.cases('after')}
        self.assertFalse(cs['deep-ir']['generic_parser_probe'])
        self.assertIn('before deep parsing',cs['deep-ir']['coverage'])
        self.assertIn('Constant',cs['deep-ir-known-field']['source'])
        self.assertTrue(cs['deep-json-parser']['generic_parser_probe'])
        self.assertEqual(cs['deep-json-parser']['expected_message'],'recursion limit exceeded')
