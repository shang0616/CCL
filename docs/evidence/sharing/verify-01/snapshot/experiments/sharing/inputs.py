"""R4 data boundary. Reuse the unmodified R3 extractor in two private modules."""
from pathlib import Path
from hashlib import sha256
from random import Random
from importlib.util import spec_from_file_location, module_from_spec
import json
ROOT=Path(__file__).resolve().parents[2]
ADAPTER=ROOT/'experiments/use-policy/inputs.py'
ARCHIVE=ROOT/'docs/evidence/use-policy/public-01'
KINDS=('graph','text')
def adapter(name):
    spec=spec_from_file_location(name,ADAPTER)
    module=module_from_spec(spec)
    spec.loader.exec_module(module)
    return module
old=adapter('history')
fresh=adapter('external')
fresh.GRAPH=ROOT/'docs/evidence/active-observation/final-01/holdout-manifest.json'
fresh.TEXT='playground_model robustness_probe span_analysis traceability verify verify_active_observation verify_bound_input verify_file_policy'.split()

def donor(kind,i):
    return ARCHIVE/f'{kind}-{i}-spread.json'

def sources():
    return [ADAPTER,ARCHIVE/'seal.json',*old.sources(),*fresh.sources(),
            *(donor(k,i) for k in KINDS for i in range(8))]

def extra(data,kind,i):
    if kind=='graph':
        g=json.loads(data.GRAPH.read_bytes())['worlds'][i]
        return lambda r: int(sum(u==r//g['nodes'] for u,v in g['edges'])>=2)
    lines=data.sources()[1+i].read_text(encoding='utf-8-sig').expandtabs().splitlines()
    return lambda r:int(len(lines[r-1])-len(lines[r-1].lstrip())>=4)

def encode(row,bit):
    return [row[1],row[4]+2*row[5]+4*row[6]+8*bit,row[7]]

def history(kind):
    result=[]
    for i in range(8):
        c=json.loads(donor(kind,i).read_bytes())
        bit=extra(old,kind,i)
        result.append([encode(r,bit(r[0])) for r in c['fit']+c['exam']+[c['normal']]])
    return result

def sample(kind,i,dev):
    data=old if dev else fresh
    bit=extra(data,kind,i)
    rows=list(data.pool(kind,i))
    rng=Random(sha256(f'r4-1/{dev}/{kind}/{i}'.encode()).digest())
    after=dict(zip([r[0] for r in rows],[r[0] for r in rows[1:]]+[-1]))
    rng.shuffle(rows)
    used=set()
    picks=[]
    for r in rows:
        pair={r[0],after[r[0]]} if kind=='text' else {r[0]}
        if used.isdisjoint(pair):
            used.update(pair)
            picks.append([r[0],*encode(r,bit(r[0])),r[8]])
            if len(picks)==16:
                break
    assert len(picks)==16
    return dict(kind=kind,i=i,rows=picks,loss=rng.sample([1,3,4,12]*3,12))
