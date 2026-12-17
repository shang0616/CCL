"""Exact feasibility. Independent mass enumeration vs posterior recursion."""
from fractions import Fraction as F
from itertools import product
from collections import defaultdict,Counter
from lab import ROOT,get,put,rows,check_seal

LAYOUTS=dict(early=(3,160,100,1),late=(1,100,160,2),natural=(2,100,160,0),
             small=(1,100,40,2),renew=(3,40,160,2),partial=(2,100,160,1),
             shared=(3,160,100,1),shock=(2,100,160,1))
A=F(3,5)

def prob(x):
    return (1+8*x)/10

def update(x,y):
    return x*(9 if y else 1)/(10*(prob(x) if y else 1-prob(x)))

def transit(x,r):
    return x+(1-2*x)*F(r,4)

def greedy(x,mask):
    return int(mask==2 or (mask==3 and prob(x)>A))

def integrate(x,fn):
    return prob(x)*fn(update(x,1))+(1-prob(x))*fn(update(x,0))

def late(x,v):
    return (max(A,prob(x))*v,integrate(x,lambda y:max(A,prob(y))*v)-8)

def normal(x,layout,mode):
    mask,v1,v2,r=layout
    def end(y):
        options=late(transit(y,r),v2)
        return max(options) if mode=='auto' else options[mode=='strict']
    if greedy(x,mask):
        return prob(x)*v1+integrate(x,end)
    return A*v1+end(x)

def plan(x,layout,strict):
    now=integrate(x,lambda y:normal(y,layout,'none'))-8
    stop=normal(x,layout,'none')
    wait=normal(x,layout,'strict' if strict else 'auto')
    action='now' if now>wait else 'wait' if strict or wait>stop else 'stop'
    return (now,wait,stop,action)

def enumerate_mass(hit,layout,stress=''):
    # Given a warm B result, build the joint distribution of observable B outcomes
    # and terminal potential. No posterior update or lookahead functions called.
    mask,v1,v2,r=layout
    mass=Counter()
    for old,strong,new,e,b,l in product(range(2),repeat=6):
        transition=(int(strong!=new) if stress=='shock' else F(r if strong!=new else 4-r,4))
        w=F(9 if hit==old else 1,10)*F(3 if old==strong else 1,4)*transition
        w*=F(9 if e==strong else 1,10)*F(9 if new==l else 1,10)
        w*=int(e==b) if stress=='shared' else F(9 if b==strong else 1,10)
        mass[e,b,l,new]+=w
    assert sum(mass.values())==1
    return mass

def policy_table(hit,layout):
    mask,v1,v2,r=layout
    mass=enumerate_mass(hit,layout)
    # Collect disjoint information sets. Evaluate all contingent late decisions.
    table={}
    for rule in ['now','00','01','10','11']:
        early=rule=='now'
        scores=defaultdict(lambda:[0,0])
        for (e,b,l,n),w in mass.items():
            scores[e if early else -1][0]+=w*6
            scores[e if early else -1][1]+=w*b*10
        terminals=defaultdict(lambda:[0,0])
        value=0
        for (e,b,l,n),w in mass.items():
            first=e if early else -1
            arm=mask==2 or (mask==3 and scores[first][1]>scores[first][0])
            for out in (0,1):
                weight=w*(int(out==b) if arm else F(6 if out else 4,10))
                buy=not early and rule[out]=='1'
                bucket=(first,out,l if buy else -1)
                value+=weight*(v1*out-8*int(early or buy))
                terminals[bucket][0]+=weight*6
                terminals[bucket][1]+=weight*(9 if n else 1)
        table[rule]=value+sum(max(vals) for vals in terminals.values())*v2/10
    return table

def old_audit(d):
    base=ROOT/'docs/evidence/recheck'
    for name in ['public-01','analysis-01','challenge-01']: check_seal(base/name)
    counts=defaultdict(Counter)
    trajectory=[]
    for row in rows(base/'public-01/rounds.jsonl'):
        if '/KG/1/' not in row['key']: continue
        phase='late' if row['primary']['age'] else 'success'
        q=row['q']
        if q['mask']!=3 or not q['H'] or not q['left']: continue
        val=row['probe']['info'][1-row['primary']['arm']]/2e7
        purchase=bool(row['extra'])
        assert purchase==(val>q['fee'])
        counts[phase].update(eligible=1,purchased=int(purchase),positive=int(val>0),
             strict_one_period=int(val/q['H']>q['fee']),expected_bought=val if purchase else 0)
        trajectory.append([row['key'],phase,q['H'],val,q['fee'],purchase])
    put(d/'previous.json',dict(stats=counts,inputs=trajectory,source='recheck/public-01/rounds.jsonl'))

def check(d):
    old_audit(d)
    raw=[]
    for name,layout in list(LAYOUTS.items())[:6]:
        for hit in (0,1):
            table=policy_table(hit,layout)
            for strict in (0,1):
                n,w,s,r=plan(F(3+4*hit,10),layout,strict)
                raw.append(dict(name=name,hit=hit,strict=strict,now=str(n),wait=str(w),
                         stop=str(s),action=r,policies={k:str(v) for k,v in table.items()}))
                assert n==table['now'] and s==table['00']
                assert w==(table['11'] if strict else max(table[k] for k in ('00','01','10','11')))
    put(d/'exact.json',raw)
    assert {row['action'] for row in raw if not row['strict']}=={'now','wait','stop'}
    assert all(F(row['wait'])-F(row['stop'])==F('9.6') for row in raw if row['name']=='late')
    assert all(row['action']=='stop' for row in raw if row['name']=='small' and not row['strict'])
    assert any(row['name']=='natural' and row['action']=='wait' for row in raw if not row['strict'])
    for strict in (0,1):
        sub=[row for row in raw if row['strict']==strict]
        assert any(F(r['now'])>F(r['wait']) for r in sub)
        assert any(F(r['now'])<F(r['wait']) for r in sub)
