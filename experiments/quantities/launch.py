"""Reuse R1's batch gates unchanged, binding this process to separate R16 paths."""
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
lab.STORE=lab.base.STORE=lab.ROOT/'docs/evidence/quantities'
lab.APP=lab.base.APP=lab.ROOT/'examples/quantities/infer.cclng'
BASE=lab.ROOT/'docs/evidence/localize'

R13=HERE.parent/'revision'
sys.path.append(str(R13))
sys.path.insert(0,str(lab.ROOT/'target/gap-deps'))
original=lab.files
def sources():
    return original() | {p.relative_to(lab.ROOT).as_posix():lab.digest(p.read_bytes())
                         for p in (R1/'lab.py',R1/'audit.py',R1/'trial.py',BASE/'public-01/seal.json',BASE/'review-01/seal.json',BASE/'verify-01/seal.json',R13/'operations.py',R13/'extra.py',HERE.parent/'localize/preflight.py')}
lab.files=sources
if __name__=='__main__':
    sys.modules['launch']=sys.modules[__name__]
    lab.main(*sys.argv[1:])
