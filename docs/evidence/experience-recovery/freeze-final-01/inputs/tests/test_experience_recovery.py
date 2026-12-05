"""Host source-binding unit fixtures, explicitly not CCL executions."""
from pathlib import Path
import os
import sys
import time
import unittest

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'experiments/experience-learning/v1'))
import learning_wire as w
from learning_store import Journal,JournalError,freeze_identity,read,save,sha

class RecoveryBindingTests(unittest.TestCase):
    def fixture(self):
        root=Path(os.environ.get('RECOVERY_UNIT_ROOT',ROOT/'target'/str(time.time_ns())))/self._testMethodName
        root.mkdir(parents=True,exist_ok=False)
        identity=dict(learner=dict(unit_fixture='learner'),observer=dict(unit_fixture='observer'),training_freeze_sha256='fixture')
        j=Journal(root,identity);state=w.initial()
        selected=dict(kind='result',header=w.header(state),state=state,arm=1,reason=1,reward=-1)
        source=root/'selections/001';source.mkdir(parents=True)
        (source/'input.txt').write_bytes(w.encode(w.request(state)))
        save(source/'service.json',dict(passed=True,identity=identity['learner'],input_sha256=sha(source/'input.txt'),parsed={m:selected for m in ['interpret','native']},test_double=True))
        with j.writer():j.initialize(state);folder=j.prepare(selected,dict(test_double=True),source)
        return j,folder
    def changed_pending(self,name,value):
        j,folder=self.fixture();p=read(folder/'pending.json');p[name]=value
        (folder/'pending.json').write_text(__import__('json').dumps(p),encoding='utf-8')
        with j.writer(),self.assertRaises(JournalError):j.pending_sources(folder)
    def test_freeze_identity_uses_all_three_sources(self):
        f=dict(artifacts=dict(learner=dict(identity={'l':1}),observer=dict(identity={'o':2})))
        self.assertEqual(freeze_identity(f,'file-hash'),dict(learner={'l':1},observer={'o':2},training_freeze_sha256='file-hash'))
    def test_correct_snapshot_sources(self):
        j,folder=self.fixture()
        with j.writer():self.assertEqual(j.pending_sources(folder)[0]['version'],0)
    def test_wrong_parent_commit(self):self.changed_pending('parent','wrong')
    def test_wrong_parent_state_digest(self):self.changed_pending('state_sha256','wrong')
    def test_wrong_task_digest(self):self.changed_pending('task_digest','wrong')
    def test_wrong_task_source(self):self.changed_pending('task_source','other.json')
    def test_wrong_saved_choice(self):self.changed_pending('decision',[1,1,1,1,1,0,2,1])
    def test_changed_select_source(self):
        j,folder=self.fixture();(j.root/'selections/001/input.txt').write_bytes(b'0\n')
        with j.writer(),self.assertRaisesRegex(JournalError,'selection evidence changed'):j.pending_sources(folder)
    def test_wrong_expected_chain_identity(self):
        j,folder=self.fixture()
        with self.assertRaisesRegex(JournalError,'source/config'):Journal(j.root,dict(other=True)).recover()

if __name__=='__main__':unittest.main()
