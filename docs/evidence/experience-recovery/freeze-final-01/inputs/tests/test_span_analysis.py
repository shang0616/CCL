from pathlib import Path
import json
import os
import subprocess
import sys
import time
import unittest
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'tools'))
from span_analysis import ROOT,parse_disassembly,locate_sample,reserve
from span_machine import basic_blocks,cyclic_components,span_offsets,summarize_main
from native_functions_probe import equal


class AssemblyAnalysisTests(unittest.TestCase):
    def test_real_bytes_windows_source_and_conditional_flow(self):
        text='''0000000140001000 <work>:
D:/ccl/example.c:12
   140001000: 48 83 f8 00           cmp rax,0x0
   140001004: 75 fa                 jne 140001000 <work>
   140001006: c3                    ret
'''
        f=parse_disassembly(text)[0]
        self.assertEqual(f['code_bytes'],7)
        self.assertEqual(f['instructions'][0]['source']['line'],12)
        self.assertEqual(cyclic_components(basic_blocks(f)),[[0x140001000]])

    def test_aslr_adjustment_and_external_addresses(self):
        pe=dict(image_base=0x140000000,text_rva=0x1000,text_virtual_bytes=0x100)
        f=dict(name='work',address=0x140001000,end=0x140001001,instructions=[dict(address=0x140001000,size=1,mnemonic='ret',operands='')])
        actual=0x7ff700000000
        found=locate_sample(hex(actual+0x1000),hex(actual),pe,[f])
        self.assertEqual(found['category'],'work')
        self.assertEqual(found['address'],0x140001000)
        self.assertEqual(locate_sample(hex(actual+0x3000),hex(actual),pe,[f])['category'],'outside_target_text')
        self.assertEqual(locate_sample('0x123','0x0',pe,[f])['category'],'unmapped')

    def test_cfg_walk_is_iterative_for_large_inputs(self):
        blocks=[dict(address=i,successors=[i+1] if i<5000 else [4999]) for i in range(5001)]
        self.assertEqual(cyclic_components(blocks),[[4999,5000]])

    def test_span_location_cannot_be_guessed_silently(self):
        source='\tmov r8, QWORD PTR 456[rsp] #, c.span_start\n\tmov r9, QWORD PTR 464[rsp] #, c.span_end\n'
        self.assertEqual(span_offsets(source),dict(span_start=456,span_end=464))
        with self.assertRaises(ValueError):span_offsets(source.replace('464[rsp]','472[rsp]'))

    def test_batch_name_rejects_traversal_before_creation(self):
        for name in ['..','../x','x\\y','']:
            with self.assertRaises(ValueError):reserve(name)


@unittest.skipUnless(os.name=='nt' and (ROOT/'target/span-analysis/batch-01/eager-batch.exe').is_file(),'Windows sampling binaries require the documented prepare/batch steps')
class ChildSupervisorTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.work=Path(os.environ.get('S3_TEST_WORK',ROOT/'target/span-analysis'/('tests-'+str(time.time_ns()))));cls.work.mkdir(parents=True,exist_ok=True)
        cls.logs=Path(os.environ.get('S3_TEST_LOGS',cls.work/'logs'));cls.logs.mkdir(parents=True,exist_ok=True)
        cls.helper=cls.work/'sample-child.exe'
        result=subprocess.run(['gcc','-std=c11','-O2','-Wall','-Wextra','-municode',str(ROOT/'experiments/span-analysis/v1/sample_child.c'),'-o',str(cls.helper)],capture_output=True)
        (cls.logs/'helper-build.stdout.log').write_bytes(result.stdout);(cls.logs/'helper-build.stderr.log').write_bytes(result.stderr)
        if result.returncode:raise RuntimeError(result.stderr.decode())

    def launch(self,name,exe,steps=100000000,timeout=5000,mode=1):
        stdout=self.logs/(name+'.child.stdout.log');stderr=self.logs/(name+'.child.stderr.log')
        command=[str(self.helper),str(exe),str(stdout),str(stderr),str(mode),'7919','20000',str(timeout),'1',str(steps)]
        p=subprocess.run(command,capture_output=True,timeout=10)
        (self.logs/(name+'.supervisor.stdout.log')).write_bytes(p.stdout);(self.logs/(name+'.supervisor.stderr.log')).write_bytes(p.stderr)
        return p,json.loads(p.stdout),stdout

    def test_refuses_existing_log_without_overwriting_failure(self):
        old=self.logs/'collision.child.stdout.log';old.write_bytes(b'prior failure\r\n')
        p,data,_=self.launch('collision',ROOT/'target/span-analysis/assembly-01/eager-debug.exe')
        self.assertEqual(p.returncode,2);self.assertEqual(data['helper_error'],'stdout CREATE_NEW')
        self.assertEqual(old.read_bytes(),b'prior failure\r\n')

    def test_external_timeout_is_not_a_ccl_fault(self):
        src=self.logs/'busy.c';src.write_bytes(b'#include <stdio.h>\nint main(void){puts("started");fflush(stdout);for(;;){} return 0;}\n')
        exe=self.work/'busy.exe';p=subprocess.run(['gcc','-O2',str(src),'-o',str(exe)],capture_output=True)
        (self.logs/'busy-build.stdout.log').write_bytes(p.stdout);(self.logs/'busy-build.stderr.log').write_bytes(p.stderr);self.assertEqual(p.returncode,0)
        result,data,_=self.launch('timeout',exe,timeout=200)
        self.assertEqual(result.returncode,3);self.assertTrue(data['timed_out']);self.assertEqual(data['child_exit'],3)
        self.assertEqual(data['resume_errors'],0)

    def test_budget_fault_and_cleanup_survive_sampling_and_batch_driver(self):
        source=ROOT/'docs/evidence/s3/assembly-01/mfr.cclng';compiler=ROOT/'target/release/ccl.exe'
        p=subprocess.run([str(compiler),'run',str(source),'--json','--steps','32'],capture_output=True)
        reference=json.loads(p.stdout);self.assertEqual(p.returncode,1)
        for strategy in ['eager','cold']:
            exe=ROOT/f'target/span-analysis/batch-01/{strategy}-batch.exe'
            result,data,stdout=self.launch('budget-'+strategy,exe,steps=32)
            self.assertEqual(result.returncode,0);self.assertEqual(data['child_exit'],1)
            rows=[json.loads(line) for line in stdout.read_bytes().splitlines() if line.strip()]
            self.assertEqual(len(rows),1)  # Host repetition stops at the first Fault.
            self.assertTrue(all(equal(rows[0],reference,1,1).values()))

    def test_timer_only_control_never_suspends_target(self):
        result,data,stdout=self.launch('timer-only',ROOT/'target/span-analysis/batch-01/eager-batch.exe',mode=2)
        self.assertEqual(result.returncode,0);self.assertEqual(data['child_exit'],0)
        self.assertEqual(data['attempts'],0);self.assertEqual(data['samples'],[]);self.assertEqual(data['pause_total_us'],0)
        rows=[json.loads(line) for line in stdout.read_bytes().splitlines() if line.strip()]
        self.assertEqual(len(rows),64)
        self.assertTrue(all(r['stats']['live_buffers']==r['stats']['live_bytes']==0 for r in rows))
