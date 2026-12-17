"""Local R1 meter, inherited evidence, single public batch."""
import sys,importlib.util
from pathlib import Path
HERE=Path(__file__).resolve().parent
R1=HERE.parent/'applicability'
def r1(module):
    spec=importlib.util.spec_from_file_location('r1_'+module,R1/(module+'.py'))
    mod=importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod
lab=r1('lab')
lab.HERE=HERE
lab.STORE=lab.base.STORE=lab.ROOT/'docs/evidence/segments'
lab.APP=lab.base.APP=lab.ROOT/'examples/segments/main.cclng'
BASE=lab.ROOT/'docs/evidence/checkpoints'
sys.path.append(str(HERE.parent/'segments'))
original=lab.files
def sources():
    return original() | {p.relative_to(lab.ROOT).as_posix():lab.digest(p.read_bytes())
        for p in (R1/'lab.py',R1/'audit.py',R1/'trial.py',BASE/'public-01/seal.json',
                  BASE/'verify-01/seal.json',)}
lab.files=sources
def parent():
    for name,h in zip(('public-01','verify-01'),('5a63968f16bf3a06782260984cfc760e5f537bee2ca3aefd8d4cc4b677cd2858','d2d08c2aa7bbd083a1292edc04264cfae837e3167ecfb06c78fb4c2be67378b8')):
        d=BASE/name
        lab.require(lab.digest((d/'seal.json').read_bytes())==h,'parent '+name)
        lab.check_seal(d)
    lab.require((BASE/'public-01/score.json').read_bytes()==(BASE/'verify-01/score.json').read_bytes(),'audit')
    return lab.get(BASE/'public-01/score.json')
if __name__=='__main__':
    sys.modules['launch']=sys.modules[__name__]
    lab.main(*sys.argv[1:])
