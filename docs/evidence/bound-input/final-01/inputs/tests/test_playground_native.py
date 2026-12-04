"""Integration of existing S2 front end, v2 lowerer and GCC; no benchmarks."""
from pathlib import Path
import json
import os
import subprocess
import sys
import tempfile
import time
import unittest
from unittest.mock import patch
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'tools'))
import playground_model as model
from native_functions_probe import equal


class UnifiedExecutionTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.logs=Path(os.environ.get('S4_NATIVE_LOGS',model.ROOT/'target'/('native-integration-'+str(time.time_ns()))));cls.logs.mkdir(parents=True,exist_ok=True)

    def native(self,name,source,original=None):
        return model.run_buffer(source,original,mode='native',artifact_dir=self.logs/name)

    def equivalent(self,native,interpreted):
        self.assertTrue(all(equal(native['payload'],interpreted['payload'],native['exit_code'],interpreted['exit_code']).values()))

    def test_existing_function_array_example_both_paths(self):
        p=model.ROOT/'examples/start/05-functions.cclng';source=p.read_text('utf-8')
        r=model.run_buffer(source,p);n=self.native('functions',source,p);self.equivalent(n,r)
        self.assertEqual(n['payload']['output'],['12','12','3']);self.assertEqual(n['payload']['stats']['explicit_copy_elements'],0)

    def test_existing_mutation_example_both_paths(self):
        p=model.ROOT/'examples/start/06-change.cclng';source=p.read_text('utf-8')
        r=model.run_buffer(source,p);n=self.native('mutation',source,p);self.equivalent(n,r)
        self.assertEqual(n['payload']['output'],['12','20','3'])

    def test_edited_buffer_used_in_both_modes_without_saving_original(self):
        p=model.ROOT/'examples/start/05-functions.cclng';raw=p.read_bytes();source=p.read_text('utf-8').replace('[2, 4, 6]','[3, 4, 7]')
        r=model.run_buffer(source,p);n=self.native('edited',source,p);self.equivalent(n,r)
        self.assertEqual(n['payload']['output'],['14','14','3']);self.assertEqual(p.read_bytes(),raw)

    def test_cross_call_fault_location_trace_and_cleanup(self):
        p=model.ROOT/'examples/zh-CN/fault.ccl';source='#!ccl locale=zh-CN\n'+p.read_text('utf-8')
        r=model.run_buffer(source,p);n=self.native('fault',source,p);self.equivalent(n,r)
        self.assertEqual(n['diagnostic']['code'],'E_DIV_ZERO');self.assertTrue(n['diagnostic']['trace'])
        self.assertEqual(n['position'],r['position']);self.assertIn('第 ',model.display_result(n))

    def test_frontend_type_error_does_not_reach_gcc(self):
        with patch.object(model.shutil,'which',side_effect=AssertionError('must not reach GCC')):
            n=self.native('type-error','#!ccl locale=en\nfn main():\n    print(true + 1)\n')
        self.assertEqual(n['diagnostic']['code'],'E_TYPE');self.assertEqual(n['position']['line'],3)

    def test_unsupported_print_is_specific_and_never_interpreted(self):
        original_run=subprocess.run;calls=[]
        def record(command,**kwargs):calls.append([str(x) for x in command]);return original_run(command,**kwargs)
        with patch.object(model.subprocess,'run',side_effect=record):
            n=self.native('unsupported-array','#!ccl locale=en\nfn main():\n    print([1,2])\n')
        self.assertEqual(n['diagnostic']['code'],'E_NATIVE_SUBSET');self.assertEqual(n['position']['line'],3)
        self.assertIn('整个数组',n['diagnostic']['message']);self.assertEqual(n['mode'],'native')
        self.assertFalse(any(len(c)>1 and c[1]=='run' for c in calls));self.assertFalse((self.logs/'unsupported-array/gcc.stdout.log').exists())

    def test_text_in_function_has_source_anchor_and_function_name(self):
        source='#!ccl locale=zh-CN\n函数 问好():\n    输出("你好")\n函数 主程序():\n    输出(1)\n'
        n=self.native('unsupported-text',source)
        self.assertEqual(n['diagnostic']['code'],'E_NATIVE_SUBSET');self.assertEqual(n['position']['line'],3)
        self.assertEqual(n['diagnostic']['function'],'问好');self.assertIn('文本',n['diagnostic']['message'])

    def test_missing_gcc_has_tool_diagnostic_without_source_highlight(self):
        with patch.object(model.shutil,'which',return_value=None):
            n=self.native('missing-gcc','#!ccl locale=en\nfn main():\n    print(1)\n')
        self.assertEqual(n['diagnostic']['code'],'E_NATIVE_TOOLCHAIN');self.assertIsNone(n['position'])
        self.assertIn('未找到GCC',model.display_result(n));self.assertEqual(n['payload']['output'],[])

    def test_project_locale_bom_crlf_and_manifest_diagnostics(self):
        with tempfile.TemporaryDirectory(dir=model.ROOT/'target') as directory:
            original=Path(directory)/'中文例子.cclng';source='\ufeff函数 主程序():\r\n    输出(1 / 0)\r\n';original.write_bytes(source.encode())
            manifest=Path(directory)/'ccl.toml';manifest.write_bytes(b'manifest_version=1\n[source]\ndefault_locale="zh-CN"\n')
            n=self.native('project-locale',source,original);r=model.run_buffer(source,original);self.equivalent(n,r)
            self.assertEqual(n['position']['line'],2)
            manifest.write_bytes(b'manifest_version=1\nunknown=1\n')
            n=self.native('bad-manifest',source,original)
            self.assertEqual(n['diagnostic']['code'],'E_MANIFEST_SCHEMA');self.assertIsNone(n['position'])
            self.assertEqual(Path(n['external_diagnostic']['file']),manifest)

    def test_supported_eager_and_cold_generated_bytes_unchanged(self):
        emitter=model.native_emitter()
        checked=0
        for batch,strategy in [('functions-eager-02','eager'),('functions-final-01','cold')]:
            folder=model.ROOT/'docs/evidence/s2/native'/batch
            for path in folder.glob('*.c'):
                program=json.loads((folder/(path.stem+'-emit.stdout.log')).read_text('utf-8'))
                self.assertEqual(emitter.lower(program,strategy).encode(),path.read_bytes(),path.name);checked+=1
        self.assertEqual(checked,84)
