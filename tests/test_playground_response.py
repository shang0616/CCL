"""Compiler response errors must retain useful host diagnostics in either mode."""
from pathlib import Path
import sys
from unittest.mock import patch
from test_playground_review import EvidenceCase,model


class ResponseDiagnosticsTests(EvidenceCase):
    def test_invalid_compiler_response_keeps_exit_and_stderr(self):
        # Deliberately select Python as the compiler. Both CLI command names are
        # absent files, so it returns a real stderr/error exit rather than CCL JSON.
        self.assertFalse((model.ROOT/'run').exists());self.assertFalse((model.ROOT/'emit-ir').exists())
        source='#!ccl locale=en\nfn main():\n    print(1)\n'
        for mode in ('interpret','native'):
            with self.subTest(mode=mode),patch.object(model.shutil,'which',side_effect=AssertionError('invalid frontend response must not reach GCC')):
                result=self.execute('wrong-compiler',source,mode=mode,compiler=Path(sys.executable))
                stderr=(self.logs/('wrong-compiler-'+mode)/'00.stderr.log').read_bytes().decode('utf-8',errors='replace').strip()
                self.assertTrue(stderr)
                self.assertEqual(result['diagnostic']['code'],'E_COMPILER');self.assertIsNone(result['position'])
                self.assertEqual(result['mode'],mode)
                self.assertIn(stderr[:240],result['diagnostic']['message'])
                self.assertIn('2',result['diagnostic']['message'])
