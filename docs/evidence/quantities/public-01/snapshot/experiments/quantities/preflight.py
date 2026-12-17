from run import get,put,check_seal,require,digest
from launch import BASE,lab
import z3
from itertools import product
from math import gcd
from pathlib import Path

SEAL=['d0ba2142104388d30a476cb16de26a4eedd841565106d20c04878d3e2b658874',
      'f4ebf922b422a90d89bbae8dae116d77bd7c8328943723927b7ae0101bb39453',
      '66c7bdccf5822274f4182dd564879f2a7272a9426358c912b35622de6127bec3']
def identity():
    dep=lab.ROOT/'target/gap-deps'
    require(dep in Path(z3.__file__).parents,'solver path')
    raw=get(lab.ROOT/'docs/evidence/gap/pre-01/solver.json')
    require(z3.get_version_string()==raw['version'] and all(digest((dep/p).read_bytes())==h
            for p,h in raw['sha'].items()),'solver identity')
    return raw

def parents():
    for name,h in zip(('public-01','review-01','verify-01'),SEAL):
        d=BASE/name
        require(digest((d/'seal.json').read_bytes())==h,'R15')
        check_seal(d)
    d=BASE/'review-01/derived'
    require((d/'score.json').read_bytes()==(BASE/'verify-01/score.json').read_bytes(),'review')
    history={}
    for i,c in enumerate(get(d/'cases.json')):
        if c['task']!='offset':
            continue
        entry=get(d/f'p{i}.json')
        for m,y in enumerate(entry['final']['facts']):
            x=tuple(c['b'][j] if m & (1<<j) else c['a'][j] for j in range(3))
            record=history.setdefault(x,dict(x=x,bit=y,from_cases=[]))
            require(record['bit']==y,'conflict')
            record['from_cases'].append([i,m])
    truth=get(d/'node.json')
    lookup={tuple(x):v for x,v in zip(truth['x'],truth['bits'])}
    require(all(lookup[x]==r['bit'] for x,r in history.items()),'typed-array record')
    return list(history.values())

def system(facts):
    w=z3.Ints('w0 w1 w2 t')
    s=z3.Solver()
    s.set(timeout=2500)
    for a,b,c,y in facts:
        s.add((a*w[0]+b*w[1]+c*w[2]>=w[3])==bool(y))
    return s,w

def check(d):
    put(d/'solver.json',identity())
    records=parents()
    put(d/'history.json',records)
    facts=[[*r['x'],r['bit']] for r in records]
    solver,w=system(facts)
    require(solver.check()==z3.sat,'no separator')
    reduced=[str(solver.check(v==0)) for v in w[:3]]
    buckets={}
    for *x,y in facts:
        rank=tuple(sorted(set(x)).index(j) for j in x)
        buckets.setdefault(rank,set()).add(y)
    n=0
    for v in product(range(-2,3),repeat=3):
        if gcd(*v)!=1:
            continue
        margins=[(sum(i*j for i,j in zip(v,x)),y) for *x,y in facts]
        n+=max(0,min(m for m,y in margins if y)-max(m for m,y in margins if not y))
    clashes=sum(len(t)==2 for t in buckets.values())
    put(d/'gate.json',dict(examples=len(facts),success=sum(r[-1] for r in facts),
                            conflicts=clashes,omit=reduced,finite=n))
    require(clashes and n and 'unknown' not in reduced,'stop')
