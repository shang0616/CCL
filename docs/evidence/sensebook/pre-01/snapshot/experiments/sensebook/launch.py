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
lab.STORE=lab.base.STORE=lab.ROOT/'docs/evidence/sensebook'
lab.APP=lab.base.APP=lab.ROOT/'examples/sensebook/main.cclng'
BASE=lab.ROOT/'docs/evidence/clarify'
sys.path.append(str(HERE.parent/'segments'))
sys.path.append(str(HERE.parent/'anchors'))
sys.path.append(str(HERE.parent/'clarify'))
original=lab.files
def sources():
    return original() | {p.relative_to(lab.ROOT).as_posix():lab.digest(p.read_bytes())
        for p in (R1/'lab.py',R1/'audit.py',R1/'trial.py',BASE/'public-01/seal.json',
                  BASE/'verify-01/seal.json',lab.ROOT/'experiments/segments/common.py',lab.ROOT/'experiments/segments/ports.py',lab.ROOT/'experiments/anchors/edits.py',lab.ROOT/'examples/clarify/main.cclng',lab.ROOT/'experiments/clarify/cues.py')}
lab.files=sources
def parent():
    for name,h in zip(('public-01','verify-01'),('5a722cdf3f9614a811706fb582a7a27669bea9fb2a0ec27ba3ea7cc523b497df','8a0cb8e117dbc9f429528723f551312b3dabbc992021ddae67811573f98aae0b')):
        d=BASE/name
        lab.require(lab.digest((d/'seal.json').read_bytes())==h,'parent '+name)
        lab.check_seal(d)
    lab.require((BASE/'public-01/score.json').read_bytes()==(BASE/'verify-01/score.json').read_bytes(),'audit')
    return lab.get(BASE/'public-01/score.json')
if __name__=='__main__':
    sys.modules['launch']=sys.modules[__name__]
    lab.main(*sys.argv[1:])
