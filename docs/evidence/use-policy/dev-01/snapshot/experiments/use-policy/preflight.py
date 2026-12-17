"""Independent checks using relation closure, line scanning and exact fractions."""
from fractions import Fraction as F
from collections import Counter
from itertools import groupby
from run import require,put
from inputs import deck,sources,GRAPH
import json,re
COST=[0,0,1,2,2]
LOSSES=[1,3,4,12]
def target_check(c):
    if c['kind']=='graph':
        w=json.loads(GRAPH.read_bytes())['worlds'][c['k']]
        n=w['nodes']
        edge=set(map(tuple,w['edges']))
        hub=Counter(a for a,b in edge)
        drop=min(hub,key=lambda a:(-hub[a],a))
        def closure(live):
            links={e for e in edge if not (live and e[0]==drop)}
            for z in range(n):
                links |= {(u,v) for u,a in links if a==z for b,v in links if b==z}
            return {u*n+v for u,v in links if u!=v}
        original=closure(False)
        alt=closure(True)
    else:
        raw=sources()[1+c['k']].read_text(encoding='utf-8-sig').splitlines()
        col={j:len(re.match(r'^\s*',t).group().expandtabs()) for j,t in enumerate(raw,1) if t.strip()}
        original={i for i,j in zip(col,list(col)[1:]) if col[j]<col[i]}
        alt=original
    ids=set()
    for idx,row in enumerate(c['fit']+c['exam']+[c['normal']]+c['offers']+c['goals']):
        key=row[0]
        require(key not in ids and row[-1]==int(key in (alt if idx>=14 and c['course']=='shift' else original)),'label')
        ids.add(key)
    require(len(ids)==33 and sorted(c['loss'])==sorted(LOSSES*3),'partition')

def judge(c,extra=(),complexity=True,local=True):
    fit=c['fit']
    validation={row[0]:row for row in c['exam']+[c['normal']]+list(extra)}
    state=[]
    for g in range(3):
        def cost(i):
            return sum((2+4*(local and r[1]==g)) for r in fit if r[i+2]!=r[-1])+(COST[i] if complexity else 0)
        costs=list(map(cost,range(5)))
        best=costs.index(min(costs))
        tests=[r for r in validation.values() if not local or r[1]==g]
        hits=sum(r[best+2]==r[-1] for r in tests)
        state.append((best,hits+1,len(tests)-hits+1,costs))
    return state

def decision(a,b,loss):
    return 4*a>loss*b

def estimates(c,state):
    result=[]
    for g in range(3):
        _,a,b,_=state[g]
        p=F(a,a+b)
        ls=[loss for x,loss in zip(c['goals'],c['loss']) if x[1]==g]
        def value(h,w):
            return sum(max(0,F(4*h-w*L,h+w)) for L in ls)
        value_of_read=p*value(a+1,b)+(1-p)*value(a,b+1)-value(a,b)
        result.append((value_of_read,F(len(ls),a+b-1)))
    return result

def indices(c,state):
    score=estimates(c,state)
    offers=c['offers']
    def by(i):return score[offers[i][1]]
    def split(i):
        n=sum(offers[i][2:7])
        return n*(5-n)
    value=max(range(6),key=by)
    return [c['random'],max(range(6),key=lambda i:by(i)[1]),max(range(6),key=split),
            value,value if by(value)[0]>2 else -1]

def check(d):
    data=[]
    for c in deck():
        target_check(c)
        state=judge(c)
        est=estimates(c,state)
        def utility(s):
            total=0
            for r,L in zip(c['goals'],c['loss']):
                i,a,b,_=s[r[1]]
                if decision(a,b,L):
                    total+=4 if r[i+2]==r[-1] else -L
            return total
        values=[utility(judge(c,[q]))-2 for q in c['offers']]
        risk=sum(decision(a,b,1)!=decision(a,b,12) for g,(i,a,b,_) in enumerate(state)
                 if any(z[1]==g for z in c['goals']))
        data.append(dict(name=c['name'],risk=risk,offer_values=values,none=utility(state),
                         estimates=[[str(v),str(w)] for v,w in est],choices=indices(c,state),case=c))
    primary=[r for r in data if r['case']['course']!='shift']
    summary=dict(risk=sum(r['risk']>0 for r in primary),
                 distinct=sum(min(r['offer_values'])!=max(r['offer_values']) for r in primary),
                 gain=sum(max(r['offer_values'])>r['none'] for r in primary),
                 waste=sum(min(r['offer_values'])<r['none'] for r in primary),
                 buy=sum(r['choices'][-1]>=0 for r in primary))
    put(d/'opportunity.json',dict(summary=summary,cases=data))
    print(summary)
    require(summary['risk'] and summary['distinct'] and summary['gain'] and summary['waste'],'review path')
