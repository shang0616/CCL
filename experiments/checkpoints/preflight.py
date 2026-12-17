"""Use only already recorded outcomes and algebra in this gate."""
from itertools import product,combinations
import operator
from launch import BASE,ARCH
from run import get,put,digest,require,check_seal

SEALS={
 BASE/'dev-02':'71ecd8515dfb605bbb953f7ed623b3588c109a2dac4d08b9a5794042e4db1cb0',
 BASE/'public-01':'36855c457528a037da1d6cda3fd97b8387e809d15166abe5a48458dd9e39c9f8',
 BASE/'verify-01':'f39bd1ef2ab600cbe04bcb00e2893bf2814a733a2eebe31599e07d1ab765641c',
 ARCH/'public-01':'7d89279777ca3e4b6182776f174a9b6af269eb885284764e906ab07f3172d26e',
 ARCH/'verify-01':'6340af2aaa86d1334519e65aebdd0096e95aae47fe1f303431b1a247235c898a'}
def history():
    for p,h in SEALS.items():
        require(digest((p/'seal.json').read_bytes())==h,'parent hash')
        check_seal(p)
    for p in (ARCH,BASE):
        require((p/'public-01/score.json').read_bytes()==(p/'verify-01/score.json').read_bytes(),'review')
    d=BASE/'dev-02'
    initial=get(d/'g3-input.json')
    changes=get(d/'g3-commit.json')
    m=changes[-1]['model']
    require(initial['order']==[2,0,1] and m['size']==1,'source')
    facts=[r['x']+[r['raw'][0]] for r in initial['initial']]+[r['fact'] for r in changes[:-1]]
    weights=m['weights'][m['pick']][:3]+[m['t']]
    require(len(facts)==10 and all(old(weights,x)==y for *x,y in facts),'fit')
    return dict(history=facts,weights=weights)

def old(w,x):
    return int(sum(i*j for i,j in zip(w,x))>=w[3])

def rank(x):
    return tuple(sorted(set(x)).index(i)+1 for i in x)

def archive():
    d=ARCH/'public-01'
    table={}
    z=get(d/'g0-out.json')
    require(get(d/'g0-draw.json')['order']==[0,1,2],'relay columns')
    for (a,b,c),effect in zip(z['test'],z['effects']):
        key=rank((c,a,b))
        require(table.setdefault(key,effect[0])==effect[0],'archive conflict')
    require(len(table)==13,'coverage')
    return table

GRID=sorted({rank(x) for x in product(range(3),repeat=3)})
OPS=[operator.lt,operator.le,operator.eq,operator.gt,operator.ge,operator.ne]
TESTS=[(i,j,op) for i,j in combinations(range(3),2) for op in OPS]

def literal(k,x):
    i,j,op=TESTS[k]
    return op(x[i],x[j])

def profile(h,x):
    p,q=divmod(h,18)
    first=literal(p,x)
    return int(first and literal(q,x)),int(first)

def possible(obs):
    return [h for h in range(324) if all(profile(h,x)[kind]==y for kind,*x,y in obs)]

def check(d):
    parent=history()
    put(d/'prior.json',parent)
    known=archive()
    hist=parent['history']
    require(all(known[rank(x)]==y for *x,y in hist),'R13/16')
    challenges=[]
    for *x,y in hist:
        for factor in range(2,5):
            v=[a*factor for a in x]
            if old(parent['weights'],v)!=y:
                challenges.append([v,old(parent['weights'],v),known[rank(v)]])
    limits=[]
    for strict in (False,True):
        def oracle(x):
            c,a,b=x
            return (a<b,b<c) if strict else (a<=b,b<=c)
        obs=[[0,*x,int(all(oracle(x)))] for *x,_ in hist]
        fit=possible(obs)
        complete=possible([[0,*x,int(all(oracle(x)))] for x in GRID])
        distinct={tuple(profile(h,x) for x in GRID) for h in complete}
        different=[x for x in GRID if len(set(oracle(x)))>1]
        require(all(tuple((int(all(oracle(x))),int(oracle(x)[side])) for x in GRID)
                    in distinct for side in (0,1)),'missing mechanism')
        limits.append(dict(initial=len(fit),all_end=len(complete),behaviors=len(distinct),
                           separating=different))
    put(d/'gate.json',dict(challenges=challenges,limits=limits))
    require(challenges and all(t['behaviors']>1 and t['separating'] for t in limits),'no new question')
