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
lab.STORE=lab.base.STORE=lab.ROOT/'docs/evidence/referents'
lab.APP=lab.base.APP=lab.ROOT/'examples/referents/main.cclng'
BASE=lab.ROOT/'docs/evidence/anchors'
sys.path.append(str(HERE.parent/'segments'))
sys.path.append(str(HERE.parent/'anchors'))
original=lab.files
def sources():
    return original() | {p.relative_to(lab.ROOT).as_posix():lab.digest(p.read_bytes())
        for p in (R1/'lab.py',R1/'audit.py',R1/'trial.py',BASE/'public-01/seal.json',
                  BASE/'verify-01/seal.json',lab.ROOT/'experiments/segments/common.py',lab.ROOT/'experiments/segments/ports.py',lab.ROOT/'experiments/anchors/edits.py',lab.ROOT/'examples/segments/main.cclng')}
lab.files=sources
def parent():
    for name,h in zip(('public-01','verify-01'),('0fad29c574b8906f833346d9baed9192ede6b696af1a10abb8d1de7e2911581e','3fccb836d232bc5fbb2ee00d5a5d16396991a5138f662468da69a09f4d9bdec7')):
        d=BASE/name
        lab.require(lab.digest((d/'seal.json').read_bytes())==h,'parent '+name)
        lab.check_seal(d)
    lab.require((BASE/'public-01/score.json').read_bytes()==(BASE/'verify-01/score.json').read_bytes(),'audit')
    return lab.get(BASE/'public-01/score.json')
if __name__=='__main__':
    sys.modules['launch']=sys.modules[__name__]
    lab.main(*sys.argv[1:])
