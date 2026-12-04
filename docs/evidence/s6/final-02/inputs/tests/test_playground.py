from pathlib import Path
import sys
import tempfile
import unittest
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'tools'))
import playground_model as model


class PlaygroundTests(unittest.TestCase):
    def test_progressive_examples_really_run_without_deep_copy(self):
        outputs=[['12'],['12','3'],['12','2'],['12','12','3'],['12','12','3'],['12','20','3']]
        for path,expected in zip(sorted((model.ROOT/'examples/start').glob('*.cclng')),outputs):
            with self.subTest(path=path):
                data=model.run_buffer(path.read_text('utf-8'),path)
                self.assertEqual(data['exit_code'],0)
                self.assertEqual(data['payload']['output'],expected)
                self.assertEqual(data['payload']['stats']['explicit_copy_elements'],0)
                self.assertEqual(data['payload']['stats']['live_buffers'],0)

    def test_consumption_is_separate_and_repair_uses_readonly(self):
        p=model.ROOT/'examples/start/ownership/consume.cclng';source=p.read_text('utf-8')
        result=model.run_buffer(source,p)
        self.assertEqual(result['diagnostic']['code'],'E_MOVED')
        result=model.run_buffer(source.replace('消费 ',''),p)
        self.assertEqual(result['payload']['output'],['6','3'])
        self.assertEqual(result['payload']['stats']['explicit_copy_elements'],0)

    def test_raw_utf8_offsets_bom_crlf_chinese_and_non_bmp(self):
        source='\ufeff#!ccl locale=zh-CN\r\n#🙂说明\r\n函数 主程序():\r\n    输出(1 / 0)\r\n'
        result=model.run_buffer(source)
        self.assertEqual(result['diagnostic']['code'],'E_DIV_ZERO')
        self.assertEqual(result['position']['line'],4)
        self.assertIn('第 4 行',model.display_result(result))
        prefix='\ufeff🙂甲'
        position=model.source_position(prefix+'x',len(prefix.encode()))
        self.assertEqual(position,dict(line=1,column=3,tk_index='1.4'))

    def test_project_locale_is_retained_for_unsaved_buffer_and_no_file_change(self):
        with tempfile.TemporaryDirectory(dir=model.ROOT/'target') as d:
            p=Path(d)/'原文.cclng';raw='函数 主程序():\n    输出(7)\n'.encode();p.write_bytes(raw)
            (Path(d)/'ccl.toml').write_bytes(b'manifest_version=1\n[source]\ndefault_locale="zh-CN"\n')
            result=model.run_buffer(p.read_text('utf-8').replace('7','8'),p)
            self.assertEqual(result['payload']['output'],['8'])
            self.assertEqual(p.read_bytes(),raw)

    def test_ir_cannot_be_opened_as_source(self):
        with self.assertRaises(ValueError):model.run_buffer('{}',model.ROOT/'target/a.ccir')

    def test_manifest_errors_do_not_highlight_unrelated_source(self):
        with tempfile.TemporaryDirectory(dir=model.ROOT/'target') as d:
            p=Path(d)/'main.cclng';p.write_bytes(b'#!ccl locale=en\nfn main():\n    print(1)\n')
            manifest=Path(d)/'ccl.toml';manifest.write_bytes(b'manifest_version=1\nunexpected=1\n')
            result=model.run_buffer(p.read_text('utf-8'),p)
            self.assertEqual(result['diagnostic']['code'],'E_MANIFEST_SCHEMA')
            self.assertIsNone(result['position'])
            self.assertEqual(Path(result['external_diagnostic']['file']),manifest)
            self.assertIn('ccl.toml',model.display_result(result))
