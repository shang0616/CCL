"""Focused startup regression; no MFR or long performance run."""
from pathlib import Path
import json
import os
import subprocess
import sys
import time
import unittest
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'tools'))
from probe_support import run,save_record

ROOT=Path(__file__).resolve().parents[1]


@unittest.skipUnless(os.name=='nt','Windows supervisor startup test')
class StartupResumeTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.work=Path(os.environ.get('S4_TEST_WORK',ROOT/'target'/('startup-'+str(time.time_ns()))));cls.work.mkdir(parents=True,exist_ok=True)
        cls.logs=Path(os.environ.get('S4_TEST_LOGS',cls.work/'logs'));cls.logs.mkdir(parents=True,exist_ok=True)
        source=cls.logs/'child.c';source.write_bytes(b'#include <stdio.h>\nint main(void){puts("started");return 0;}\n')
        cls.child=cls.work/'child.exe';r=run(['gcc',source,'-o',cls.child],ROOT);save_record(cls.logs,'child-build',r)
        if r['exit_code']:raise RuntimeError(r['stderr'])
        cls.helpers={}
        for tag,flags in [('normal',[]),('failure',['-DCCL_TEST_INITIAL_RESUME_ERROR=5']),('unexpected-count',['-DCCL_TEST_INITIAL_RESUME_COUNT=2'])]:
            exe=cls.work/(tag+'.exe');r=run(['gcc','-std=c11','-O2','-Wall','-Wextra','-municode',*flags,ROOT/'experiments/span-analysis/v1/sample_child.c','-o',exe],ROOT)
            save_record(cls.logs,tag+'-build',r)
            if r['exit_code']:raise RuntimeError(r['stderr'])
            cls.helpers[tag]=exe

    def launch(self,tag):
        stdout=self.logs/(tag+'.child.stdout.log');stderr=self.logs/(tag+'.child.stderr.log')
        r=run([self.helpers[tag],self.child,stdout,stderr,0,123,100000,1000,0,100],ROOT,10)
        save_record(self.logs,tag,r)
        return r,json.loads(r['stdout']),stdout.read_bytes()

    def test_initial_success_requires_one_previous_suspension(self):
        r,p,stdout=self.launch('normal')
        self.assertEqual(r['exit_code'],0);self.assertEqual(p['initial_resume_previous_count'],1)
        self.assertEqual(p['child_exit'],0);self.assertEqual(stdout.strip(),b'started')

    def test_initial_api_failure_keeps_original_error_and_stops_child(self):
        r,p,stdout=self.launch('failure')
        self.assertEqual(r['exit_code'],2);self.assertEqual(p['failure_stage'],'initial_resume')
        self.assertTrue(p['api_failed']);self.assertEqual(p['win32_error'],5);self.assertFalse(p['timed_out'])
        self.assertEqual(p['initial_resume_previous_count'],0xffffffff)
        self.assertTrue(p['cleanup']['terminate_succeeded']);self.assertTrue(p['cleanup']['child_stopped'])
        self.assertEqual(p['cleanup']['wait_result'],0);self.assertEqual(p['cleanup']['child_exit'],3)
        self.assertEqual(stdout,b'')

    def test_unexpected_suspend_count_is_not_fabricated_api_error(self):
        r,p,stdout=self.launch('unexpected-count')
        self.assertEqual(r['exit_code'],2);self.assertFalse(p['api_failed']);self.assertEqual(p['win32_error'],0)
        self.assertEqual(p['initial_resume_previous_count'],2);self.assertTrue(p['cleanup']['child_stopped'])
        self.assertFalse(p['timed_out']);self.assertEqual(stdout,b'')
