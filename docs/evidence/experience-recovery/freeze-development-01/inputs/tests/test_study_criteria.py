"""Regression for the actual T4 output-only false positive; not participant data."""
from pathlib import Path
import importlib.util
import json
import subprocess
import tempfile
import unittest

ROOT=Path(__file__).resolve().parents[1]
spec=importlib.util.spec_from_file_location('study',ROOT/'tools/learnability_session.py')
study=importlib.util.module_from_spec(spec);spec.loader.exec_module(study)
BINARY=ROOT/'target/debug/ccl.exe'

class TaskCriteria(unittest.TestCase):
    def check(self,text,expected):
        work=ROOT/'target/study-criteria-tests';work.mkdir(exist_ok=True)
        path=work/(self._testMethodName+'.cclng')
        path.write_text('#!ccl locale=zh-CN\n'+text,encoding='utf-8')
        r=subprocess.run([str(BINARY),'run',str(path),'--json'],capture_output=True,encoding='utf-8')
        self.assertEqual(json.loads(r.stdout)['output'],['12','12','3'])
        self.assertEqual(study.extra_criteria('T4',path,BINARY)['met'],expected)
    def test_original_false_positive(self):
        self.check('函数 主程序():\n    令 数据 = [2,4,6]\n    输出(总和(数据))\n    输出(总和(数据))\n    输出(长度(数据))\n',False)
    def test_unused_helper_does_not_satisfy_decomposition(self):
        self.check('函数 计算总和(数据: 数组<整数>) -> 整数:\n    返回 总和(数据)\n函数 主程序():\n    令 数据 = [2,4,6]\n    输出(总和(数据))\n    输出(总和(数据))\n    输出(长度(数据))\n',False)
    def test_user_function_called_twice(self):
        self.check('函数 计算总和(数据: 数组<整数>) -> 整数:\n    返回 总和(数据)\n函数 主程序():\n    令 数据 = [2,4,6]\n    输出(计算总和(数据))\n    输出(计算总和(数据))\n    输出(长度(数据))\n',True)

if __name__=='__main__':unittest.main()
