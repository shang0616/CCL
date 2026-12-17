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
lab.STORE=lab.base.STORE=lab.ROOT/'docs/evidence/clarify'
lab.APP=lab.base.APP=lab.ROOT/'examples/clarify/main.cclng'
BASE=lab.ROOT/'docs/evidence/referents'
sys.path.append(str(HERE.parent/'segments'))
sys.path.append(str(HERE.parent/'anchors'))
sys.path.append(str(HERE.parent/'clarify'))
original=lab.files
def sources():
    return original() | {p.relative_to(lab.ROOT).as_posix():lab.digest(p.read_bytes())
        for p in (R1/'lab.py',R1/'audit.py',R1/'trial.py',BASE/'public-01/seal.json',
                  BASE/'verify-01/seal.json',lab.ROOT/'experiments/segments/common.py',lab.ROOT/'experiments/segments/ports.py',lab.ROOT/'experiments/anchors/edits.py',lab.ROOT/'examples/referents/main.cclng')}
lab.files=sources
def parent():
    for name,h in zip(('public-01','verify-01'),('f3d93c2c87a431613b88cf0392195a422241eff16970a9c021e7e92f18eaed7d','2381f1b366c505e78833ff0606c77811885cc4d663c2cce6c4a70782be81f91b')):
        d=BASE/name
        lab.require(lab.digest((d/'seal.json').read_bytes())==h,'parent '+name)
        lab.check_seal(d)
    lab.require((BASE/'public-01/score.json').read_bytes()==(BASE/'verify-01/score.json').read_bytes(),'audit')
    return lab.get(BASE/'public-01/score.json')
if __name__=='__main__':
    sys.modules['launch']=sys.modules[__name__]
    lab.main(*sys.argv[1:])
