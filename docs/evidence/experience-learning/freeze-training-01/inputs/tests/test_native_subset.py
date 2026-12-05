from pathlib import Path
import sys
import tempfile
import unittest
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'tools'))
from native_functions_probe import ROOT,load_emitter


class NativeSubsetTests(unittest.TestCase):
    def lower(self,source):
        with tempfile.TemporaryDirectory(dir=ROOT/'target') as directory:
            p=Path(directory)/'input.cclng';p.write_bytes(('#!ccl locale=en\n'+source).encode())
            emitter=load_emitter()
            return emitter.lower(emitter.compile_source(p,ROOT/'target/release/ccl.exe'))

    def test_unsupported_combinations_in_user_functions_are_explicit(self):
        for expression in ['print(1.0)','print([1,2])','print("hello")']:
            with self.subTest(expression=expression):
                with self.assertRaisesRegex(ValueError,'print supports|no Text'):
                    self.lower(f'fn show():\n    {expression}\nfn main():\n    show()\n')

    def test_large_function_rejected_without_expanding_subset(self):
        with self.assertRaisesRegex(ValueError,'experimental per-function size limit'):
            self.lower('fn main():\n    let data = ['+','.join(['1']*600)+']\n    print(sum(data))\n')
