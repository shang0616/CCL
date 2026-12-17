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
lab.STORE=lab.base.STORE=lab.ROOT/'docs/evidence/desk'
lab.APP=lab.base.APP=lab.ROOT/'examples/sensebook/main.cclng'
BASE=lab.ROOT/'docs/evidence/sensebook'
sys.path.append(str(HERE.parent/'segments'))
sys.path.append(str(HERE.parent/'anchors'))
sys.path.append(str(HERE.parent/'clarify'))
sys.path.append(str(HERE.parent/'sensebook'))
original=lab.files
def sources():
    return original() | {p.relative_to(lab.ROOT).as_posix():lab.digest(p.read_bytes())
        for p in (R1/'lab.py',R1/'audit.py',R1/'trial.py',BASE/'public-01/seal.json',
                  BASE/'verify-01/seal.json',lab.ROOT/'experiments/segments/common.py',lab.ROOT/'experiments/segments/ports.py',lab.ROOT/'experiments/anchors/edits.py',lab.ROOT/'examples/sensebook/main.cclng',lab.ROOT/'experiments/sensebook/ledger.py',lab.ROOT/'experiments/clarify/cues.py')}
lab.files=sources
def parent():
    for name,h in zip(('public-01','verify-01'),('a87ad2a96d21461a8b2d5a3533814d647a21a3bc96a470ab4fd5a403bebae1eb','319b2021f816bc08439dd0cc701cbfafcacf3f301f7018e9ec3e4ef4ff4f56f4')):
        d=BASE/name
        lab.require(lab.digest((d/'seal.json').read_bytes())==h,'parent '+name)
        lab.check_seal(d)
    lab.require((BASE/'public-01/score.json').read_bytes()==(BASE/'verify-01/score.json').read_bytes(),'audit')
    return lab.get(BASE/'public-01/score.json')
if __name__=='__main__':
    sys.modules['launch']=sys.modules[__name__]
    lab.main(*sys.argv[1:])
