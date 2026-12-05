"""Host journal fixtures; real CCL/protocol/observation probes are separate."""
from pathlib import Path
import json
import os
import subprocess
import sys
import time
import unittest

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'experiments/experience-learning/v1'))
import learning_wire as w
import learning_reference as oracle
import learning_cases as cases
from learning_store import Journal,JournalError,Interrupted,read,save

class ExperienceTests(unittest.TestCase):
    def folder(self):
        root=Path(os.environ.get('EXPERIENCE_UNIT_ROOT',ROOT/'target'/('experience-unit-'+str(time.time_ns()))))
        path=root/self._testMethodName;path.mkdir(parents=True,exist_ok=False);return path
    def chain(self):
        j=Journal(self.folder(),dict(fixture=True))
        return j
    def selected(self):return dict(kind='result',header=w.header(w.initial()),state=w.initial(),arm=1,reason=1,reward=-1)
    def ready(self,j):
        j.initialize(w.initial());p=j.prepare(self.selected(),dict(fixture_task=True));j.start(p)
        f=cases.fixture()[38:57];j.feedback(p,f,dict(launch=dict(fixture=True)))
        r=dict(kind='result',header=w.header(w.initial(),2,1),state=[1,1,1,1,1,1,1,1,1,0,0,0,0],arm=1,reason=0,reward=1)
        return p,r,dict(passed=True,fixture=True)
    def test_manual_protocol_catalog(self):
        for case in cases.protocols():
            with self.subTest(name=case['name']):
                expected=oracle.expected(case['values'])
                if case['code'] is not None:self.assertEqual(expected[:4],[950,8,1,case['code']])
                else:self.assertEqual(expected[11],case['arm'])
    def test_no_counterfactual_metadata_argument(self):
        with self.assertRaises(TypeError):w.request(w.initial(),hidden_graph=[[0,1]])
    def test_fraction_zero_sample_and_ties(self):
        s=w.initial();s[5]=s[6]=s[9]=s[10]=1
        self.assertEqual(oracle.parse(w.request(s,1,2))['arm'],2)
    def test_single_pending(self):
        j=self.chain()
        with j.writer():
            j.initialize(w.initial());j.prepare(self.selected(),{})
            with self.assertRaises(JournalError):j.prepare(self.selected(),{})
    def test_original_deadline_is_preserved_in_pending(self):
        j=self.chain()
        with j.writer():
            j.initialize(w.initial());p=j.prepare(self.selected(),{},deadline_ns=123456789)
            self.assertEqual(read(p/'pending.json')['deadline_ns'],123456789)
    def test_missing_feedback_is_not_settled(self):
        j=self.chain()
        with j.writer():
            j.initialize(w.initial());p=j.prepare(self.selected(),{});j.start(p)
            self.assertFalse((p/'feedback.txt').exists());self.assertEqual(j.recover()['version'],0)
    def test_candidate_is_not_commit_and_replay_counts_once(self):
        j=self.chain()
        with j.writer():
            p,r,s=self.ready(j)
            with self.assertRaises(Interrupted):j.commit(p,r,s,'candidate')
            self.assertEqual(j.recover()['version'],0)
            current=j.commit(p,r,s);self.assertEqual(current['state'][7:9],[1,1]);self.assertEqual(current['version'],1)
            with self.assertRaises(JournalError):j.commit(p,r,s)
    def test_published_commit_survives_missing_ack_and_stale_head(self):
        j=self.chain()
        with j.writer():
            p,r,s=self.ready(j)
            with self.assertRaises(Interrupted):j.commit(p,r,s,'published')
            save(j.root/'HEAD.json',dict(version=0))
            self.assertEqual(j.recover()['version'],1);self.assertIsNone(j.pending())
    def test_corrupt_state_is_rejected(self):
        j=self.chain()
        with j.writer():j.initialize(w.initial())
        with (j.root/'states/000.txt').open('ab') as f:f.write(b'0\n')
        with self.assertRaises(JournalError):j.recover()
    def test_source_change_is_rejected(self):
        j=self.chain()
        with j.writer():j.initialize(w.initial())
        with self.assertRaises(JournalError):Journal(j.root,dict(fixture=False)).recover()
    def test_writer_required(self):
        j=self.chain()
        with self.assertRaises(JournalError):j.initialize(w.initial())
    def test_os_lock_excludes_another_process(self):
        j=self.chain()
        code="import sys;sys.path.insert(0,sys.argv[1]);from learning_store import lock,JournalError\ntry:\n with lock(sys.argv[2]):sys.exit(7)\nexcept JournalError:sys.exit(0)"
        with j.writer():
            r=subprocess.run([sys.executable,'-c',code,str(ROOT/'experiments/experience-learning/v1'),str(j.root)],capture_output=True,timeout=10)
        (j.root/'child.stdout.log').write_bytes(r.stdout);(j.root/'child.stderr.log').write_bytes(r.stderr)
        self.assertEqual(r.returncode,0)
    def test_output_requires_one_complete_result(self):
        for output in [['400','12'],['499','0'],list(map(str,[950,8,1,27,1,1,1,1,1,1,499,0,99]))]:
            with self.assertRaises(ValueError):w.decode(output)

if __name__=='__main__':unittest.main()
