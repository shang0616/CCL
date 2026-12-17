"""Reuse R1's batch gates unchanged, binding this process to separate R7 paths."""
import sys, importlib.util
from pathlib import Path
HERE=Path(__file__).resolve().parent
R1=HERE.parent/'applicability'
def earlier(name):
    spec=importlib.util.spec_from_file_location('r1_'+name,R1/(name+'.py'))
    mod=importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod
lab=earlier('lab')
lab.HERE=HERE
OLD=lab.ROOT/'docs/evidence/wiring'
lab.STORE=lab.base.STORE=lab.ROOT/'docs/evidence/wiring-01a'
lab.APP=lab.base.APP=lab.ROOT/'examples/wiring/connect.cclng'
R5=lab.ROOT/'examples/dependency/learn.cclng'
original=lab.files
def sources():
    from corpus import files
    return original() | {p.relative_to(lab.ROOT).as_posix():lab.digest(p.read_bytes())
                         for p in (R1/'lab.py',R1/'audit.py',R5,*files())}
lab.files=sources
if __name__=='__main__':
    sys.modules['launch']=sys.modules[__name__]
    # Preserve the aborted registration-only attempt. Reject any prior target execution.
    failed=OLD/'public-01'
    spent=dict(wall=0,cpu=0,calls=0)
    for b in OLD.iterdir():
        lab.check_seal(b)
        for k in spent:
            spent[k]+=lab.get(b/'end.json')[k]
    lab.require(lab.get(failed/'end.json')['status']=='error' and
                [v['role'] for v in lab.rows(failed/'attempts.jsonl')]==['r5']*4 and
                'traceability.py' in (failed/'failure.txt').read_text(encoding='utf8'),'input-only failure')
    for path,identity in lab.get(failed/'start.json')['files'].items():
        if not path.startswith('experiments/wiring/'):
            lab.require(lab.digest((lab.ROOT/path).read_bytes())==identity,'same sources')
    prior_bytes=lab.size(OLD)
    parent_guard=lab.Session.guard
    def guard(self):
        parent_guard(self)
        cost=self.job.sample()
        lab.require(self.count+self.prev['calls']+spent['calls']<1000 and
                    cost['cpu']+self.prev['cpu']+spent['cpu']<405 and
                    cost['wall']+self.prev['wall']+spent['wall']<880 and
                    self.volume+prior_bytes<29*2**20,'combined budget')
    lab.Session.guard=guard
    lab.main(*sys.argv[1:])
