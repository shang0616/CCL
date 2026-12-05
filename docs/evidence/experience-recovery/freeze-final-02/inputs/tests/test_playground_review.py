"""S4 entry contract review with real CLI/GCC execution and hidden Tk callbacks.

These are engineering regressions, not participant tests or performance runs.
"""
from pathlib import Path
import json
import os
import shutil
import subprocess
import sys
import tempfile
import time
import tkinter as tk
import unittest
from unittest.mock import patch

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'tools'))
import playground
import playground_model as model
from native_functions_probe import equal,examples

REAL_RUN=model.run_buffer


class EvidenceCase(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.work=Path(os.environ.get('ENTRY_REVIEW_WORK',model.ROOT/'target'/('entry-review-'+str(time.time_ns()))))/cls.__name__
        cls.logs=Path(os.environ.get('ENTRY_REVIEW_LOGS',cls.work/'logs'))/cls.__name__
        cls.work.mkdir(parents=True,exist_ok=True);cls.logs.mkdir(parents=True,exist_ok=True)

    def execute(self,tag,source,original=None,mode='interpret',compiler=model.COMPILER):
        folder=self.logs/(tag+'-'+mode);folder.mkdir(exist_ok=False)
        (folder/'input.cclng').write_bytes(source.encode('utf-8'))
        real_subprocess_run=subprocess.run;commands=[]
        def observed(command,**kwargs):
            result=real_subprocess_run(command,**kwargs)
            prefix=str(len(commands)).zfill(2)
            for stream in ('stdout','stderr'):
                data=getattr(result,stream)
                if data is not None:(folder/(prefix+'.'+stream+'.log')).write_bytes(data if isinstance(data,bytes) else data.encode())
            commands.append(dict(command=[str(x) for x in command],exit_code=result.returncode))
            return result
        native_dir=self.work/(tag+'-'+mode)
        try:
            with patch.object(model.subprocess,'run',side_effect=observed):
                answer=REAL_RUN(source,original,compiler,mode=mode,**({'artifact_dir':native_dir} if mode=='native' else {}))
            (folder/'result.json').write_text(json.dumps(answer,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
            (folder/'display.txt').write_bytes(model.display_result(answer).encode())
            return answer
        except Exception as error:
            (folder/'exception.json').write_text(json.dumps(dict(type=type(error).__name__,message=str(error)),ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
            raise
        finally:
            (folder/'commands.json').write_text(json.dumps(commands,indent=2)+'\n',encoding='utf-8')
            if native_dir.exists():
                for path in native_dir.iterdir():
                    if path.suffix.lower() in ('.cclng','.ccl','.ccir','.c','.log'):
                        target=folder/'generated'/path.name;target.parent.mkdir(exist_ok=True);shutil.copyfile(path,target)

    def assert_equivalent(self,native,interpreted):
        self.assertTrue(all(equal(native['payload'],interpreted['payload'],native['exit_code'],interpreted['exit_code']).values()))
        self.assertEqual(native['position'],interpreted['position'])


class EntryContractTests(EvidenceCase):
    def test_existing_read_mutate_consume_and_owned_return(self):
        chosen=['read-reuse','mut-nested','take-reassign','return-owned','left-to-right']
        for case in (x for x in examples() if x['name'] in chosen):
            with self.subTest(case=case['name']):
                r=self.execute(case['name'],case['source'])
                n=self.execute(case['name'],case['source'],mode='native')
                self.assert_equivalent(n,r);self.assertEqual(n['payload']['output'],case['expected_output'])

    def test_frontend_diagnostics_equal_before_native_subset(self):
        bodies=[('type-en','en','fn main():\n    print(true + 1)\n','E_TYPE'),
                ('type-zh','zh-CN','函数 主程序():\n    输出(真 + 1)\n','E_TYPE'),
                ('alias-en','en','fn main():\n    print(process([1]))\n','E_ALIAS_AMBIGUOUS'),
                ('alias-zh','zh-CN','函数 主程序():\n    输出(处理([1]))\n','E_ALIAS_AMBIGUOUS')]
        for name,locale,body,code in bodies:
            source='#!ccl locale='+locale+'\n'+body
            with self.subTest(case=name),patch.object(model.shutil,'which',side_effect=AssertionError('front-end failure must precede GCC')):
                r=self.execute(name,source);n=self.execute(name,source,mode='native')
                self.assertEqual(n['diagnostic'],r['diagnostic']);self.assertEqual(n['diagnostic']['code'],code)
                self.assertEqual(n['position'],r['position'])

    def test_checked_fault_output_trace_position_and_cleanup(self):
        chosen=['callee-overflow','mut-effects-fault','read-temp-fault','arg-fault-before-call']
        for case in (x for x in examples() if x['name'] in chosen):
            with self.subTest(case=case['name']):
                r=self.execute(case['name'],case['source']);n=self.execute(case['name'],case['source'],mode='native')
                self.assert_equivalent(n,r);self.assertEqual(n['diagnostic']['code'],case['expected_fault'])

    def test_unavailable_compiler_is_structured_in_both_modes(self):
        source='#!ccl locale=en\nfn main():\n    print(1)\n'
        for mode in ('interpret','native'):
            with self.subTest(mode=mode):
                result=self.execute('missing-compiler',source,mode=mode,compiler=self.work/'absent-ccl.exe')
                self.assertEqual(result['diagnostic']['code'],'E_COMPILER');self.assertIsNone(result['position'])
                self.assertEqual(result['mode'],mode);self.assertIn('执行方式',model.display_result(result))

    def test_subset_rejection_displays_function_and_position(self):
        source='#!ccl locale=en\nfn greeting():\n    print("hi")\nfn main():\n    print(1)\n'
        interpreted=self.execute('text-function',source)
        self.assertEqual(interpreted['payload']['output'],['1'])
        result=self.execute('text-function',source,mode='native')
        self.assertEqual(result['diagnostic']['code'],'E_NATIVE_SUBSET');self.assertEqual(result['position']['line'],3)
        self.assertEqual(result['diagnostic']['function'],'greeting');self.assertIn('greeting',model.display_result(result))
        self.assertEqual(len(json.loads((self.logs/'text-function-native/commands.json').read_text())),1)

    def test_compiler_process_cannot_start_is_structured_in_both_modes(self):
        invalid=self.work/'not-an-executable.exe';invalid.write_bytes(b'not a native executable\n')
        source='#!ccl locale=en\nfn main():\n    print(1)\n'
        for mode in ('interpret','native'):
            with self.subTest(mode=mode):
                result=self.execute('invalid-compiler',source,mode=mode,compiler=invalid)
                self.assertEqual(result['diagnostic']['code'],'E_COMPILER');self.assertIsNone(result['position'])
                self.assertEqual(result['mode'],mode)

    def test_ir_extension_rejected_on_both_paths(self):
        for mode in ('interpret','native'):
            with self.subTest(mode=mode),self.assertRaisesRegex(ValueError,'IR'):
                self.execute('ir-file','{}',self.work/'input.ccir',mode=mode)

    def test_bom_crlf_non_bmp_identifier_fault_location(self):
        source='\ufeff#!ccl locale=zh-CN\r\n函数 主程序():\r\n    令 𐐀 = [1, 2]\r\n    输出(𐐀[9])\r\n'
        r=self.execute('unicode',source);n=self.execute('unicode',source,mode='native')
        self.assert_equivalent(n,r);self.assertEqual(n['diagnostic']['code'],'E_BOUNDS')
        self.assertEqual(n['position']['line'],4)


class WindowContractTests(EvidenceCase):
    def setUp(self):
        self.root=tk.Tk();self.root.withdraw();self.app=playground.Playground(self.root);self.root.update()
        self.sequence=0
        def observed(source,original=None,**kwargs):
            self.sequence+=1
            return self.execute(self._testMethodName+'-'+str(self.sequence),source,original,**kwargs)
        self.observer=patch.object(model,'run_buffer',side_effect=observed);self.observer.start()

    def tearDown(self):
        self.observer.stop();self.app.closed=True
        # The test process creates multiple Tk interpreters. Remove this root's
        # timers before destroying it so a later test does not inherit Tcl noise.
        for timer in self.root.tk.splitlist(self.root.tk.call('after','info')):self.root.after_cancel(timer)
        self.root.destroy()

    def edit(self,source):
        self.app.editor.delete('1.0','end');self.app.editor.insert('1.0',source);self.root.update()

    def run_mode(self,mode):
        (self.app.native_button if mode=='native' else self.app.run_button).invoke()
        deadline=time.monotonic()+30
        while self.app.busy and time.monotonic()<deadline:
            self.root.update();time.sleep(0.01)
        self.assertFalse(self.app.busy)
        self.assertIsNotNone(self.app.result,self.app.output.get('1.0','end'))
        return self.app.result

    def test_native_rejection_then_interpret_success_clears_highlight(self):
        self.edit('#!ccl locale=en\nfn main():\n    print([1,2])\n')
        n=self.run_mode('native');self.assertEqual(n['diagnostic']['code'],'E_NATIVE_SUBSET')
        self.assertTrue(self.app.editor.tag_ranges('error'))
        r=self.run_mode('interpret');self.assertEqual(r['exit_code'],0)
        self.assertFalse(self.app.editor.tag_ranges('error'))
        self.assertIn('解释执行',self.app.output.get('1.0','end'))

    def test_runtime_fault_then_tool_error_clears_highlight(self):
        self.edit('#!ccl locale=en\nfn main():\n    print(1 / 0)\n')
        n=self.run_mode('native');self.assertEqual(n['diagnostic']['code'],'E_DIV_ZERO')
        self.assertTrue(self.app.editor.tag_ranges('error'))
        with patch.object(model.shutil,'which',return_value=None):n=self.run_mode('native')
        self.assertEqual(n['diagnostic']['code'],'E_NATIVE_TOOLCHAIN')
        self.assertIsNone(n['position']);self.assertFalse(self.app.editor.tag_ranges('error'))

    def test_save_as_new_project_invalidates_previous_result(self):
        with tempfile.TemporaryDirectory(dir=model.ROOT/'target') as directory:
            directory=Path(directory);a=directory/'a';b=directory/'b';a.mkdir();b.mkdir()
            for parent in (a,b):(parent/'ccl.toml').write_bytes(b'manifest_version=1\n[source]\ndefault_locale="en"\n')
            original=a/'main.cclng';source='fn main():\n    print(1 / 0)\n';original.write_bytes(source.encode())
            self.app.load(original,confirm=False);self.root.update();self.run_mode('interpret')
            self.assertTrue(self.app.editor.tag_ranges('error'))
            saved=b/'新文件.cclng'
            with patch.object(playground.filedialog,'asksaveasfilename',return_value=str(saved)):self.app.save_as()
            self.assertEqual(saved.read_bytes(),source.encode());self.assertEqual(original.read_bytes(),source.encode())
            self.assertEqual(self.app.current,saved);self.assertIsNone(self.app.result)
            self.assertFalse(self.app.editor.tag_ranges('error'));self.assertIn('重新运行',self.app.output.get('1.0','end'))
            result=self.run_mode('native');self.assertEqual(result['diagnostic']['code'],'E_DIV_ZERO')

    def test_cancelled_save_preserves_result_and_context(self):
        self.edit('#!ccl locale=en\nfn main():\n    print(1 / 0)\n');result=self.run_mode('interpret');original=self.app.current
        with patch.object(playground.filedialog,'asksaveasfilename',return_value=''):self.app.save_as()
        self.assertIs(self.app.result,result);self.assertEqual(self.app.current,original)
        self.assertTrue(self.app.editor.tag_ranges('error'))

    def test_non_bmp_highlight_matches_actual_tk_index_in_both_modes(self):
        self.edit('#!ccl locale=en\nfn main():\n    let 𐐀 = [1]\n    print(𐐀[9])\n')
        for mode in ('interpret','native'):
            result=self.run_mode(mode);self.assertEqual(result['diagnostic']['code'],'E_BOUNDS')
            index=result['position']['tk_index']
            self.assertEqual(self.app.editor.index('insert'),index)
            self.assertTrue(self.app.editor.get(index,'4.end').startswith('𐐀[9]'))


if __name__=='__main__':unittest.main()
